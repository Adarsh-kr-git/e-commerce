from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from products.models import Product

from .models import Coupon
from .services import cart_count, cart_details, get_cart


def cart_view(request):
    return render(request, 'cart/cart.html', cart_details(request.session))


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    quantity = max(1, int(request.POST.get('quantity', 1)))
    cart = get_cart(request.session)
    current = int(cart.get(str(product.id), 0))
    cart[str(product.id)] = min(product.stock, current + quantity)
    request.session.modified = True
    payload = cart_details(request.session)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'message': f'{product.name} added to cart.',
            'cart_count': cart_count(request.session),
            'subtotal': str(payload['subtotal']),
            'total': str(payload['total']),
        })

    messages.success(request, f'{product.name} added to cart.')
    return redirect('cart')


@require_POST
def update_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    quantity = int(request.POST.get('quantity', 1))
    cart = get_cart(request.session)
    if quantity <= 0:
        cart.pop(str(product_id), None)
    else:
        cart[str(product_id)] = min(quantity, product.stock)
    request.session.modified = True

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        payload = cart_details(request.session)
        return JsonResponse({'cart_count': cart_count(request.session), 'total': str(payload['total'])})
    return redirect('cart')


@require_POST
def remove_from_cart(request, product_id):
    cart = get_cart(request.session)
    cart.pop(str(product_id), None)
    request.session.modified = True
    messages.info(request, 'Product removed from cart.')
    return redirect('cart')


@require_POST
def apply_coupon(request):
    code = request.POST.get('code', '').strip()
    if Coupon.objects.filter(code__iexact=code, active=True).exists():
        request.session['coupon_code'] = code.upper()
        messages.success(request, 'Coupon applied.')
    else:
        request.session.pop('coupon_code', None)
        messages.error(request, 'Invalid coupon code.')
    return redirect('cart')

# Create your views here.
