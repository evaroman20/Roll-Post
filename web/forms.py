"""Formularios para la aplicación web."""
from django import forms
from django.contrib.auth.models import User
from .models import Profile, Character, Post, Comment, Message
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

# PROFILE

class ProfileForm(forms.ModelForm):
    """Formulario para editar el perfil de usuario."""
    photo = forms.FileField(required=False, label="Foto de perfil")

    class Meta:
        """Especifica el modelo y los campos del formulario."""
        model = Profile
        fields = ["bio"]
        labels = {"bio": "Biografía"}
        widgets = {"bio": forms.Textarea(
            attrs={"rows": 4, "placeholder": "Cuéntale a la taberna quién eres y a qué juegas."})}

# CHARACTER

class CharacterForm(forms.ModelForm):
    """Formulario para crear o editar un personaje de rol."""
    avatar = forms.FileField(required=True, label="Avatar")

    class Meta:
        """Especifica el modelo y los campos del formulario."""
        model = Character
        fields = ["name", "race", "character_class", "level", "backstory", "strength",
        "dexterity", "constitution", "wisdom", "charisma", "intelligence", "is_public"]
        labels = {
            "name": "Nombre del personaje",
            "race": "Raza",
            "character_class": "Clase",
            "level": "Nivel",
            "backstory": "Trasfondo",
            "strength": "Fuerza (STR)",
            "dexterity": "Destreza (DEX)",
            "constitution": "Constitución (CON)",
            "wisdom": "Sabiduría (WIS)",
            "charisma": "Carisma (CHA)",
            "intelligence": "Inteligencia (INT)",
            "is_public": "Visible para la comunidad",
        }
        widgets = {
            "level": forms.NumberInput(attrs={"min": 1, "max": 20}),
            "backstory": forms.Textarea(attrs={
                "rows": 5, "placeholder":
                "¿De dónde viene? ¿Qué busca? ¿Objetivo? Cuenta tu historia aquí."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance._state.adding:
            self.fields["avatar"].required = False

# POST

class PostForm(forms.ModelForm):
    """Formulario para crear un nuevo post en el tablón."""
    image = forms.FileField(required=False, label="Imagen")

    class Meta:
        """Especifica el modelo y los campos del formulario."""
        model = Post
        fields = ["content", "character"]
        labels = {
            "content": "Tu mensaje para el tablón",
            "character": "Añadir personaje (Opcional)",
        }
        widgets = {"content": forms.Textarea(
            attrs={"rows": 3, "placeholder": "¿Qué pasó anoche?"})}

    def __init__(self, *args, **kwargs):
        """Inicializa el formulario y filtra los personajes del usuario."""
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["character"].queryset = Character.objects.filter(
                user=user)

# COMMENT

class CommentForm(forms.ModelForm):
    """Formulario para añadir un comentario a un post."""
    class Meta:
        """Especifica el modelo y los campos del formulario."""
        model = Comment
        fields = ["content"]
        labels = {"content": "Comentario"}
        widgets = {"content": forms.TextInput(
            attrs={"placeholder": "Escribe un comentario..."})}

# MENSAJES

class MessageForm(forms.ModelForm):
    """Formulario para enviar un mensaje privado a otro usuario."""
    class Meta:
        """Especifica el modelo y los campos del formulario."""
        model = Message
        fields = ["content"]
        widgets = {"content": forms.Textarea(
            attrs={"rows": 4, "placeholder": "Escribe en voz baja…"})}

# CUSTOM LOGIN FORM

class CustomLoginForm(AuthenticationForm):
    """Formulario de inicio de sesión personalizado."""
    error_messages = {
        "invalid_login": "Las credenciales no coinciden con ninguna cuenta",
        "inactive": "Esta cuenta está desactivada.",
    }

# CUSTOM REGISTRO FORM

class CustomRegistroForm(UserCreationForm):
    """Formulario de registro personalizado."""
    error_messages = {
        "password_mismatch": "Las contraseñas que escribiste no son iguales",
    }

    class Meta:
        """Especifica el modelo y los campos del formulario."""
        model = User
        fields = ["username"]
        labels = {"username": "Nombre de usuario"}

    def __init__(self, *args, **kwargs):
        """Inicializa el formulario y personaliza los mensajes de error."""
        super().__init__(*args, **kwargs)
        self.fields["username"].error_messages = {
            "unique": "Ese nombre de usuario ya está ocupado",
            "required": "Debes elegir un nombre de usuario",
        }

    def save(self, commit=True):
        """Guarda el usuario y crea un perfil asociado."""
        user = super().save(commit=commit)
        if commit:
            Profile.objects.get_or_create(user=user)
        return user
