from django.urls import path

from . import views

urlpatterns = [
    path('<int:order_id>/', views.payment_start, name='payment_start'),
    path('<int:order_id>/success/', views.payment_success, name='payment_success'),
    path('<int:order_id>/failure/', views.payment_failure, name='payment_failure'),
]
