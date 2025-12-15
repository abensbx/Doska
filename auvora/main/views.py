from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.contrib import messages
from .models import ListingPhotos, Listings, Categories, Cities, Favorites, Reviews
from django.db.models import Q
from .forms import ListingForm
from django.conf import settings
from django.utils import translation
from django.http import HttpResponseNotFound, HttpResponse, JsonResponse
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST


def index(request):
    listings = Listings.objects.filter(status='active')
    categories = Categories.objects.filter(parent__isnull=True)
    
    favorite_ids = []
    if request.user.is_authenticated:
        favorite_ids = list(Favorites.objects.filter(user=request.user).values_list('listing_id', flat=True))
    
    return render(request, 'main/index.html', {
        'listings': listings, 
        'categories': categories,
        'favorite_ids': favorite_ids
    })


@login_required(login_url=reverse_lazy('auth'))
def post_listings(request):
    from django.http import JsonResponse
    
    categories = Categories.objects.filter(parent__isnull=True).prefetch_related('children')
    cities = Cities.objects.filter(is_active=True).order_by('name')
    
    user_city = None
    if hasattr(request.user, 'profile') and request.user.profile.city:
        user_city = request.user.profile.city
    
    if request.method == 'POST':
        try:
            title = request.POST.get('title', '').strip()
            category_id = request.POST.get('category')
            city_id = request.POST.get('city')
            address = request.POST.get('address', '').strip()
            price = request.POST.get('price') or None
            is_negotiable = request.POST.get('is_negotiable') == 'on'
            description = request.POST.get('description', '').strip()
            photos = request.FILES.getlist('photos')
            
            if not title or not category_id or not city_id or not description:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'error': 'Заполните все обязательные поля'})
                messages.error(request, 'Заполните все обязательные поля')
                return redirect('post-listings')
            
            listing = Listings.objects.create(
                title=title,
                category=Categories.objects.get(id=category_id),
                city=Cities.objects.get(id=city_id),
                address=address,
                price=price if not is_negotiable else None,
                is_negotiable=is_negotiable,
                description=description,
                user=request.user,
                status='moderation'
            )
            
            for i, photo in enumerate(photos):
                photo_obj = ListingPhotos.objects.create(
                    listing=listing,
                    image=photo,
                    order=i,
                    is_main=(i == 0)
                )
                if i == 0:
                    listing.preview = str(photo_obj.image)
                    listing.save()
            
            messages.success(request, 'Объявление отправлено на модерацию!')
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'redirect': f'/listing/{listing.pk}'})
            return redirect('listing-detail', pk=listing.pk)
            
        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': str(e)})
            messages.error(request, f'Ошибка: {e}')
    
    return render(request, 'main/post-listings.html', {
        'categories': categories,
        'cities': cities,
        'user_city': user_city
    })


@login_required(login_url=reverse_lazy('auth'))
def create_listing(request):
    from .forms import ListingStepOneForm, ListingStepTwoForm
    from django.http import JsonResponse
    import json
    
    draft_id = request.session.get('listing_draft_id')
    if draft_id:
        try:
            listing = Listings.objects.get(id=draft_id, user=request.user, status='draft')
        except Listings.DoesNotExist:
            listing = None
    else:
        listing = None
    
    if request.method == 'POST':
        step = request.POST.get('step', '1')
        
        if step == '1':
            form = ListingStepOneForm(request.POST)
            if form.is_valid():
                if not listing:
                    listing = Listings.objects.create(
                        user=request.user,
                        status='draft',
                        title='',
                        description=''
                    )
                    request.session['listing_draft_id'] = listing.id
                
                listing.category = form.cleaned_data['category']
                listing.title = form.cleaned_data['title']
                listing.price = form.cleaned_data['price'] if not form.cleaned_data['is_negotiable'] else None
                listing.is_negotiable = form.cleaned_data['is_negotiable']
                listing.city = form.cleaned_data['city']
                listing.address = form.cleaned_data['address']
                listing.description = form.cleaned_data['description']
                listing.save()
                
                return JsonResponse({'success': True, 'next_step': 2})
            else:
                return JsonResponse({'success': False, 'errors': form.errors})
        
        elif step == '2':
            if listing:
                photos = request.FILES.getlist('photos')
                photo_order = json.loads(request.POST.get('photo_order', '[]'))
                
                listing.photos.all().delete()
                
                for i, photo in enumerate(photos):
                    is_main = i == 0
                    ListingPhotos.objects.create(
                        listing=listing,
                        image=photo,
                        order=i,
                        is_main=is_main
                    )
                    if is_main:
                        listing.preview = str(photo)
                
                listing.save()
                return JsonResponse({'success': True, 'next_step': 3})
            
        elif step == '3':
            if listing:
                listing.status = 'moderation'
                listing.save()
                
                if 'listing_draft_id' in request.session:
                    del request.session['listing_draft_id']
                
                messages.success(request, 'Объявление отправлено на модерацию')
                return JsonResponse({
                    'success': True, 
                    'redirect': listing.get_absolute_url()
                })
    
    categories = Categories.objects.filter(parent__isnull=True).prefetch_related('children')
    cities = Cities.objects.filter(is_active=True).order_by('name')
    
    context = {
        'categories': categories,
        'cities': cities,
        'listing': listing,
    }
    
    return render(request, 'main/create-listing.html', context)


