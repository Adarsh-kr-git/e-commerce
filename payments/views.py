from django.shortcuts import get_object_or_404, redirect, render

from orders.models import Order

from .models import Payment


def payment_start(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    payment, _ = Payment.objects.get_or_create(order=order)
    if request.method == 'POST':
        provider = request.POST.get('provider', 'cod')
        payment.provider = provider
        payment.status = 'success'
        payment.transaction_id = f'DEMO-{order.id}-{provider.upper()}'
        payment.save()
        order.status = 'processing'
        order.save(update_fields=['status'])
        return redirect('payment_success', order_id=order.id)
    return render(request, 'payments/start.html', {'order': order, 'payment': payment})


def payment_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'payments/success.html', {'order': order})


def payment_failure(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    Payment.objects.update_or_create(order=order, defaults={'status': 'failed'})
    return render(request, 'payments/failure.html', {'order': order})

# Create your views here.
