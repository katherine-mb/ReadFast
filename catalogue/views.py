from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ContactForm
from .models import Category, Item, ItemView
from .roles import can_see_members_only


def index(request):
    return render(request, "catalogue/index.html")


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
    newest_items = Item.objects.order_by("-created_at")

    if can_see_members_only(request.user) == False:
        categories = categories.filter(members_only=False)
        newest_items = newest_items.filter(category__members_only=False)

    return render(request, "catalogue/shop.html", {
        "categories": categories,
        "newest_items": newest_items[:8],
    })


def category_detail(request, category_id):
    category = get_object_or_404(Category, id=category_id)

    # block members-only categories even if someone types the address directly
    if category.members_only == True and can_see_members_only(request.user) == False:
        messages.info(request, "Early releases are only available to ReadFast Plus members.")
        return redirect("catalogue:shop")

    sub_categories = category.children.all()

    if category.parent is None:
        # a top level category shows the items of all its sub-categories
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

    return render(request, "catalogue/item_detail.html", {"item": item})