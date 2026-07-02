# backend/api/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('search/', views.product_search_view, name='product_search'),
    path('optimize-cart/', views.optimize_cart_view, name='optimize_cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('auth/register/', views.register_view, name='register'),
    path('auth/login/', views.login_view, name='login'),
    path('auth/profile/', views.profile_view, name='profile'),
    path('auth/connect-whatsapp/', views.connect_whatsapp_view, name='connect_whatsapp'),
    path('whatsapp/webhook/', views.whatsapp_webhook_view, name='whatsapp_webhook'),
]
