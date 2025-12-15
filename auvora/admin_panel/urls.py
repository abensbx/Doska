from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings


urlpatterns = [
    path('', views.admin_home, name="admin-home"),
    path('listings/', views.admin_listings, name="admin-listings"),
    path('listings/<int:pk>/', views.admin_listing_detail, name="admin-listing-detail"),
    path('categories/', views.admin_categories, name='admin-categories'),
    path('add-category/', views.add_category, name='add-category'),
    path('edit-category/<int:id_category>/', views.edit_category, name='edit-category'),
    path('users/', views.admin_user, name="admin-user"),
    path('complaints/', views.admin_complaints, name="admin-complaints"),
    path('logs/', views.admin_logs, name="admin-logs"),
    path('cities/', views.admin_cities, name="admin-cities"),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)