def listing_detail(request, pk):
    translation.activate('ru')

    try:
        listing = get_object_or_404(Listings, id=pk)
        
        if request.method == 'POST' and request.user.is_authenticated:
            if 'approve' in request.POST and listing.status != 'active':
                if request.user.is_admin == True and request.user != listing.user:
                    listing.status = 'active'
                    listing.save()
                    return redirect('admin-listings')
            
            elif 'delete' in request.POST:
                if request.user == listing.user or request.user.is_admin == True:
                    listing.delete()
                    if request.user.is_admin == True:
                        return redirect('admin-listings')
                    else:
                        return redirect('profile-slug', slug=request.user.profile.username_slug)
        
        can_view = (
            listing.status == 'active' or 
            (request.user.is_authenticated and request.user == listing.user) or
            (request.user.is_authenticated and request.user.is_admin)
        )
        
        if not can_view:
            return HttpResponseNotFound()
        
        photos = ListingPhotos.objects.filter(listing=listing).order_by('order')
        
        if request.user != listing.user:
            listing.views_count += 1
            listing.save(update_fields=['views_count'])
        
        is_favorite = False
        if request.user.is_authenticated:
            is_favorite = Favorites.objects.filter(user=request.user, listing=listing).exists()
        
        chats = []
        if request.user.is_authenticated and request.user == listing.user:
            from chat.models import Chats
            chats = Chats.objects.filter(listing=listing).select_related('buyer__profile')
        
        has_review = False
        if request.user.is_authenticated and listing.buyer == request.user:
            has_review = Reviews.objects.filter(listing=listing, buyer=request.user).exists()
        
    except:
        return HttpResponseNotFound()
    
    return render(request, 'main/listing.html', {
        'listing': listing, 
        'photos': photos, 
        'is_favorite': is_favorite,
        'chats': chats,
        'has_review': has_review
    })


