from django.shortcuts import render

from catalogue.models import Item

from .decorators import admin_required


@admin_required
def item_list(request):
    # select_related fetches each item's category in the same query instead of one query per row
    items = Item.objects.select_related("category", "category__parent").order_by("title")
    return render(request, "management/item_list.html", {"items": items})