from django.db.models import Avg, Q, Sum
from accounts.models import ReadingProgress
from orders.models import OrderItem
from .models import Item, ItemView, Rating
from .roles import can_see_members_only


def get_best_sellers(user, limit, current_item=None):
    # count how many of each item were sold in the database
    items = Item.objects.annotate(total_sold=Sum("order_items__quantity"))

    if can_see_members_only(user) == False:
        items = items.filter(category__members_only=False)

    if current_item is not None:
        items = items.exclude(id=current_item.id)

    return list(items.order_by("-total_sold", "title")[:limit])


def get_recommendations(user, limit=4, current_item=None):
    # visitors have no history so show best-sellers
    if user.is_authenticated == False:
        return get_best_sellers(user, limit, current_item)

    # books the user liked (rated 4+) or finished or viewed recently
    liked_ids = set()
    for rating in Rating.objects.filter(user=user, stars__gte=4):
        liked_ids.add(rating.item_id)
    for progress in ReadingProgress.objects.filter(user=user, finished=True):
        liked_ids.add(progress.item_id)
    for view in ItemView.objects.filter(user=user).order_by("-viewed_at")[:20]:
        liked_ids.add(view.item_id)

    if len(liked_ids) == 0:
        return get_best_sellers(user, limit, current_item)

    #the genres and authors of those books
    genre_ids = set()
    authors = set()
    for item in Item.objects.filter(id__in=liked_ids):
        genre_ids.add(item.category_id)
        if item.author != "":
            authors.add(item.author)

    # other books in those genres or by those authors
    candidates = Item.objects.filter(Q(category_id__in=genre_ids) | Q(author__in=authors))

    #make sure that the user doesnt already own them
    owned_ids = OrderItem.objects.filter(order__user=user).values_list("item_id", flat=True)
    candidates = candidates.exclude(id__in=owned_ids)

    if current_item is not None:
        candidates = candidates.exclude(id=current_item.id)

    if can_see_members_only(user) == False:
        candidates = candidates.filter(category__members_only=False)

    # highest average customer rating first
    candidates = candidates.annotate(average_rating=Avg("ratings__stars"))
    candidates = candidates.order_by("-average_rating", "title")
    recommendations = list(candidates[:limit])

    # if nothing matched, fall back to best sellers
    if len(recommendations) == 0:
        return get_best_sellers(user, limit, current_item)

    return recommendations