from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.db import transaction
from accounts.models import ReadingProgress
from .models import Order, OrderItem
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

@login_required
def checkout(request):
    summary = get_cart_summary(request)

    if len(summary["lines"]) == 0:
        messages.info(request, "Your cart is empty.")
        return redirect("orders:cart")

    if request.method == "POST":
        # check stock again bc it may have changed since the items were added to the cart
        for line in summary["lines"]:
            if line["quantity"] > line["item"].stock:
                messages.error(request, f'Sorry, only {line["item"].stock} of "{line["item"].title}" left. Please update your cart.')
                return redirect("orders:cart")

        # either the whole order is saved, or nothing is
        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                subtotal=summary["subtotal"],
                discount=summary["discount"],
                total=summary["total"],
            )

            for line in summary["lines"]:
                item = line["item"]
                quantity = line["quantity"]

                # copy the title and price so the order stays correct if the product changes later
                OrderItem.objects.create(
                    order=order,
                    item=item,
                    title_at_purchase=item.title,
                    price_at_purchase=item.price,
                    quantity=quantity,
                )

                item.stock = item.stock - quantity
                item.save()

                # books with pages go into my library (once, even if bought again)
                if item.page_count is not None:
                    ReadingProgress.objects.get_or_create(user=request.user, item=item)

        # empty the cart
        save_cart(request, {})

        messages.success(request, f"Thank you! Your order #{order.id} has been placed.")
        return redirect("orders:order_detail", order_id=order.id)

    # show the review page with the "Place order" button
    return render(request, "orders/checkout.html", summary)


@login_required
def order_history(request):
    #only the logged in users own orders newest first
    orders = request.user.orders.prefetch_related("order_items").order_by("-created_at")
    return render(request, "orders/order_history.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    #user=request.user means typing someone elses order number gives a 404
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "orders/order_detail.html", {"order": order})