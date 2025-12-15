from django import forms
from .models import Listings, Categories, Cities

class ListingForm(forms.ModelForm):
    class Meta:
        model = Listings
        fields = ['title', 'location', 'price', 'description']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'input-add-listings',
                'placeholder': 'Введите Заголовок',
                'maxlength': '128',
                'required': 'required'
            }),
            'location': forms.TextInput(attrs={
                'class': 'input-add-listings',
                'placeholder': 'Введите место',
                'maxlength': '256',
                'required': 'required'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'input-add-listings',
                'placeholder': 'Укажите цену',
                'min': '1',
                'max': '999999999',
                'required': 'required'
            }),
            'description': forms.Textarea(attrs={
                'id': 'aboutTextarea',
                'class': 'input-add-listings',
                'placeholder': 'Напишите описание',
                'maxlength': '2048',
                'cols': '0',
                'rows': '0',
                'required': 'required'
            }),
        }

class ListingStepOneForm(forms.Form):
    category = forms.ModelChoiceField(
        queryset=Categories.objects.filter(parent__isnull=False),
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'categorySelect'}),
        empty_label="Выберите категорию"
    )
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Введите заголовок объявления',
            'id': 'titleInput'
        })
    )
    price = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0',
            'id': 'priceInput'
        })
    )
    is_negotiable = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'id': 'negotiableCheck'
        })
    )
    city = forms.ModelChoiceField(
        queryset=Cities.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'citySelect'}),
        empty_label="Выберите город"
    )
    address = forms.CharField(
        max_length=300,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Укажите адрес (необязательно)',
            'id': 'addressInput'
        })
    )
    description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 6,
            'placeholder': 'Опишите ваш товар подробно...',
            'id': 'descriptionTextarea'
        })
    )

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result

class ListingStepTwoForm(forms.Form):
    photos = MultipleFileField(
        required=False,
        widget=MultipleFileInput(attrs={
            'accept': 'image/*',
            'class': 'form-control',
            'id': 'photoInput'
        })
    )