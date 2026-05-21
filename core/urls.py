from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('service-worker.js', views.service_worker, name='service_worker'),
    path('api/chatbot/message/', views.chatbot_message, name='chatbot_message'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('newsletter/', views.newsletter, name='newsletter'),
]
