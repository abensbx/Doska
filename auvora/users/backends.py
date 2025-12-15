from django.contrib.auth import get_user_model
from django.contrib.auth.backends import BaseBackend
from django.contrib.auth.hashers import check_password

User = get_user_model()

class PasswordlessAuthBackend(BaseBackend):
    def authenticate(self, request, email=None, password=None, verification_code=None, **kwargs):
        if not email:
            return None

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return None

        if password is not None:
            if check_password(password, user.password):
                return user
            return None

        if verification_code is not None:
            if request.session.get('verification_code') == verification_code:
                return user
            return None

        return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None