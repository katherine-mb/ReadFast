from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required

from .forms import ProfileUpdateForm, RegisterForm, UserUpdateForm
from .models import Profile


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