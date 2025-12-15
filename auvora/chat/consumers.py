import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Chats, Messages
import datetime


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.chat_id = self.scope['url_route']['kwargs']['chat_id']
        self.room_group_name = f'chat_{self.chat_id}'
        
        await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
        )

        await self.accept()
    

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )


    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        chat_id = text_data_json["chat_id"]
        user_id = self.scope["user"].id
        message = text_data_json["message"]
        
        message_data = await self.save_message(
            chat_id=chat_id, user_id=user_id, message=message
        )

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type'  : 'chat_message',
                'message': message_data
            }
        )


    async def chat_message(self, event):
        message = event['message']
        
        await self.send(text_data=json.dumps({
            'message': message
        }))


    @database_sync_to_async
    def save_message(self, chat_id, user_id, message):
        try:
            user = get_user_model().objects.get(id=user_id)
            chat = Chats.objects.get(id=chat_id)
            message_obj = Messages.objects.create(
                chat=chat, sender=user, content=message
            )
            chat.last_message = timezone.now()
            chat.save()

            return {
                'sender_id': user.id,
                'content': message,
            }
        except:
            return None