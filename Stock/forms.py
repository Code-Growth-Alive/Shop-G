from django.forms import ModelForm
from .models import Piece, Category

class PieceForm(ModelForm):
    class Meta:
        model = Piece
        fields = ['name', 'description', 'qte', 'category']
        

class CategoryForm(ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']