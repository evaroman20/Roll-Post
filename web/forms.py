from django import forms
from .models import Profile, Character, Post, Like, Comment, Message
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["id", "bio", "photo", "id_user"]

class CharacterForm(forms.ModelForm):
    class Meta:
        model = Character
        fields = ["id", "user", "name", "race", "character_class", "level", "backstory", "avatar", "strength", "dexterity", "constitution", "wisdom", "charisma", "intelligence", "is_public", "created_at"]

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["id", "content", "image", "created_at", "user", "character"]

class LikeForm(forms.ModelForm):
    class Meta:
        model = Like
        fields = ["id", "post", "user"]

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["id", "content", "created_at", "post", "user"]

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["id", "content", "created_at", "sender", "receiver"]

class CustomLoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Las credenciales no coinciden con ninguna cuenta",
        "inactive": "Esta cuenta está desactivada.",
    }

class CustomRegistroForm(UserCreationForm):
    error_messages = {
        "password_mismatch": "Las contraseñas que escribiste no son iguales",
    }

def __init__(self, *args, **kwargs):
    super().__init__(*args, *kwargs)
    self.fields["username"].error_messages = {
        "unique": "Ese nombre de usuario ya está ocupado",
        "required": "Debes elegir un nombre de usuario",
    }