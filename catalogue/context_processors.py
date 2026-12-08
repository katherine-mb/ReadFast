from .roles import is_administrator, is_plus_member


def user_roles(request):
    # Adds is_admin and is_plus to every template, e.g. {% if is_admin %}
    return {
        "is_admin": is_administrator(request.user),
        "is_plus": is_plus_member(request.user),
    }