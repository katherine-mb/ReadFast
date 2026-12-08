from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from catalogue.roles import is_administrator


def admin_required(view_function):
    # logged-out visitors are sent to the login page by @login_required first
    @login_required
    def wrapper(request, *args, **kwargs):
        if is_administrator(request.user):
            # administrators: run the real view as normal
            return view_function(request, *args, **kwargs)
        else:
            # logged-in users without the role: blocked, even if they type the address
            messages.error(request, "You don't have permission to view that page.")
            return redirect("catalogue:index")

    return wrapper