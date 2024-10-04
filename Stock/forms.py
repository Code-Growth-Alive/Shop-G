from django import forms
from .models import Piece, Category

class PieceForm(forms.ModelForm):
    class Meta:
        model = Piece
        fields = ['name', 'description', 'qte', 'category', 'thumbnail']
        
        labels = {
            'name': 'Nom',
            'description': 'Description',
            'qte': 'Quantité',
            'category': 'Catégorie',
            'thumbnail': 'Illustration',
        }
        
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'qte': forms.NumberInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'thumbnail': forms.FileInput(attrs={'class': 'form-control-file', 'type':'image'}),
        }
        
class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']
        
        labels = {
            'name': 'Nom',
            'description': 'Description'
        }
        
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'})
        }