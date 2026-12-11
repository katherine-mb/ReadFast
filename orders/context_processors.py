from .cart import get_cart


def cart_count(request):
    cart = get_cart(request)
    total_quantity = 0
    for quantity in cart.values():
        total_quantity = total_quantity + quantity
    return {"cart_count": total_quantity}