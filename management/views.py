from django.contrib import messages
from django.shortcuts import redirect, render

from catalogue.models import Item

from .decorators import admin_required
from .forms import ItemForm

@admin_required
def item_list(request):
    # select_related fetches each item's category in the same query instead of one query per row
    items = Item.objects.select_related("category", "category__parent").order_by("title")
    return render(request, "management/item_list.html", {"items": items})

@admin_required
def item_create(request):
    if request.method == "POST":
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Item created successfully.")
            return redirect("management:item_list")
    else:
        form = ItemForm()
    return render(request, "management/item_form.html", {"form": form, "page_title" : "Add Product"})