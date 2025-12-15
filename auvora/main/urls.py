from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings


urlpatterns = [
    path('', views.index, name='home'),
    path('post-listings', views.post_listings, name='post-listings'),
    path('create-listing', views.create_listing, name='create-listing'),
    path('listing/<int:pk>', views.listing_detail, name='listing-detail'),
    path('listing/<int:pk>/', views.listing_detail, name='listing'),
    path('catalog/', views.catalog, name='catalog-all'),
    path('catalog/<int:id>', views.catalog, name='catalog'),
    path('search', views.search, name='search'),
    path('api/cities/', views.cities_search, name='cities-search'),
    path('favorite/<int:listing_id>/toggle/', views.toggle_favorite, name='toggle-favorite'),
    path('listing/<int:pk>/mark-sold/', views.mark_sold, name='mark-sold'),
    path('listing/<int:pk>/review/', views.leave_review, name='leave-review'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)