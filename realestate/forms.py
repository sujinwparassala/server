from django import forms
from .models import RealEstateProfile


class RealEstateProfileForm(forms.ModelForm):
    class Meta:
        model = RealEstateProfile
        fields = [
            'name',
            'phone',
            'city',
            'address',
            'occupation',
            'budget',
            'profile_image',
        ]

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'occupation': forms.TextInput(attrs={'class': 'form-control'}),
            'budget': forms.NumberInput(attrs={'class': 'form-control'}),
        }

