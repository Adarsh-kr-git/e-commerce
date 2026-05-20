from decimal import Decimal

from products.models import Product

from .models import Coupon


def get_cart(session):
    return session.setdefault('cart', {})


def cart_count(session):
    return sum(int(quantity) for quantity in get_cart(session).values())


def cart_details(session):
    cart = get_cart(session)
    products = Product.objects.filter(id__in=cart.keys(), is_active=True)
    items = []
    subtotal = Decimal('0.00')

    for product in products:
        quantity = int(cart.get(str(product.id), 0))
        if quantity <= 0:
            continue
        line_total = product.price * quantity
        subtotal += line_total
        items.append({'product': product, 'quantity': quantity, 'line_total': line_total})

    discount = Decimal('0.00')
    coupon = None
    coupon_code = session.get('coupon_code')
    if coupon_code:
        coupon = Coupon.objects.filter(code__iexact=coupon_code, active=True).first()
        if coupon:
            discount = subtotal * Decimal(coupon.discount_percent) / Decimal('100')

    tax = (subtotal - discount) * Decimal('0.05')
    shipping = Decimal('0.00') if subtotal >= Decimal('100.00') or subtotal == 0 else Decimal('8.00')
    total = subtotal - discount + tax + shipping
    return {
        'items': items,
        'subtotal': subtotal,
        'discount': discount,
        'coupon': coupon,
        'tax': tax,
        'shipping': shipping,
        'total': total,
    }
