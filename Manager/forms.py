from django import forms
from .models import *       
        
        
'''class BillRowForm(forms.ModelForm):
    class Meta:
        model = BillRow
        fields = ['item', 'quantity', 'unit_price']
        
        labels = {
            'item': 'Item',
            'quantity': 'Quantity',
            'unit_price': 'Unit Price'
        }
        
        widgets = {
            'item': forms.Select(attrs={'class': 'form-control col-md-10', 'name': 'item'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control col-md-12', 'name': 'quantity'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control col-md-12', 'name': 'unit_price'})
        }'''
        
# test 2 create function
'''
BillRowFormSet = forms.inlineformset_factory(
    Bill,
    BillRow,
    form=BillRowForm,
    extra=1,  # Set to 1 for initial extra row
    can_delete=False,
    min_num=1,
)'''

# test 3 create function
'''
class MultipleBillRowForm(forms.Form):
    bill_rows_json = forms.CharField(widget=forms.HiddenInput(), required=False)
'''

# test 4 create function

class BillRowJSONForm(forms.Form):
    item = forms.CharField(max_length=100)
    quantity = forms.IntegerField()
    unit_price = forms.DecimalField(max_digits=10, decimal_places=2)

class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ['customer_name', 'customer_address', 'customer_phone', 'payement_type']
        
        labels = {
            'customer_name': 'Nom du client',
            'customer_address': 'Adresse du client',
            'customer_phone': 'Téléphone du client',
            'payement_type': 'Type de payement',
        }
        
        widgets = {
            'customer_name': forms.TextInput(attrs={'class': 'form-control'}),
            'customer_address': forms.TextInput(attrs={'class': 'form-control'}),
            'customer_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'payement_type': forms.Select(attrs={'class': 'custom-select'}),
        }
        
class PaymentForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ['payement_type']
        
        labels = {
            'payement_type': 'Type de payement',
        }
        
        widgets = {
            'payement_type': forms.Select(attrs={'class': 'form-control'}),
        }
        
