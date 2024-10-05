from django.urls import path
from . import views

urlpatterns = [
    path('orders/', views.all_orders, name='orders'),
    path('order/<int:id>/', views.one_order, name='order'),
    path('order/<int:id>/validate/', views.validate_order, name='validate_order'),
    path('order/<int:id>/delete/', views.delete_order, name='delete_order'),
    path('bills/', views.all_bills, name='bills'),
    path('bill/<int:id>/', views.one_bill, name='bill'),
    path('bill/<int:id>/delete/', views.delete_bill, name='delete_bill'),
    path('bill/create/', views.create_bill, name='create_bill'),
    path('bill/<int:id>/pdf/', views.generate_bill_pdf, name='generate_bill_pdf'),
    path('order/<int:id>/pdf/', views.generate_order_pdf, name='generate_order_pdf'),
]