def catalog(request, id=None):
    categories = Categories.objects.filter(parent__isnull=True)
    cities = Cities.objects.filter(is_active=True, is_popular=True).order_by('name')[:20]
    
    listings = Listings.objects.filter(status='active').select_related('city', 'category', 'user')
    
    category = None
    if id:
        try:
            category = Categories.objects.get(id=id)
            subcategories = Categories.objects.filter(parent=category)
            if subcategories.exists():
                listings = listings.filter(Q(category=category) | Q(category__in=subcategories))
            else:
                listings = listings.filter(category=category)
        except Categories.DoesNotExist:
            pass
    
    category_id = request.GET.get('category')
    if category_id:
        try:
            category = Categories.objects.get(id=category_id)
            subcategories = Categories.objects.filter(parent=category)
            if subcategories.exists():
                listings = listings.filter(Q(category=category) | Q(category__in=subcategories))
            else:
                listings = listings.filter(category=category)
        except Categories.DoesNotExist:
            pass
    
    city_id = request.GET.get('city')
    if city_id:
        listings = listings.filter(city_id=city_id)
    
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    if price_min:
        listings = listings.filter(price__gte=price_min)
    if price_max:
        listings = listings.filter(price__lte=price_max)
    
    query = request.GET.get('q', '').strip()
    if query:
        listings = listings.filter(Q(title__icontains=query) | Q(description__icontains=query))
    
    sort = request.GET.get('sort', 'newest')
    if sort == 'price_asc':
        listings = listings.order_by('price')
    elif sort == 'price_desc':
        listings = listings.order_by('-price')
    elif sort == 'popular':
        listings = listings.order_by('-views_count')
    else:
        listings = listings.order_by('-created_at')
    
    favorite_ids = []
    if request.user.is_authenticated:
        favorite_ids = list(Favorites.objects.filter(user=request.user).values_list('listing_id', flat=True))
    
    city_name = ''
    if city_id:
        try:
            city_name = Cities.objects.get(id=city_id).name
        except Cities.DoesNotExist:
            pass
    
    context = {
        'listings': listings,
        'categories': categories,
        'cities': cities,
        'category': category,
        'favorite_ids': favorite_ids,
        'current_filters': {
            'category': category_id or (str(id) if id else ''),
            'city': city_id or '',
            'city_name': city_name,
            'price_min': price_min or '',
            'price_max': price_max or '',
            'q': query,
            'sort': sort,
        }
    }
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        html = render_to_string('main/catalog_listings.html', context, request=request)
        return HttpResponse(html)
    
    return render(request, 'main/catalog.html', context)
    

def search(request):
    query = request.GET.get('q', '')
    
    if query:
        results = Listings.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query),
            status='active'
        )[:10]
    else:
        results = []
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        html = render_to_string('main/search_results.html', {'results': results})
        return HttpResponse(html)
    
    return HttpResponseNotFound()


def cities_search(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'results': []})
    
    cities = Cities.objects.filter(name__icontains=query, is_active=True)[:10]
    results = [{'id': c.id, 'name': c.name} for c in cities]
    return JsonResponse({'results': results})


@require_POST
@login_required(login_url=reverse_lazy('auth'))
def toggle_favorite(request, listing_id):
    try:
        listing = get_object_or_404(Listings, id=listing_id)
        favorite, created = Favorites.objects.get_or_create(
            user=request.user,
            listing=listing
        )
        
        if not created:
            favorite.delete()
            return JsonResponse({'success': True, 'is_favorite': False})
        
        return JsonResponse({'success': True, 'is_favorite': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@require_POST
@login_required(login_url=reverse_lazy('auth'))
def mark_sold(request, pk):
    from chat.models import Chats
    from django.utils import timezone
    
    listing = get_object_or_404(Listings, id=pk)
    
    if listing.user != request.user:
        return JsonResponse({'success': False, 'error': 'Нет доступа'}, status=403)
    
    if listing.status != 'active':
        return JsonResponse({'success': False, 'error': 'Объявление не активно'}, status=400)
    
    buyer_id = request.POST.get('buyer_id')
    
    if buyer_id:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            buyer = User.objects.get(id=buyer_id)
            listing.buyer = buyer
        except User.DoesNotExist:
            pass
    
    listing.status = 'sold'
    listing.sold_at = timezone.now()
    listing.save()
    
    return JsonResponse({'success': True})


@require_POST
@login_required(login_url=reverse_lazy('auth'))
def leave_review(request, pk):
    listing = get_object_or_404(Listings, id=pk)
    
    if listing.buyer != request.user:
        return JsonResponse({'success': False, 'error': 'Только покупатель может оставить отзыв'}, status=403)
    
    if Reviews.objects.filter(listing=listing, buyer=request.user).exists():
        return JsonResponse({'success': False, 'error': 'Вы уже оставили отзыв'}, status=400)
    
    rating = request.POST.get('rating')
    comment = request.POST.get('comment', '')
    
    if not rating or int(rating) < 1 or int(rating) > 5:
        return JsonResponse({'success': False, 'error': 'Укажите оценку от 1 до 5'}, status=400)
    
    Reviews.objects.create(
        listing=listing,
        buyer=request.user,
        seller=listing.user,
        rating=int(rating),
        comment=comment
    )
    
    return JsonResponse({'success': True})
