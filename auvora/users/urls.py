from django.urls import path
from . import views


urlpatterns = [
    path('auth/', views.auth, name='auth'),
    path('profile/', views.profile, name='profile'),
    path('profile/<int:id>/', views.profile_by_id, name='profile'),
    path('profile/<str:slug>/', views.profile_by_slug, name='profile-slug'),
    path('profile/listings/', views.profile_listings, name='profile-listings'),
    path('profile/settings/', views.profile_settings, name='profile-settings'),
    path('logout/', views.logout_view, name='logout'),
    path('api/city-search/', views.city_search, name='city_search')
]