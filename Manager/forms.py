from django import forms
from .models import *       
        
        
class BillRowForm(forms.ModelForm):
    class Meta:
        model = BillRow
        fields = ['item', 'quantity']
        
        labels = {
            'item': 'Item',
            'quantity': 'Quantity'
        }
        
        widgets = {
            'item': forms.Select(attrs={'class': 'form-control col-md-10', 'name': 'item'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control col-md-12', 'name': 'quantity'})
        }
        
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

class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ['customer_name', 'table']
        
        labels = {
            'customer_name': 'Nom du client',
            'table': 'Table Number',
        }
        
        widgets = {
            'customer_name': forms.TextInput(attrs={'class': 'form-control'}),
            'table': forms.TextInput(attrs={'class': 'form-control'}),
        }
        
class PaymentForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ['payement_type']
        
        labels = {
            'payement_type': 'Payment Type',
        }
        
        widgets = {
            'payement_type': forms.Select(attrs={'class': 'form-control'}),
        }
        
