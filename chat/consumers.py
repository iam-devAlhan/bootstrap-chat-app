# chat/consumers.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Room, Message

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope["url_route"]["kwargs"]["room_name"]
        self.room_group_name = f"chat_{self.room_name}"
        self.user = self.scope["user"]

        # Reject unauthenticated WebSocket connections
        if not self.user.is_authenticated:
            await self.close()
            return

        # Join Redis room group
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        content = data.get("content", "").strip()
        if not content:
            return

        # Save to DB and get serialized payload
        msg_data = await self.save_message(content)

        # Broadcast to everyone in the Redis room group (works across multiple K8s pods)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": msg_data,
            },
        )

    async def chat_message(self, event):
        # Send message down the WebSocket to the browser
        await self.send(text_data=json.dumps(event["message"]))

    @database_sync_to_async
    def save_message(self, content):
        room = Room.objects.get(name=self.room_name)
        msg = Message.objects.create(room=room, sender=self.user, content=content)
        return {
            "id": msg.id,
            "sender": msg.sender.username,
            "content": msg.content,
            "timestamp": msg.timestamp.strftime("%I:%M %p"),
        }
