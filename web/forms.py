from django import forms
from .models import Profile, Character, Post, Like, Comment, Message
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["bio", "photo"]

class CharacterForm(forms.ModelForm):
    class Meta:
        model = Character
        fields = ["name", "race", "character_class", "level", "backstory", "avatar", "strength", "dexterity", "constitution", "wisdom", "charisma", "intelligence", "is_public"]

class PostForm(forms.ModelForm):
    image = forms.ImageField(required = False, label = "Imagen (opcional)")
    class Meta:
        model = Post
        fields = ["content", "character"]
        labels = {
            "content": "Tu mensaje para el tablón",
            "character": "Personaje del gremio relacionado (opcional)",
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields["character"].queryset = Character.objects.filter(user = user)
            self.fields["character"].required = False

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["content", "receiver"]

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