from django import forms
from main.models import Cities
from .models import CustomUser


class RegisterForm(forms.Form):
    first_name = forms.CharField(
        max_length=100,
        label='Имя',
        widget=forms.TextInput(attrs={
            'id': 'reg-name',
            'class': 'input',
            'placeholder': 'Иван Иванов',
            'required': 'required',
            'maxlength': '100'
        })
    )

    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'id': 'reg-email',
            'class': 'input',
            'placeholder': 'name@example.com',
            'required': 'required'
        })
    )

    city = forms.CharField(
        max_length=100,
        label='Город',
        widget=forms.TextInput(attrs={
            'id': 'city-input',
            'name': 'city',
            'class': 'input',
            'placeholder': 'Начните вводить...',
            'autocomplete': 'off',
            'required': 'required'
        })
    )

    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={
            'id': 'reg-password',
            'class': 'input',
            'placeholder': 'Придумайте пароль',
            'required': 'required',
            'minlength': '6'
        })
    )

    def clean_email(self):
        email = self.cleaned_data['email']
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("Этот email уже используется")
        return email

    def clean_city(self):
        city_name = self.cleaned_data['city']
        if not Cities.objects.filter(name__iexact=city_name).exists():
            raise forms.ValidationError("Выберите город из списка")
        return city_name


class LoginPasswordForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'id': 'login-email',
            'class': 'input',
            'placeholder': 'name@example.com',
            'required': 'required'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'id': 'login-password',
            'class': 'input',
            'placeholder': 'Ваш пароль',
            'required': 'required'
        })
    )


class LoginMailForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'id': 'auth-email-input',
            'class': 'input',
            'placeholder': 'name@example.com',
            'required': 'required'
        })
    )


class CodeVerificationForm(forms.Form):
    code_input = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'id': 'code-input',
            'class': 'input',
            'maxlength': '6',
            'inputmode': 'numeric',
            'placeholder': 'XXXXXX',
            'style': 'letter-spacing: 8px; font-size: 24px; text-align: center; font-weight: 600;',
            'required': 'required',
            'autofocus': 'autofocus'
        })
    )

    def clean_code_input(self):
        code = self.cleaned_data['code_input']
        if not code.isdigit():
            raise forms.ValidationError("Только цифры")
        return code