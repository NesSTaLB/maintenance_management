from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import MaintenanceRequest, Technician, CustomUser, Client, Project, Product, NewPriceOffer  # تعديل هنا

class MaintenanceRequestForm(forms.ModelForm):
    class Meta:
        model = MaintenanceRequest
        fields = ['air_conditioner', 'assigned_to', 'status', 'description']

class TechnicianForm(forms.ModelForm):
    class Meta:
        model = Technician
        fields = ['user', 'name', 'phone_number', 'specialization']

        widgets = {
            'user': forms.Select(attrs={'class': 'form-control'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
        }

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['name', 'phone_number', 'address']

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control'}),
        }

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'name', 'phone_number', 'password1', 'password2']

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'client', 'start_date', 'end_date', 'description']

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'client': forms.Select(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control'}),
        }

    def clean(self):
        data = super().clean()
        start, end = data.get('start_date'), data.get('end_date')
        if start and end and end < start:
            self.add_error('end_date', 'End date must be on or after start date.')
        return data

class ProductForm(forms.ModelForm):
    def clean_price(self):
        value = self.cleaned_data['price']
        if value < 0:
            raise forms.ValidationError('Price must not be negative.')
        return value

    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'stock_quantity', 'unit', 'category']
        
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'اسم المنتج'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'وصف المنتج'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'سعر المنتج'}),
        }

class PriceOfferForm(forms.ModelForm):  # يمكنك الاحتفاظ بهذا النموذج إذا كانت لديك متطلبات معينة
    class Meta:
        model = NewPriceOffer  # تعديل هنا
        fields = ['product', 'client', 'discount', 'expiration_date', 'status']
        
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'client': forms.Select(attrs={'class': 'form-control'}),
            'discount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'نسبة الخصم (%)'}),
        }

    def clean_discount(self):
        value = self.cleaned_data['discount']
        if not 0 <= value <= 100:
            raise forms.ValidationError('Discount must be between 0 and 100.')
        return value
