from django.urls import path
from .views import home, category_list, category_detail, category_create, category_update, category_delete, piece_list, piece_detail, piece_create, piece_update, piece_delete, add_category_piece, add_stock, remove_stock, piece_cat, inventaire

urlpatterns = [
    path('', piece_list, name='piece_list'),
    path('pieces/<int:id>/', piece_detail, name='piece_detail'),
    path('pieces/create/', piece_create, name='piece_create'),
    path('pieces/update/<int:id>/', piece_update, name='piece_update'),
    path('pieces/delete/<int:id>/', piece_delete, name='piece_delete'),
    path('pieces/add_stock/<int:id>/', add_stock, name='add_stock'),
    path('pieces/remove_stock/<int:id>/', remove_stock, name='remove_stock'),
    path('pieces/add_category_piece/<int:id>/', add_category_piece, name='add_category_piece'),
    path('pieces/category/<int:id>/', piece_cat, name='piece_cat'),
    path('categories/', category_list, name='category_list'),
    path('categories/<int:id>/', category_detail, name='category_detail'),
    path('categories/create/', category_create, name='category_create'),
    path('categories/update/<int:id>/', category_update, name='category_update'),
    path('categories/delete/<int:id>/', category_delete, name='category_delete'),
    path('inventaire/', inventaire, name='inventaire'),
]