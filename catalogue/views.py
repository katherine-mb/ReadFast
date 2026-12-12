from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from decimal import Decimal, InvalidOperation
from .forms import ContactForm
from .models import Category, Item, ItemView, SearchLog, Rating
from .roles import can_see_members_only
from django.db.models import Avg, Count
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .recommender import get_recommendations


def index(request):
    if request.user.is_authenticated:
        picks_title = "Recommended for you"
    else:
        picks_title = "Best-sellers"

    return render(request, "catalogue/index.html", {
        "picks": get_recommendations(request.user, 6),
        "picks_title": picks_title,
    })


def about(request):
    return render(request, "catalogue/about.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            # turn the stored value into its label
            subject_label = ""
            for value, label in ContactForm.SUBJECT_CHOICES:
                if value == form.cleaned_data["subject"]:
                    subject_label = label

            # keep what was sent in the session so the confirmation modal can show it after the redirect
            request.session["contact_sent"] = {
                "name": form.cleaned_data["name"],
                "email": form.cleaned_data["email"],
                "subject": subject_label,
                "message": form.cleaned_data["message"],
            }
            # redirect so refreshing the page doesn't submit the form again
            return redirect("catalogue:contact")
    else:
        form = ContactForm()

    # after a successful submission, take the details out of the session
    sent = None
    if "contact_sent" in request.session:
        sent = request.session.pop("contact_sent")

    return render(request, "catalogue/contact.html", {"form": form, "sent": sent})

def shop(request):
    # top level categories only (the ones without a parent)
    categories = Category.objects.filter(parent=None)

    if can_see_members_only(request.user) == False:
        categories = categories.filter(members_only=False)

    if request.user.is_authenticated:
        picks_title = "Recommended for you"
    else:
        picks_title = "Best-sellers"

    return render(request, "catalogue/shop.html", {
        "categories": categories,
        "picks": get_recommendations(request.user, 8),
        "picks_title": picks_title,
    })


def category_detail(request, category_id):
    category = get_object_or_404(Category, id=category_id)

    # block members-only categories even if someone types the address directly
    if category.members_only == True and can_see_members_only(request.user) == False:
        messages.info(request, "Early releases are only available to ReadFast Plus members.")
        return redirect("catalogue:shop")

    sub_categories = category.children.all()

    if category.parent is None:
        #a top level category shows the items of all its sub-categories
        items = Item.objects.filter(Q(category=category) | Q(category__parent=category))
    else:
        items = category.items.all()

    return render(request, "catalogue/category_detail.html", {
        "category": category,
        "sub_categories": sub_categories,
        "items": items.order_by("title"),
    })


def item_detail(request, item_id):
    item = get_object_or_404(Item, id=item_id)

    if item.category.members_only == True and can_see_members_only(request.user) == False:
        messages.info(request, "This book is an early release for ReadFast Plus members.")
        return redirect("catalogue:shop")

    # record the view for the dashboard, recommender and analytics
    if request.user.is_authenticated:
        ItemView.objects.create(user=request.user, item=item)
    else:
        ItemView.objects.create(user=None, item=item)

    # the average rating and how many people rated it calculated in the database
    totals = item.ratings.aggregate(average=Avg("stars"), count=Count("id"))

    # the logged-in users own rating if they have one
    user_rating = 0
    if request.user.is_authenticated:
        existing = Rating.objects.filter(user=request.user, item=item).first()
        if existing is not None:
            user_rating = existing.stars

    recommendations = get_recommendations(request.user, 4, item)
    return render(request, "catalogue/item_detail.html", {
        "item": item,
        "average_rating": totals["average"],
        "rating_count": totals["count"],
        "user_rating": user_rating,
        "star_numbers": [1, 2, 3, 4, 5],
        "recommendations": recommendations,
    })

def search(request):
    # read every filter from the address
    query = request.GET.get("q", "").strip()
    selected_format = request.GET.get("format", "")
    selected_category = request.GET.get("category", "")
    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()
    in_stock = request.GET.get("in_stock", "")

    items = Item.objects.all()

    # Early releases only appear for Plus members and administrators
    if can_see_members_only(request.user) == False:
        items = items.filter(category__members_only=False)

    # Search by title OR author
    if query != "":
        items = items.filter(Q(title__icontains=query) | Q(author__icontains=query))

        # Save the search term for the analytics dashboard
        if request.user.is_authenticated:
            SearchLog.objects.create(user=request.user, term=query)
        else:
            SearchLog.objects.create(user=None, term=query)

    # Each filter is only applied if the user filled it in
    if selected_format != "":
        items = items.filter(product_format=selected_format)

    if selected_category != "":
        if selected_category.isdigit():
            items = items.filter(category__id=int(selected_category))

    if min_price != "":
        try:
            items = items.filter(price__gte=Decimal(min_price))
        except InvalidOperation:
            messages.warning(request, "Minimum price must be a number.")

    if max_price != "":
        try:
            items = items.filter(price__lte=Decimal(max_price))
        except InvalidOperation:
            messages.warning(request, "Maximum price must be a number.")

    if in_stock == "on":
        items = items.filter(stock__gt=0)

    # Genres for the dropdown are the sub-categories
    genres = Category.objects.filter(parent__isnull=False)
    if can_see_members_only(request.user) == False:
        genres = genres.filter(members_only=False)

    return render(request, "catalogue/search.html", {
        "items": items.order_by("title"),
        "query": query,
        "selected_format": selected_format,
        "selected_category": selected_category,
        "min_price": min_price,
        "max_price": max_price,
        "in_stock": in_stock,
        "format_choices": Item.FORMAT_CHOICES,
        "genres": genres,
    })

@require_POST
def rate_item(request, item_id):
    # this view is called by JavaScript so it always answers with JSON instead of a page
    if request.user.is_authenticated == False:
        return JsonResponse({"error": "Please log in to rate books."}, status=401)

    item = get_object_or_404(Item, id=item_id)

    if item.category.members_only == True and can_see_members_only(request.user) == False:
        return JsonResponse({"error": "This book is only available to ReadFast Plus members."}, status=403)

    # check the value really is a whole number from 1 to 5
    stars_text = request.POST.get("stars", "")
    if stars_text.isdigit() == False:
        return JsonResponse({"error": "Invalid rating."}, status=400)

    stars = int(stars_text)
    if stars < 1 or stars > 5:
        return JsonResponse({"error": "Ratings must be between 1 and 5 stars."}, status=400)

    # one rating per user per book and update it if it exists otherwise create it
    Rating.objects.update_or_create(user=request.user, item=item, defaults={"stars": stars})

    # recalculate the average and count in the database
    totals = item.ratings.aggregate(average=Avg("stars"), count=Count("id"))

    return JsonResponse({
        "user_rating": stars,
        "average": round(totals["average"], 1),
        "count": totals["count"],
    })