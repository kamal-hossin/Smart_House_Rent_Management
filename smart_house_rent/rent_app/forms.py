from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Advertisement, RentRequest, Rating


class UserRegistrationForm(UserCreationForm):
    """User registration form"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')


class AdvertisementForm(forms.ModelForm):
    """Advertisement creation/edit form"""
    class Meta:
        model = Advertisement
        fields = [
            'title', 'description', 'category', 'rent_amount', 
            'location', 'bedrooms', 'bathrooms', 'area', 'image'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'cols': 40}),
            'rent_amount': forms.NumberInput(attrs={'step': '0.01'}),
        }


class RentRequestForm(forms.ModelForm):
    """Rent request form"""
    class Meta:
        model = RentRequest
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4, 'cols': 40, 'placeholder': 'Tell the owner about yourself and why you want to rent this property...'}),
        }


class RatingForm(forms.ModelForm):
    """Rating form"""
    class Meta:
        model = Rating
        fields = ['rating', 'review']
        widgets = {
            'rating': forms.Select(choices=[(i, f'{i} Star{"" if i == 1 else "s"}') for i in range(1, 6)]),
            'review': forms.Textarea(attrs={'rows': 4, 'cols': 40, 'placeholder': 'Share your experience...'}),
        }