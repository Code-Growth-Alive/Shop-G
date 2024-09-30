from django.shortcuts import render
from .models import Piece, Category

def home(request):
    return print('Hello World')

# Category views
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'category_list.html', {'categories': categories})

def category_detail(request, id):
    category = Category.objects.get(id=id)
    return render(request, 'category_detail.html', {'category': category})


