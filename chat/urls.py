from django.urls import path
from . import views

urlpatterns = [
    path("", views.chat_index, name="chat"),
    path("create/", views.create_room, name="create_room"),
    path("<slug:room_name>/", views.chat_room, name="chat_room"),
    path("<slug:room_name>/messages/", views.room_messages_api, name="room_messages_api"),
]
