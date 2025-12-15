from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, OuterRef, Subquery, Count
from django.contrib.auth import get_user_model
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Chats, Messages
from main.models import Listings


@login_required(login_url=reverse_lazy('auth'))
def mychats(request):
    chats = Chats.objects.filter(
        Q(buyer=request.user) | Q(seller=request.user)
    ).select_related('listing', 'buyer', 'seller', 'buyer__profile', 'seller__profile').order_by('-last_message').annotate(
        last_message_content=Subquery(
            Messages.objects.filter(chat=OuterRef('id')).order_by('-send_at').values('content')[:1]
        ),
        unread_count=Count(
            'messages',
            filter=Q(messages__is_read=False) & ~Q(messages__sender=request.user)
        )
    )
    
    active_chat = None
    active_messages = []
    chat_id = request.GET.get('chat')
    
    if chat_id:
        try:
            active_chat = chats.get(id=chat_id)
            active_messages = Messages.objects.filter(chat=active_chat).order_by('send_at')[:100]
            Messages.objects.filter(chat=active_chat, is_read=False).exclude(sender=request.user).update(is_read=True)
        except Chats.DoesNotExist:
            pass
    
    return render(request, 'chat/mychats.html', {
        'chats': chats,
        'active_chat': active_chat,
        'active_messages': active_messages,
    })


@login_required(login_url=reverse_lazy('auth'))
def chat(request, listing_id):
    listing = get_object_or_404(Listings, id=listing_id)
    seller = listing.user
    buyer = request.user

    if listing.user == request.user:
        buyer_id = request.GET.get('buyer')
        if buyer_id:
            buyer = get_user_model().objects.get(id=buyer_id)
            seller = request.user
        else:
            return redirect('home')
    
    chat, created = Chats.objects.get_or_create(listing=listing, buyer=buyer, seller=seller)
    chat_messages = Messages.objects.filter(chat=chat).order_by('send_at')[:100]
    
    Messages.objects.filter(chat=chat, is_read=False).exclude(sender=request.user).update(is_read=True)
    
    return render(request, 'chat/chat.html', {'chat': chat, 'chat_messages': chat_messages})


@login_required(login_url=reverse_lazy('auth'))
def get_messages(request, chat_id):
    chat = get_object_or_404(Chats, id=chat_id)
    
    if request.user != chat.buyer and request.user != chat.seller:
        return JsonResponse({'error': 'Access denied'}, status=403)
    
    messages = Messages.objects.filter(chat=chat).order_by('send_at')[:100]
    
    Messages.objects.filter(chat=chat, is_read=False).exclude(sender=request.user).update(is_read=True)
    
    messages_data = [{
        'id': m.id,
        'content': m.content,
        'sender_id': m.sender_id,
        'is_mine': m.sender_id == request.user.id,
        'time': m.send_at.strftime('%H:%M'),
        'date': m.send_at.strftime('%d.%m.%Y'),
    } for m in messages]
    
    return JsonResponse({'messages': messages_data})
