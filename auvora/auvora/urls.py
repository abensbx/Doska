from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', include('users.urls')),
    path('', include('main.urls')),
    path('mychats/', include('chat.urls')),
    path('admin/', include('admin_panel.urls'))
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)