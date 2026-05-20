from django.contrib import messages
from django.shortcuts import redirect, render

from products.models import Category, Product


def home(request):
    return render(request, 'pages/home.html', {
        'featured_products': Product.objects.filter(is_active=True, featured=True)[:8],
        'flash_products': Product.objects.filter(is_active=True, flash_sale=True)[:4],
        'categories': Category.objects.filter(is_active=True)[:6],
    })


def about(request):
    return render(request, 'pages/about.html')


def contact(request):
    if request.method == 'POST':
        messages.success(request, 'Thanks for reaching out. This demo stores no contact messages yet.')
        return redirect('contact')
    return render(request, 'pages/contact.html')


def newsletter(request):
    if request.method == 'POST':
        messages.success(request, 'You are subscribed to the demo newsletter.')
    return redirect('home')

# Create your views here.
