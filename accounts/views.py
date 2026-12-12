from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from .models import Profile, ReadingProgress
from .forms import ProfileUpdateForm, RegisterForm, UserUpdateForm
from catalogue.models import ItemView, Rating
from catalogue.recommender import get_recommendations

def register(request):
    # logged-in users don't need to register again
    if request.user.is_authenticated:
        return redirect("catalogue:index")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            # either the user, profile and group are all saved, or none of them are
            with transaction.atomic():
                user = form.save()

                Profile.objects.create(
                    user=user,
                    phone=form.cleaned_data["phone"],
                    address=form.cleaned_data["address"],
                    favourite_genre=form.cleaned_data["favourite_genre"],
                )

                # every new account starts as a regular user
                users_group, created = Group.objects.get_or_create(name="Users")
                user.groups.add(users_group)

            # log the new user in straight away
            login(request, user)
            messages.success(request, f"Welcome to ReadFast, {user.first_name}!")
            return redirect("catalogue:index")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})

@login_required
def profile(request):
    # always the logged-in user's own profile, never one chosen from the address
    user_profile, created = Profile.objects.get_or_create(
        user=request.user,
        defaults={"phone": "", "address": ""},
    )
    return render(request, "accounts/profile.html", {"profile": user_profile})


@login_required
def edit_profile(request):
    # always the logged-in user's own profile, never one chosen from the address
    user_profile, created = Profile.objects.get_or_create(
        user=request.user,
        defaults={"phone": "", "address": ""},
    )

    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=user_profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("accounts:profile")
    else:
        # show the forms filled in with the current details
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=user_profile)

    return render(request, "accounts/edit_profile.html", {
        "user_form": user_form,
        "profile_form": profile_form,
    })

@login_required
def library(request):
    # only the logged in users own books with unfinished first and then newest
    books = ReadingProgress.objects.filter(user=request.user).select_related("item")
    books = books.order_by("finished", "-started_on")
    return render(request, "accounts/library.html", {"books": books})


@require_POST
def update_progress(request, progress_id):
    if request.user.is_authenticated == False:
        return JsonResponse({"error": "Please log in."}, status=401)

    # user=request.user means nobody can update someone elses library
    progress = get_object_or_404(ReadingProgress, id=progress_id, user=request.user)

    pages_read_text = request.POST.get("pages_read", "")
    pages_per_day_text = request.POST.get("pages_per_day", "")

    if pages_read_text.isdigit() == False or pages_per_day_text.isdigit() == False:
        return JsonResponse({"error": "Please enter whole numbers only."}, status=400)

    pages_read = int(pages_read_text)
    pages_per_day = int(pages_per_day_text)
    page_count = progress.item.page_count

    if pages_read > page_count:
        return JsonResponse({"error": f"This book only has {page_count} pages."}, status=400)
    if pages_per_day < 1:
        return JsonResponse({"error": "Pages per day must be at least 1."}, status=400)

    progress.pages_read = pages_read
    progress.pages_per_day = pages_per_day
    # reaching the last page marks the book as finished 
    # (the recommender also uses this)
    if pages_read >= page_count:
        progress.finished = True
    else:
        progress.finished = False
    progress.save()

    finish_date = progress.estimated_finish_date()
    if finish_date is None:
        finish_text = ""
    else:
        finish_text = finish_date.strftime("%d %B %Y")

    return JsonResponse({
        "pages_read": progress.pages_read,
        "percent": progress.percent_complete(),
        "finished": progress.finished,
        "finish_date": finish_text,
    })

@login_required
def dashboard(request):
    user = request.user

    # the books in progress up to 3
    currently_reading = ReadingProgress.objects.filter(user=user, finished=False).select_related("item")
    currently_reading = currently_reading.order_by("-started_on")[:3]

    # the last 5 different books viewed (the same book can be viewed many times)
    recently_viewed = []
    seen_ids = set()
    for view in ItemView.objects.filter(user=user).select_related("item").order_by("-viewed_at")[:50]:
        if view.item_id not in seen_ids:
            seen_ids.add(view.item_id)
            recently_viewed.append(view.item)
        if len(recently_viewed) == 5:
            break

    recent_ratings = Rating.objects.filter(user=user).select_related("item").order_by("-rated_at")[:5]
    recent_orders = user.orders.order_by("-created_at")[:3]

    # quick numbers for the top of the page
    books_owned = ReadingProgress.objects.filter(user=user).count()
    books_finished = ReadingProgress.objects.filter(user=user, finished=True).count()
    ratings_given = Rating.objects.filter(user=user).count()

    return render(request, "accounts/dashboard.html", {
        "currently_reading": currently_reading,
        "recently_viewed": recently_viewed,
        "recent_ratings": recent_ratings,
        "recent_orders": recent_orders,
        "recommendations": get_recommendations(user),
        "books_owned": books_owned,
        "books_finished": books_finished,
        "ratings_given": ratings_given,
        "star_numbers": [1, 2, 3, 4, 5],
    })