from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings


urlpatterns = [
    path('', views.mychats, name='mychats'),
    path('chat/<int:listing_id>', views.chat, name='chat'),
    path('api/messages/<int:chat_id>/', views.get_messages, name='get_messages'),
]
    
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)