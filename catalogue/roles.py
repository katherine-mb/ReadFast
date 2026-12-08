def is_administrator(user):
    if user.is_authenticated:
        return user.groups.filter(name="Administrators").exists()
    else:
        return False


def is_plus_member(user):
    if user.is_authenticated:
        return user.groups.filter(name="ReadFast Plus").exists()
    else:
        return False


def can_see_members_only(user):
    # early releases are visible to ReadFast Plus members and administrators only
    if is_administrator(user):
        return True
    elif is_plus_member(user):
        return True
    else:
        return False