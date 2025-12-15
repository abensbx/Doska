from django.db import models
from django.conf import settings
from django.urls import reverse


class Cities(models.Model):
    name = models.CharField(max_length=100, unique=True, db_index=True)
    region = models.CharField(max_length=100, null=True, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_popular = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'City'
        verbose_name_plural = 'Cities'
        db_table = 'Cities'

    def __str__(self):
        return self.name

class Categories(models.Model):
    name = models.CharField(max_length=14)
    image = models.ImageField(upload_to='categories/')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        db_table = 'Categories'

    def __str__(self):
        return self.name

class Listings(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('moderation', 'На модерации'),
        ('active', 'Активно'),
        ('rejected', 'Отклонено'),
        ('sold', 'Продано'),
        ('archived', 'Архивировано'),
    ]
    
    title = models.CharField(max_length=200)
    preview = models.CharField(max_length=300, null=True, blank=True)
    location = models.CharField(max_length=150, null=True, blank=True)
    address = models.CharField(max_length=300, null=True, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    is_negotiable = models.BooleanField(default=False)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    rejection_reason = models.TextField(null=True, blank=True)

    city = models.ForeignKey(Cities, on_delete=models.SET_NULL, null=True, blank=True, related_name='listings')
    category = models.ForeignKey(Categories, on_delete=models.SET_NULL, null=True, blank=True, related_name='listings')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='listings')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='purchases')
    sold_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Listing'
        verbose_name_plural = 'Listings'
        db_table = 'Listings'
        ordering = ['-created_at']

    def get_absolute_url(self):
        return reverse('listing-detail', kwargs={'pk': self.pk})

    def __str__(self):
        return self.title
    
def listing_photo_path(instance, filename):
    import uuid
    ext = filename.split('.')[-1]
    new_filename = f"{uuid.uuid4().hex}.{ext}"
    return f"listings/{new_filename}"

class ListingPhotos(models.Model):
    listing = models.ForeignKey(Listings, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to=listing_photo_path)
    order = models.PositiveIntegerField(default=0)
    is_main = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Listing Photo'
        verbose_name_plural = 'Listing Photos'
        db_table = 'ListingPhotos'
        ordering = ['order']

    def __str__(self):
        return f"Photo for {self.listing.title}"

class Favorites(models.Model):
    added_at = models.DateTimeField(auto_now_add=True, db_index=True)
    listing = models.ForeignKey(Listings, on_delete=models.CASCADE, related_name='favorites')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')

    class Meta:
        db_table = 'Favorites'
        unique_together = ('user', 'listing')
        verbose_name = 'Favorite'
        verbose_name_plural = 'Favorites'

    def __str__(self):
        return f"{self.user.email} - {self.listing.title}"


class Reviews(models.Model):
    listing = models.ForeignKey(Listings, on_delete=models.CASCADE, related_name='reviews')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews_given')
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews_received')
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(max_length=1000, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'Reviews'
        unique_together = ('listing', 'buyer')
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'

    def __str__(self):
        return f"Review by {self.buyer.email} for {self.seller.email}"