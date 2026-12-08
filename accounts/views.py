from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import RegisterForm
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