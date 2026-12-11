from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalogue.models import Item
from catalogue.roles import can_see_members_only

from .cart import get_cart, get_cart_summary, save_cart


def cart_view(request):
    summary = get_cart_summary(request)
    return render(request, "orders/cart.html", summary)


@require_POST
def add_to_cart(request, item_id):
    item = get_object_or_404(Item, id=item_id)

    # early releases can only be bought by plus members and admins
    if item.category.members_only == True and can_see_members_only(request.user) == False:
        messages.error(request, "This book is only available to ReadFast Plus members.")
        return redirect("catalogue:shop")

    if item.stock == 0:
        messages.error(request, f'"{item.title}" is out of stock.', extra_tags="cart")
        return redirect("catalogue:item_detail", item_id=item.id)

    # read the quantity from the form, anything invalid counts as 1
    quantity_text = request.POST.get("quantity", "1")
    if quantity_text.isdigit():
        quantity = int(quantity_text)
    else:
        quantity = 1
    if quantity < 1:
        quantity = 1

    cart = get_cart(request)
    key = str(item.id)

    if key in cart:
        new_quantity = cart[key] + quantity
    else:
        new_quantity = quantity

    # never more than whats in stock
    if new_quantity > item.stock:
        new_quantity = item.stock
        messages.warning(request, f"Only {item.stock} in stock, so your cart has the maximum.", extra_tags="cart")

    cart[key] = new_quantity
    save_cart(request, cart)

    messages.success(request, f'"{item.title}" was added to your cart.', extra_tags="cart")
    return redirect("catalogue:item_detail", item_id=item.id)


@require_POST
def update_cart(request, item_id):
    item = get_object_or_404(Item, id=item_id)
    cart = get_cart(request)
    key = str(item.id)

    quantity_text = request.POST.get("quantity", "1")
    if quantity_text.isdigit():
        quantity = int(quantity_text)
    else:
        quantity = 1

    if quantity == 0:
        # a quantity of 0 removes the item
        if key in cart:
            del cart[key]
    else:
        if quantity > item.stock:
            quantity = item.stock
            messages.warning(request, f"Only {item.stock} of \"{item.title}\" in stock.")
        cart[key] = quantity

    save_cart(request, cart)
    return redirect("orders:cart")


@require_POST
def remove_from_cart(request, item_id):
    cart = get_cart(request)
    key = str(item_id)

    if key in cart:
        del cart[key]
        save_cart(request, cart)
        messages.success(request, "The item was removed from your cart.")

    return redirect("orders:cart")