from django.urls import path
from .views import *

urlpatterns = [
    path('bill/<int:id>/payment/', payment, name='payment'),
    path('bills/', all_bills, name='bills'),
    path('bill/<int:id>/', one_bill, name='bill'),
    path('bill/<int:id>/delete/', delete_bill, name='delete_bill'),
    path('bill/create/', create_bill, name='create_bill'),
    path('bill/<int:id>/pdf/', generate_bill_pdf, name='generate_bill_pdf'),
    path('order/<int:id>/pdf/', generate_order_pdf, name='generate_order_pdf'),
]
