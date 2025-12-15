from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.text import slugify


class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_admin', True)
        return self.create_user(email, password, **extra_fields)
        

class CustomUser(AbstractUser):
    username = None
    is_superuser = None
    is_staff = None
    last_name = None
    last_login = None
    first_name = None
    email = models.EmailField(unique=True)
    is_admin = models.BooleanField(default=False)
    last_activity = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    class Meta:
        db_table = 'Users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email

class Profiles(models.Model):
    name = models.CharField(max_length=150)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    sales_count = models.PositiveIntegerField(default=0)
    reviews_count = models.PositiveIntegerField(default=0)
    city = models.ForeignKey('main.Cities', on_delete=models.SET_NULL, null=True, blank=True, related_name='profiles')
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    username_slug = models.CharField(max_length=100, unique=True, db_index=True, null=True, blank=True)

    class Meta:
        db_table = 'Profiles'
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'

    def __str__(self):
        return f"{self.name} (@{self.username_slug})" if self.username_slug else self.name