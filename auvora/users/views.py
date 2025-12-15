from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout, get_user_model
from .models import CustomUser, Profiles
from main.models import Cities
from main.models import Listings
from .forms import RegisterForm, LoginPasswordForm, LoginMailForm, CodeVerificationForm
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.crypto import get_random_string
from django.template.loader import render_to_string
from django.conf import settings
from django.http import HttpResponseNotFound, JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.text import slugify
import random, json


def send_code(email):
    code = str(random.randint(100000, 999999))

    try:
        html_message = render_to_string('users/verification_code.html', {
            'code': code
        })

        send_mail(
            subject='Код подтверждения',
            message=f'Ваш код: { code }',
            html_message=html_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        return code
    
    except:
        return False


def logout_view(request):
    logout(request)
    messages.success(request, 'Вы вышли из аккаунта')
    return(redirect('auth'))

@csrf_exempt
@require_http_methods(["POST"])
def city_search(request):
    data = json.loads(request.body)
    query = data.get('query', '').strip()
    if len(query) < 2:
        return JsonResponse({'results': []})
    cities = Cities.objects.filter(name__istartswith=query).values_list('name', flat=True)[:10]
    return JsonResponse({'results': list(cities)})


def auth(request):
    if request.user.is_authenticated:
        return redirect('profile', id=request.user.id)
    
    reset_token = request.GET.get('reset_token')
    show_reset_form = False
    reset_user_email = ''

    if reset_token and not request.user.is_authenticated:
        session_token = request.session.get('reset_token')
        user_id = request.session.get('reset_user_id')
        expires_str = request.session.get('reset_expires')

        if (session_token == reset_token and 
            expires_str and 
            timezone.now() < timezone.datetime.fromisoformat(expires_str)):
            try:
                user = CustomUser.objects.get(id=user_id)
                show_reset_form = True
                reset_user_email = user.email
            except CustomUser.DoesNotExist:
                messages.error(request, 'Ссылка недействительна')
        else:
            messages.error(request, 'Ссылка истекла или уже использована')

    context = {
        'register_form': RegisterForm(),
        'password_form': LoginPasswordForm(),
        'mail_form': LoginMailForm(),
        'code_form': CodeVerificationForm(),
        'show_code': False,
        'email': '',
        'show_reset_form': show_reset_form,
        'reset_user_email': reset_user_email,
    }

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'register':
            form = RegisterForm(request.POST)
            if form.is_valid():
                code = send_code(form.cleaned_data['email'])
                if code:
                    request.session['temp_reg_data'] = form.cleaned_data
                    request.session['verification_code'] = code
                    request.session['code_created_at'] = timezone.now().isoformat()
                    request.session['pending_action'] = 'register'
                    context.update({'show_code': True, 'email': form.cleaned_data['email']})
                else:
                    messages.error(request, 'Не удалось отправить код')
            else:
                context['register_form'] = form

        elif action == 'login_password':
            form = LoginPasswordForm(request.POST)
            if form.is_valid():
                user = authenticate(request, email=form.cleaned_data['email'], password=form.cleaned_data['password'])
                print(f"USER: {form.cleaned_data['email']} {form.cleaned_data['password']} {user}")
                if user:
                    login(request, user)
                    return redirect('profile', id=user.id)
                else:
                    messages.error(request, 'Неверный email или пароль')
            context['password_form'] = form

        elif action == 'login_email_request':
            form = LoginMailForm(request.POST)
            if form.is_valid() and CustomUser.objects.filter(email=form.cleaned_data['email']).exists():
                code = send_code(form.cleaned_data['email'])
                if code:
                    request.session['temp_email'] = form.cleaned_data['email']
                    request.session['verification_code'] = code
                    request.session['code_created_at'] = timezone.now().isoformat()
                    request.session['pending_action'] = 'login-mail'
                    context.update({'show_code': True, 'email': form.cleaned_data['email']})
                else:
                    messages.error(request, 'Ошибка отправки кода')
            else:
                messages.error(request, 'Пользователь не найден')
            context['mail_form'] = form

        elif action == 'verify_code':
            form = CodeVerificationForm(request.POST)
            saved_code = request.session.get('verification_code')
            created_at = request.session.get('code_created_at')
            pending = request.session.get('pending_action')

            if not saved_code or not created_at:
                messages.error(request, 'Сессия истекла')
                return redirect('auth')

            if (timezone.now() - timezone.datetime.fromisoformat(created_at)).seconds > 300:
                messages.error(request, 'Код истёк')
                for key in ['verification_code', 'code_created_at', 'pending_action', 'temp_reg_data', 'temp_email']:
                    request.session.pop(key, None)
                return redirect('auth')

            if form.is_valid() and form.cleaned_data['code_input'] == saved_code:
                email_for_auth = None
                if pending == 'register':
                    data = request.session['temp_reg_data']
                    try:
                        city = Cities.objects.get(name=data['city'])
                    except Cities.DoesNotExist:
                        messages.error(request, 'Город не найден')
                        return redirect('auth')
                    
                    user = CustomUser.objects.create_user(
                        email=data['email'],
                        password=data['password']
                    )
                    
                    username_slug = f"id{user.id}"
                    random_avatar = None
                    
                    profile = Profiles.objects.create(
                        user=user,
                        name=data['first_name'],
                        city=city,
                        username_slug=username_slug,
                        avatar=random_avatar
                    )
                    
                    email_for_auth = data['email']
                    messages.success(request, 'Регистрация успешна! Добро пожаловать!')

                elif pending == 'login-mail':
                    email_for_auth = request.session['temp_email']
                    messages.success(request, 'Вход выполнен!')

                user = authenticate(
                    request,
                    email=email_for_auth,
                    verification_code=saved_code
                )
                if user:
                    login(request, user)
                else:
                    messages.error(request, 'Ошибка аутентификации')
                    return redirect('auth')
                
                for key in ['temp_reg_data', 'temp_email', 'verification_code', 'code_created_at', 'pending_action']:
                    request.session.pop(key, None)
                return redirect('profile', id=user.id)
            else:
                messages.error(request, 'Неверный код')
                context.update({'show_code': True, 'email': request.session.get('temp_email') or request.session.get('temp_reg_data', {}).get('email', '')})
                context['code_form'] = form
        
        elif action == 'request_reset':
            email = request.POST.get('email')
            try:
                user = CustomUser.objects.get(email=email)
                token = get_random_string(32)
                expires = timezone.now() + timezone.timedelta(minutes=15)

                request.session['reset_token'] = token
                request.session['reset_user_id'] = user.id
                request.session['reset_expires'] = expires.isoformat()

                reset_url = request.build_absolute_uri(f"/auth/?reset_token={token}")

                user_name = "пользователь"
                try:
                    if hasattr(user, 'profile') and user.profile.name:
                        user_name = user.profile.name
                except Profiles.DoesNotExist:
                    pass
                
                html_message = render_to_string('users/mail_reset_password_link.html', {
                    'name': user_name,
                    'reset_url': reset_url,
                    'expires': '15 минут'
                })

                send_mail(
                    subject='Сброс пароля на Doska',
                    message='',
                    html_message=html_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    fail_silently=False,
                )

                messages.success(request, 'Ссылка для сброса пароля отправлена на почту!')
            except CustomUser.DoesNotExist:
                messages.error(request, 'Пользователь с таким email не найден')
            return redirect('auth')
        
        elif action == 'confirm_reset':
            new_password = request.POST.get('new_password')
            if not new_password or len(new_password) < 6:
                messages.error(request, 'Пароль слишком короткий')
                return redirect('auth')

            user_id = request.session.get('reset_user_id')
            expires_str = request.session.get('reset_expires')
            if not user_id or not expires_str or timezone.now() >= timezone.datetime.fromisoformat(expires_str):
                messages.error(request, 'Ссылка истекла')
                return redirect('auth')

            try:
                user = CustomUser.objects.get(id=user_id)
                user.set_password(new_password)
                user.save()

                user = authenticate(request, email=user.email, password=new_password)
                if user:
                    login(request, user)

                for key in ['reset_token', 'reset_user_id', 'reset_expires']:
                    request.session.pop(key, None)

                messages.success(request, 'Пароль успешно изменён! Вы вошли в аккаунт.')
                return redirect('profile', id=user.id)
            except:
                messages.error(request, 'Ошибка при смене пароля')
                return redirect('auth')

    return render(request, 'users/auth.html', context)




@login_required(login_url=reverse_lazy('auth'))
def profile_listings(request):
    user = request.user
    listings = Listings.objects.filter(user=user)
    return render(request, 'users/listings.html', {'user': user, 'listings': listings})


@login_required(login_url=reverse_lazy('auth'))
def profile_settings(request):
    user = request.user
    
    try:
        profile = user.profile
    except Profiles.DoesNotExist:
        username_slug = f"id{user.id}"
        
        profile = Profiles.objects.create(
            user=user,
            name=user.email.split('@')[0],
            username_slug=username_slug
        )

    if request.method == 'POST':
        if 'change name' in request.POST:
            name = request.POST.get('name', '').strip()
            if len(name) <= 150 and len(name) > 0:
                profile.name = name
                profile.save()
                messages.success(request, 'Имя успешно изменено')
            else:
                messages.error(request, 'Имя должно быть от 1 до 150 символов')
            return redirect('profile-settings')
        
        elif 'change_avatar' in request.POST:
            if 'avatar' in request.FILES:
                profile.avatar = request.FILES['avatar']
                profile.save()
                messages.success(request, 'Аватар успешно изменен')
            else:
                messages.error(request, 'Файл не выбран')
            return redirect('profile-settings')
        
        elif 'change_city' in request.POST:
            city_name = request.POST.get('city', '').strip()
            try:
                city = Cities.objects.get(name=city_name)
                profile.city = city
                profile.save()
                messages.success(request, 'Город успешно изменен')
            except Cities.DoesNotExist:
                messages.error(request, 'Город не найден')
            return redirect('profile-settings')

    return render(request, 'users/settings.html', {'user': user, 'profile': profile})


@login_required(login_url=reverse_lazy('auth'))
def profile(request):
    try:
        user_profile = request.user.profile
        return redirect('profile-slug', slug=user_profile.username_slug)
    except Profiles.DoesNotExist:
        username_slug = f"id{request.user.id}"
        Profiles.objects.create(
            user=request.user,
            name=request.user.email.split('@')[0],
            username_slug=username_slug
        )
        return redirect('profile-slug', slug=username_slug)


@login_required(login_url=reverse_lazy('auth'))
def profile_by_id(request, id):
    try:
        profile_user = CustomUser.objects.get(id=id)
        try:
            user_profile = profile_user.profile
        except Profiles.DoesNotExist:
            username_slug = f"id{profile_user.id}"
            user_profile = Profiles.objects.create(
                user=profile_user,
                name=profile_user.email.split('@')[0],
                username_slug=username_slug
            )
        return redirect('profile-slug', slug=user_profile.username_slug)
    except CustomUser.DoesNotExist:
        return HttpResponseNotFound()


@login_required(login_url=reverse_lazy('auth'))
def profile_by_slug(request, slug):
    from main.models import Listings, Favorites
    
    try:
        user_profile = Profiles.objects.select_related('user', 'city').get(username_slug=slug)
        profile_user = user_profile.user
        is_own_profile = (profile_user.id == request.user.id)
    except Profiles.DoesNotExist:
        return HttpResponseNotFound()
    
    active_listings = Listings.objects.filter(user=profile_user, status='active')
    pending_listings = Listings.objects.filter(user=profile_user, status__in=['moderation', 'draft', 'rejected'])
    completed_listings = Listings.objects.filter(user=profile_user, status__in=['sold', 'archived'])
    
    if is_own_profile:
        favorite_listings = [fav.listing for fav in Favorites.objects.filter(user=request.user).select_related('listing')]
    else:
        favorite_listings = []
    
    from main.models import Reviews
    from django.db.models import Avg, Count
    reviews = Reviews.objects.filter(seller=profile_user).select_related('buyer__profile', 'listing').order_by('-created_at')
    
    reviews_stats = reviews.aggregate(avg_rating=Avg('rating'), reviews_count=Count('id'))
    avg_rating = reviews_stats['avg_rating'] or 0
    reviews_count = reviews_stats['reviews_count'] or 0
    
    sales_count = Listings.objects.filter(user=profile_user, status='sold').count()
    
    context = {
        'profile_user': profile_user,
        'user_profile': user_profile,
        'is_own_profile': is_own_profile,
        'active_listings': active_listings,
        'pending_listings': pending_listings,
        'completed_listings': completed_listings,
        'reviews': reviews,
        'favorite_listings': favorite_listings,
        'avg_rating': avg_rating,
        'sales_count': sales_count,
        'reviews_count': reviews_count,
    }
    return render(request, 'users/profile.html', context)