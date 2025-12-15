from django import forms
from main.models import Categories

class AddCategoryForm(forms.ModelForm):
    parent = forms.ModelChoiceField(
        queryset=Categories.objects.filter(parent__isnull=True),
        required=False,
        empty_label="— Главная категория —",
        label="Родительская категория"
    )
    
    class Meta:
        model = Categories
        fields = ['name', 'image', 'parent']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Введите название категории',
                'maxlength': '14',
                'required': 'required'
            }),
            'image': forms.FileInput(attrs={
                'accept': 'image/*',
                'required': 'required'
            })
        }