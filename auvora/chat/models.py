from django.db import models
from django.conf import settings
from main.models import Listings

class Chats(models.Model):
    listing = models.ForeignKey(Listings, on_delete=models.CASCADE, related_name='chats')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='buyer_chats')
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='seller_chats')
    last_message = models.DateTimeField(auto_now=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Chat'
        verbose_name_plural = 'Chats'
        db_table = 'Chats'
        ordering = ['-last_message']
        unique_together = ('listing', 'buyer', 'seller')

    def __str__(self):
        return f"Chat between {self.buyer.email} and {self.seller.email}"

class Messages(models.Model):
    chat = models.ForeignKey(Chats, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField(max_length=512)
    send_at = models.DateTimeField(auto_now_add=True, db_index=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        db_table = 'Messages'
        ordering = ['send_at']

    def __str__(self):
        return f"Message from {self.sender.email} in Chat {self.chat.id}"