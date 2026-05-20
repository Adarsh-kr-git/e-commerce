from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from cart.services import cart_details

from .forms import CheckoutForm
from .models import Order, OrderItem


def checkout(request):
    details = cart_details(request.session)
    if not details['items']:
        messages.info(request, 'Your cart is empty.')
        return redirect('product_list')

    initial = {}
    if request.user.is_authenticated:
        initial = {
            'full_name': request.user.get_full_name() or request.user.username,
            'email': request.user.email,
            'phone': getattr(request.user.profile, 'phone', ''),
        }

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                subtotal=details['subtotal'],
                discount=details['discount'],
                tax=details['tax'],
                shipping=details['shipping'],
                total=details['total'],
                **form.cleaned_data,
            )
            for item in details['items']:
                product = item['product']
                OrderItem.objects.create(order=order, product=product, quantity=item['quantity'], price=product.price)
                product.stock = max(0, product.stock - item['quantity'])
                product.save(update_fields=['stock'])
            request.session['cart'] = {}
            request.session.pop('coupon_code', None)
            return redirect('payment_start', order_id=order.id)
    else:
        form = CheckoutForm(initial=initial)

    return render(request, 'orders/checkout.html', {'form': form, **details})


@login_required
def order_history(request):
    return render(request, 'orders/history.html', {'orders': Order.objects.filter(user=request.user)})


def order_detail(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items__product'), id=order_id)
    if order.user and request.user != order.user and not request.user.is_staff:
        messages.error(request, 'You cannot view that order.')
        return redirect('home')
    return render(request, 'orders/detail.html', {'order': order})


def invoice(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items__product'), id=order_id)
    return render(request, 'orders/invoice.html', {'order': order})

# Create your views here.
