from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseNotFound, JsonResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from main.models import Listings, Categories, Cities
from users.models import CustomUser
from .models import Complaints, AdminLogs
from .forms import AddCategoryForm
from django.contrib import messages


def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_admin:
            return HttpResponseNotFound()
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_home(request):
    today = timezone.now().date()
    
    new_listings_today = Listings.objects.filter(created_at__date=today).count()
    new_users_today = CustomUser.objects.filter(date_joined__date=today).count()
    new_complaints = Complaints.objects.filter(status='new').count()
    
    total_listings = Listings.objects.count()
    moderation_listings = Listings.objects.filter(status='moderation').count()
    active_listings = Listings.objects.filter(status='active').count()
    total_users = CustomUser.objects.count()
    
    context = {
        'new_listings_today': new_listings_today,
        'new_users_today': new_users_today,
        'new_complaints': new_complaints,
        'total_listings': total_listings,
        'moderation_listings': moderation_listings,
        'active_listings': active_listings,
        'total_users': total_users,
    }
    
    return render(request, 'admin/admin_home.html', context)


@admin_required
def admin_user(request):
    users = CustomUser.objects.all().annotate(
        listings_count=Count('listings')
    ).order_by('-date_joined')
    
    city_filter = request.GET.get('city')
    status_filter = request.GET.get('status')
    search_query = request.GET.get('q')
    
    if city_filter:
        users = users.filter(profile__city_id=city_filter)
    
    if status_filter == 'blocked':
        users = users.filter(is_active=False)
    elif status_filter == 'active':
        users = users.filter(is_active=True)
    
    if search_query:
        users = users.filter(
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    if request.method == 'POST':
        action = request.POST.get('action')
        user_id = request.POST.get('user_id')
        
        try:
            user = CustomUser.objects.get(id=user_id)
            
            if user.id == request.user.id:
                messages.error(request, 'Нельзя изменять свой аккаунт')
                return redirect('admin-user')
            
            if action == 'toggle_admin':
                user.is_admin = not user.is_admin
                user.save()
                AdminLogs.objects.create(
                    admin=request.user,
                    user=user,
                    action_type='toggle_admin',
                    details={'is_admin': user.is_admin}
                )
                messages.success(request, f'Статус администратора изменен для {user.email}')
            
            elif action == 'toggle_active':
                user.is_active = not user.is_active
                user.save()
                AdminLogs.objects.create(
                    admin=request.user,
                    user=user,
                    action_type='toggle_active',
                    details={'is_active': user.is_active}
                )
                status = 'разблокирован' if user.is_active else 'заблокирован'
                messages.success(request, f'Пользователь {user.email} {status}')
            
            return redirect('admin-user')
        
        except CustomUser.DoesNotExist:
            messages.error(request, 'Пользователь не найден')
    
    cities = Cities.objects.filter(is_active=True).order_by('name')
    
    context = {
        'users': users,
        'cities': cities,
    }
    
    return render(request, 'admin/admin_user.html', context)


@admin_required
def admin_listings(request):
    listings = Listings.objects.select_related('user', 'category', 'city').all()
    
    status_filter = request.GET.get('status', 'moderation')
    city_filter = request.GET.get('city')
    category_filter = request.GET.get('category')
    search_query = request.GET.get('q')
    
    if status_filter:
        listings = listings.filter(status=status_filter)
    
    if city_filter:
        listings = listings.filter(city_id=city_filter)
    
    if category_filter:
        listings = listings.filter(category_id=category_filter)
    
    if search_query:
        listings = listings.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    if request.method == 'POST':
        action = request.POST.get('action')
        listing_ids = request.POST.getlist('listing_ids')
        
        own_listings = Listings.objects.filter(id__in=listing_ids, user=request.user).count()
        if own_listings > 0:
            listing_ids = list(Listings.objects.filter(id__in=listing_ids).exclude(user=request.user).values_list('id', flat=True))
            messages.warning(request, f'Свои объявления ({own_listings} шт.) пропущены')
        
        if listing_ids:
            if action == 'approve':
                Listings.objects.filter(id__in=listing_ids).update(status='active')
                AdminLogs.objects.create(
                    admin=request.user,
                    action_type='bulk_approve',
                    details={'count': len(listing_ids)}
                )
                messages.success(request, f'Одобрено объявлений: {len(listing_ids)}')
            
            elif action == 'reject':
                reason = request.POST.get('rejection_reason', 'Не указана')
                Listings.objects.filter(id__in=listing_ids).update(
                    status='rejected',
                    rejection_reason=reason
                )
                AdminLogs.objects.create(
                    admin=request.user,
                    action_type='bulk_reject',
                    details={'count': len(listing_ids), 'reason': reason}
                )
                messages.success(request, f'Отклонено объявлений: {len(listing_ids)}')
            
            elif action == 'delete':
                Listings.objects.filter(id__in=listing_ids).delete()
                AdminLogs.objects.create(
                    admin=request.user,
                    action_type='bulk_delete',
                    details={'count': len(listing_ids)}
                )
                messages.success(request, f'Удалено объявлений: {len(listing_ids)}')
        
        return redirect('admin-listings')
    
    cities = Cities.objects.filter(is_active=True).order_by('name')
    categories = Categories.objects.filter(parent__isnull=True).prefetch_related('children')
    
    context = {
        'listings': listings,
        'cities': cities,
        'categories': categories,
        'current_status': status_filter,
    }
    
    return render(request, 'admin/admin_listings.html', context)


def admin_categories(request):
    if request.user.is_admin is False:
        return HttpResponseNotFound()
    
    categories = Categories.objects.all()
    return render(request, 'admin/admin_categories.html', {'categories': categories})


def add_category(request):
    if request.user.is_admin is False:
        return HttpResponseNotFound()
    
    if request.method == 'POST':
        form = AddCategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin-categories')
    else:
        form = AddCategoryForm()

    return render(request, 'admin/add_category.html', {'form': form})


def edit_category(request, id_category):
    if request.user.is_admin is False:
        return HttpResponseNotFound()
    
    category = Categories.objects.get(id=id_category)

    if request.method == 'POST':
        if 'del' in request.POST:
            category.delete()
            return redirect('admin-categories')

        else:
            form = AddCategoryForm(request.POST, request.FILES, instance=category)
            form.fields['parent'].queryset = Categories.objects.filter(parent__isnull=True).exclude(id=category.id)
            if form.is_valid():
                form.save()
                return redirect('admin-categories')

    else:
        form = AddCategoryForm(instance=category)
        form.fields['parent'].queryset = Categories.objects.filter(parent__isnull=True).exclude(id=category.id)
    
    return render(request, 'admin/edit_category.html', {'form': form})


@admin_required
def admin_listing_detail(request, pk):
    listing = get_object_or_404(Listings, pk=pk)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if listing.user.id == request.user.id:
            messages.error(request, 'Нельзя модерировать свои объявления')
            return redirect('admin-listings')
        
        if action == 'approve':
            listing.status = 'active'
            listing.rejection_reason = None
            listing.save()
            AdminLogs.objects.create(
                admin=request.user,
                listing=listing,
                action_type='approve_listing',
                details={'listing_id': listing.id, 'title': listing.title}
            )
            messages.success(request, 'Объявление одобрено')
        
        elif action == 'reject':
            reason = request.POST.get('rejection_reason')
            listing.status = 'rejected'
            listing.rejection_reason = reason
            listing.save()
            AdminLogs.objects.create(
                admin=request.user,
                listing=listing,
                action_type='reject_listing',
                details={'listing_id': listing.id, 'reason': reason}
            )
            messages.success(request, 'Объявление отклонено')
        
        elif action == 'delete':
            AdminLogs.objects.create(
                admin=request.user,
                action_type='delete_listing',
                details={'listing_id': listing.id, 'title': listing.title}
            )
            listing.delete()
            messages.success(request, 'Объявление удалено')
            return redirect('admin-listings')
        
        return redirect('admin-listing-detail', pk=pk)
    
    context = {
        'listing': listing,
    }
    
    return render(request, 'admin/admin_listing_detail.html', context)


@admin_required
def admin_complaints(request):
    complaints = Complaints.objects.select_related('listing', 'user', 'moderator').all()
    
    status_filter = request.GET.get('status', 'new')
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    
    complaints = complaints.order_by('-created_at')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        complaint_id = request.POST.get('complaint_id')
        
        try:
            complaint = Complaints.objects.get(id=complaint_id)
            
            if action == 'reject_complaint':
                complaint.status = 'rejected'
                complaint.moderator = request.user
                complaint.save()
                AdminLogs.objects.create(
                    admin=request.user,
                    listing=complaint.listing,
                    action_type='reject_complaint',
                    details={'complaint_id': complaint.id}
                )
                messages.success(request, 'Жалоба отклонена')
            
            elif action == 'hide_listing':
                complaint.listing.status = 'archived'
                complaint.listing.save()
                complaint.status = 'resolved'
                complaint.moderator = request.user
                complaint.save()
                AdminLogs.objects.create(
                    admin=request.user,
                    listing=complaint.listing,
                    action_type='hide_listing_by_complaint',
                    details={'complaint_id': complaint.id, 'listing_id': complaint.listing.id}
                )
                messages.success(request, 'Объявление скрыто')
            
            elif action == 'block_user':
                if complaint.listing.user.id == request.user.id:
                    messages.error(request, 'Нельзя заблокировать себя')
                    return redirect('admin-complaints')
                
                complaint.listing.user.is_active = False
                complaint.listing.user.save()
                complaint.status = 'resolved'
                complaint.moderator = request.user
                complaint.save()
                AdminLogs.objects.create(
                    admin=request.user,
                    user=complaint.listing.user,
                    action_type='block_user_by_complaint',
                    details={'complaint_id': complaint.id, 'user_id': complaint.listing.user.id}
                )
                messages.success(request, 'Пользователь заблокирован')
            
            elif action == 'mark_processed':
                complaint.status = 'resolved'
                complaint.moderator = request.user
                complaint.save()
                messages.success(request, 'Жалоба обработана')
            
            return redirect('admin-complaints')
        
        except Complaints.DoesNotExist:
            messages.error(request, 'Жалоба не найдена')
    
    context = {
        'complaints': complaints,
        'current_status': status_filter,
    }
    
    return render(request, 'admin/admin_complaints.html', context)


@admin_required
def admin_logs(request):
    logs = AdminLogs.objects.select_related('admin', 'user', 'listing').all()
    
    action_filter = request.GET.get('action')
    admin_filter = request.GET.get('admin')
    
    if action_filter:
        logs = logs.filter(action_type=action_filter)
    
    if admin_filter:
        logs = logs.filter(admin_id=admin_filter)
    
    logs = logs.order_by('-created_at')[:100]
    
    admins = CustomUser.objects.filter(is_admin=True)
    
    context = {
        'logs': logs,
        'admins': admins,
    }
    
    return render(request, 'admin/admin_logs.html', context)


@admin_required
def admin_cities(request):
    cities = Cities.objects.all().annotate(
        listings_count=Count('listings')
    ).order_by('name')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add':
            name = request.POST.get('name')
            region = request.POST.get('region')
            is_popular = request.POST.get('is_popular') == 'on'
            
            Cities.objects.create(
                name=name,
                region=region,
                is_popular=is_popular
            )
            messages.success(request, f'Город {name} добавлен')
        
        elif action == 'toggle_popular':
            city_id = request.POST.get('city_id')
            city = Cities.objects.get(id=city_id)
            city.is_popular = not city.is_popular
            city.save()
            messages.success(request, f'Статус города {city.name} изменен')
        
        elif action == 'delete':
            city_id = request.POST.get('city_id')
            city = Cities.objects.get(id=city_id)
            if city.listings_count == 0:
                city.delete()
                messages.success(request, f'Город {city.name} удален')
            else:
                messages.error(request, 'Нельзя удалить город с объявлениями')
        
        return redirect('admin-cities')
    
    context = {
        'cities': cities,
    }
    
    return render(request, 'admin/admin_cities.html', context)
