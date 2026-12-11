from django.contrib import messages
from django.contrib.auth.models import User, Group
from django.shortcuts import redirect, render, get_object_or_404
from django.db.models import Count
from catalogue.models import Item, Category

from .decorators import admin_required
from .forms import ItemForm, CategoryForm, UserAdminForm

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
    #count each categorys products in the database (ORM aggregation)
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

    # deleting a category would also delete its products and sub-categories so we don't allow it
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

@admin_required
def user_list(request):
    # prefetch_related loads every user's groups in one extra query instead of one per user
    accounts = User.objects.prefetch_related("groups").order_by("username")
    return render(request, "management/user_list.html", {"accounts": accounts})


@admin_required
def user_edit(request, user_id):
    account = get_object_or_404(User, id=user_id)

    if request.method == "POST":
        form = UserAdminForm(request.POST, instance=account)
        if form.is_valid():
            new_role = form.cleaned_data["role"]
            stays_active = form.cleaned_data["is_active"]

            # An admin can't remove their own admin role or deactivate themselves (they'd lock themselves out)
            if account.id == request.user.id and new_role != "Administrators":
                messages.error(request, "You can't remove your own administrator role.")
            elif account.id == request.user.id and stays_active == False:
                messages.error(request, "You can't deactivate your own account.")
            else:
                form.save()

                # The role is the user's group: remove the old one and add the new one
                account.groups.clear()
                role_group, created = Group.objects.get_or_create(name=new_role)
                account.groups.add(role_group)

                messages.success(request, f'"{account.username}" was updated.')
                return redirect("management:user_list")
    else:
        form = UserAdminForm(instance=account)

    return render(request, "management/user_form.html", {"form": form, "account": account})


@admin_required
def user_delete(request, user_id):
    account = get_object_or_404(User, id=user_id)

    if account.id == request.user.id:
        messages.error(request, "You can't delete your own account.")
        return redirect("management:user_list")

    if request.method == "POST":
        username = account.username
        account.delete()
        messages.success(request, f'"{username}" was deleted.')
        return redirect("management:user_list")
    else:
        return render(request, "management/user_confirm_delete.html", {"account": account})

