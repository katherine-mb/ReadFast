from django.contrib import messages
from django.shortcuts import redirect, render, get_object_or_404
from django.db.models import Count
from catalogue.models import Item, Category

from .decorators import admin_required
from .forms import ItemForm, CategoryForm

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

@admin_required
def category_list(request):
    # Count each category's products in the database (ORM aggregation)
    categories = Category.objects.select_related("parent").annotate(item_count=Count("items"))
    categories = categories.order_by("parent__name", "name")
    return render(request, "management/category_list.html", {"categories": categories})


@admin_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'Category "{category.name}" was added.')
            return redirect("management:category_list")
    else:
        form = CategoryForm()

    return render(request, "management/category_form.html", {"form": form, "page_title": "Add Category"})


@admin_required
def category_edit(request, category_id):
    category = get_object_or_404(Category, id=category_id)

    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f'Category "{category.name}" was updated.')
            return redirect("management:category_list")
    else:
        form = CategoryForm(instance=category)

    return render(request, "management/category_form.html", {"form": form, "page_title": "Edit Category"})


@admin_required
def category_delete(request, category_id):
    category = get_object_or_404(Category, id=category_id)

    # Deleting a category would also delete its products and sub-categories (CASCADE), so block it
    has_items = category.items.exists()
    has_children = category.children.exists()

    if has_items or has_children:
        messages.error(request, f'"{category.name}" still has products or sub-categories. Move or delete them first.')
        return redirect("management:category_list")

    if request.method == "POST":
        name = category.name
        category.delete()
        messages.success(request, f'Category "{name}" was deleted.')
        return redirect("management:category_list")
    else:
        return render(request, "management/category_confirm_delete.html", {"category": category})