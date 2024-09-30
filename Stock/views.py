from django.shortcuts import render, redirect
from .models import Piece, Category
from .forms import PieceForm, CategoryForm

def home(request):
    return print('Hello World')

# Category views
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'category_list.html', {'categories': categories})

def category_detail(request, id):
    category = Category.objects.get(id=id)
    return render(request, 'category_detail.html', {'category': category})

def category_create(request):
    form = CategoryForm(request.POST)
    try:
        if request.method == 'POST':
            if form.is_valid():
                category = form.save()
                return redirect('category_detail', id=category.id) 
        else:
            form = CategoryForm()
    except Exception as e:
        print(e)
        return render(request, 'category_form.html', {'form': form, 'error': e})
    
    return render(request, 'category_form.html', {'form': form})
