from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('about', views.about, name='about'),
    path('seller-request', views.seller_request, name='seller_request'),
    
    # Admin clicks this
    path('approve/<int:request_id>', views.approve_request, name='approve_request'),
    
    # Seller clicks this (from email)
    path('pay-now/<int:request_id>', views.payment_page, name='payment_page'),
    path('confirm-payment/<int:request_id>', views.confirm_payment, name='confirm_payment'),
    
    path('reject/<int:request_id>', views.reject_request, name='reject_request'),
]