from django.shortcuts import render, get_object_or_404, redirect
from .models import Profile, Character, Post, Like, Comment, Message
from .forms import ProfileForm, CharacterForm, PostForm, LikeForm, CommentForm, MessageForm
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import permission_required

def vista_inicio(request):
    return render(request, "inicio.html")


