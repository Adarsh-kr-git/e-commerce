from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render

from .forms import ProductFilterForm
from .models import Brand, Category, Product


def product_list(request):
    products = Product.objects.filter(is_active=True).select_related('category', 'brand')
    form = ProductFilterForm(request.GET)

    if form.is_valid():
        data = form.cleaned_data
        if data.get('q'):
            products = products.filter(Q(name__icontains=data['q']) | Q(description__icontains=data['q']))
        if data.get('category'):
            products = products.filter(category=data['category'])
        if data.get('brand'):
            products = products.filter(brand=data['brand'])
        if data.get('min_price') is not None:
            products = products.filter(price__gte=data['min_price'])
        if data.get('max_price') is not None:
            products = products.filter(price__lte=data['max_price'])
        if data.get('rating') is not None:
            products = products.filter(rating__gte=data['rating'])
        if data.get('sort'):
            products = products.order_by(data['sort'])

    paginator = Paginator(products, 9)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'products/list.html', {
        'form': form,
        'page_obj': page_obj,
        'categories': Category.objects.filter(is_active=True),
        'brands': Brand.objects.all(),
    })


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related('category', 'brand').prefetch_related('gallery', 'variants'),
        slug=slug,
        is_active=True,
    )
    related_products = Product.objects.filter(category=product.category, is_active=True).exclude(id=product.id)[:4]
    return render(request, 'products/detail.html', {'product': product, 'related_products': related_products})


def search_suggestions(request):
    q = request.GET.get('q', '').strip()
    results = []
    if q:
        results = list(Product.objects.filter(name__icontains=q, is_active=True).values('name', 'slug')[:6])
    return JsonResponse({'results': results})

# Create your views here.
