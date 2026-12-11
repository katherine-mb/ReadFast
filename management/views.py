from django.contrib import messages
from django.shortcuts import redirect, render, get_object_or_404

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

@admin_required
def item_edit(request, item_id):
    item = get_object_or_404(Item, id=item_id)

    if request.method == "POST":
        # instance=item means "update this product" instead of creating a new one
        form = ItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{item.title}" was updated.')
            return redirect("management:item_list")
    else:
        # show the form filled in with the product's current details
        form = ItemForm(instance=item)

    return render(request, "management/item_form.html", {"form": form, "page_title": "Edit Product"})


@admin_required
def item_delete(request, item_id):
    item = get_object_or_404(Item, id=item_id)

    if request.method == "POST":
        # only delete after the admin confirms on the confirmation page
        title = item.title
        item.delete()
        messages.success(request, f'"{title}" was deleted.')
        return redirect("management:item_list")
    else:
        #show the are you sure page
        return render(request, "management/item_confirm_delete.html", {"item": item})