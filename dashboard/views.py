from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum
from django.shortcuts import render

from orders.models import Order
from products.models import Product


@staff_member_required
def admin_dashboard(request):
    orders = Order.objects.all()
    revenue = orders.aggregate(total=Sum('total'))['total'] or 0
    return render(request, 'dashboard/index.html', {
        'orders_count': orders.count(),
        'revenue': revenue,
        'products_count': Product.objects.count(),
        'low_stock': Product.objects.filter(stock__lte=5),
        'recent_orders': orders[:8],
    })

# Create your views here.
