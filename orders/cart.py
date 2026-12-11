from decimal import Decimal

from catalogue.models import Item
from catalogue.roles import is_plus_member

PLUS_DISCOUNT_RATE = Decimal("0.10")


def get_cart(request):
    #the cart is a dictionary saved in the session
    # ids are stored as text because sessions are saved as JSON, which only allows text keys
    cart = request.session.get("cart")
    if cart is None:
        cart = {}
    return cart


def save_cart(request, cart):
    request.session["cart"] = cart


def get_cart_summary(request):
    cart = get_cart(request)

    #one query for every product in the cart
    items = Item.objects.filter(id__in=cart.keys())

    lines = []
    subtotal = Decimal("0.00")
    item_count = 0

    for item in items:
        quantity = cart[str(item.id)]
        line_total = item.price * quantity
        lines.append({"item": item, "quantity": quantity, "line_total": line_total})
        subtotal = subtotal + line_total
        item_count = item_count + quantity

    #plus members get 10% off
    if is_plus_member(request.user):
        discount = (subtotal * PLUS_DISCOUNT_RATE).quantize(Decimal("0.01"))
    else:
        discount = Decimal("0.00")

    total = subtotal - discount

    return {
        "lines": lines,
        "subtotal": subtotal,
        "discount": discount,
        "total": total,
        "item_count": item_count,
    }