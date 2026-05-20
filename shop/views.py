from decimal import Decimal

from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Order, OrderItem, Product


def _cart(request):
    return request.session.setdefault('cart', {})


def _cart_items(request):
    cart = _cart(request)
    products = Product.objects.filter(id__in=cart.keys())
    items = []
    total = Decimal('0.00')

    for product in products:
        quantity = int(cart[str(product.id)])
        line_total = product.price * quantity
        total += line_total
        items.append({
            'product': product,
            'quantity': quantity,
            'line_total': line_total,
        })

    return items, total


def cart_count(request):
    return sum(int(quantity) for quantity in _cart(request).values())


def home(request):
    products = Product.objects.all()
    category = request.GET.get('category', '')
    query = request.GET.get('q', '').strip()

    if category:
        products = products.filter(category=category)
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))

    context = {
        'products': products,
        'featured_products': Product.objects.filter(featured=True)[:4],
        'categories': Product.CATEGORY_CHOICES,
        'active_category': category,
        'query': query,
        'cart_count': cart_count(request),
    }
    return render(request, 'shop/home.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'related_products': related_products,
        'cart_count': cart_count(request),
    })


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    quantity = max(1, int(request.POST.get('quantity', 1)))
    cart = _cart(request)
    current_quantity = int(cart.get(str(product.id), 0))
    cart[str(product.id)] = min(product.stock, current_quantity + quantity)
    request.session.modified = True

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'cart_count': cart_count(request), 'message': f'{product.name} added to cart.'})

    messages.success(request, f'{product.name} added to cart.')
    return redirect('cart')


def cart_view(request):
    items, total = _cart_items(request)
    return render(request, 'shop/cart.html', {
        'items': items,
        'total': total,
        'cart_count': cart_count(request),
    })


@require_POST
def update_cart(request, product_id):
    cart = _cart(request)
    quantity = int(request.POST.get('quantity', 1))

    if quantity <= 0:
        cart.pop(str(product_id), None)
    else:
        product = get_object_or_404(Product, id=product_id)
        cart[str(product_id)] = min(quantity, product.stock)

    request.session.modified = True
    return redirect('cart')


def checkout(request):
    items, total = _cart_items(request)
    if not items:
        messages.info(request, 'Your cart is empty.')
        return redirect('home')

    if request.method == 'POST':
        order = Order.objects.create(
            full_name=request.POST['full_name'],
            email=request.POST['email'],
            phone=request.POST['phone'],
            address=request.POST['address'],
            city=request.POST['city'],
            postal_code=request.POST['postal_code'],
            total=total,
        )
        for item in items:
            product = item['product']
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item['quantity'],
                price=product.price,
            )
            product.stock = max(0, product.stock - item['quantity'])
            product.save(update_fields=['stock'])

        request.session['cart'] = {}
        messages.success(request, f'Order #{order.id} placed successfully.')
        return redirect('order_success', order_id=order.id)

    return render(request, 'shop/checkout.html', {
        'items': items,
        'total': total,
        'cart_count': cart_count(request),
    })


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'shop/order_success.html', {'order': order, 'cart_count': cart_count(request)})

# Create your views here.
