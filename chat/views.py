import json
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.text import slugify
from .models import Room, Message

@login_required
def chat_index(request):
    first_room = Room.objects.order_by("created_at").first()
    if not first_room:
        # Fallback if you haven't created any room in /admin/ yet
        first_room = Room.objects.create(name="general")
    return redirect("chat_room", room_name=first_room.name)

@login_required
def create_room(request):
    if request.method == "POST":
        slug = slugify(request.POST.get("room_name", "").strip())
        if slug:
            room, _ = Room.objects.get_or_create(
                name=slug,
                defaults={"created_by": request.user},
            )
            room.participants.add(request.user)
            return redirect("chat_room", room_name=room.name)
    return redirect("chat_index")

@login_required
def chat_room(request, room_name):
    current_room = get_object_or_404(Room, name=room_name)
    # Auto-join if the user clicks a channel from "Browse Channels"
    if not current_room.participants.filter(id=request.user.id).exists():
        current_room.participants.add(request.user)

    my_rooms = request.user.rooms.order_by("created_at")
    other_rooms = Room.objects.exclude(participants=request.user).order_by("created_at")
    messages = current_room.messages.select_related("sender").all()[:100]

    return render(request, "chat/chats.html", {
        "my_rooms": my_rooms,
        "other_rooms": other_rooms,
        "current_room": current_room,
        "messages": messages,
    })

@login_required
def room_messages_api(request, room_name):
    room = get_object_or_404(Room, name=room_name)

    if request.method == "POST":
        data = json.loads(request.body)
        content = data.get("content", "").strip()
        if content:
            msg = Message.objects.create(room=room, sender=request.user, content=content)
            return JsonResponse({
                "id": msg.id,
                "sender": msg.sender.username,
                "content": msg.content,
                "timestamp": msg.timestamp.strftime("%I:%M %p"),
            })
        return JsonResponse({"error": "Empty message"}, status=400)

    # GET: fetch messages newer than last_id
    last_id = int(request.GET.get("after", 0))
    new_msgs = room.messages.filter(id__gt=last_id).select_related("sender")
    return JsonResponse({
        "messages": [
            {
                "id": m.id,
                "sender": m.sender.username,
                "content": m.content,
                "timestamp": m.timestamp.strftime("%I:%M %p"),
            }
            for m in new_msgs
        ]
    })
