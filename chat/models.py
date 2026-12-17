# chat/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Room(models.Model):
    name = models.SlugField(max_length=50, unique=True)
    participants = models.ManyToManyField(User, related_name="rooms", blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Message(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["timestamp"]

# Auto-add every newly registered user to #general
@receiver(post_save, sender=User)
def add_user_to_general(sender, instance, created, **kwargs):
    if created:
        general, _ = Room.objects.get_or_create(name="general")
        general.participants.add(instance)
