from django.contrib import admin
from .models import Profile, Character, Post, Like, Comment, Message, Follow
"""Registro de modelos en el panel de administración de Django."""

admin.site.register(Profile)
admin.site.register(Character)
admin.site.register(Post)
admin.site.register(Like)
admin.site.register(Comment)
admin.site.register(Message)
admin.site.register(Follow)

