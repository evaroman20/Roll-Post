"""Formularios de entrada y validación de la aplicación Roll & Post."""
from django import forms
from django.contrib.auth.models import User
from .models import Profile, Character, Post, Comment, Message
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

# PROFILE


class ProfileForm(forms.ModelForm):
    """Formulario para editar la biografía y subir la foto de perfil."""
    photo = forms.FileField(required=False, label="Foto de perfil")

    class Meta:
        model = Profile
        fields = ["bio"]
        labels = {"bio": "Biografía"}
        widgets = {"bio": forms.Textarea(
            attrs={"rows": 4, "placeholder": "Cuéntale a la taberna quién eres y a qué juegas."})}

# CHARACTER


class CharacterForm(forms.ModelForm):
    """Formulario para crear o editar la ficha de un personaje de D&D."""
    avatar = forms.FileField(required=True, label="Avatar")

    class Meta:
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
            "backstory": forms.Textarea(attrs={"rows": 5, "placeholder": "¿De dónde viene? ¿Qué busca? ¿Objetivo? Cuenta tu historia aquí."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and not self.instance._state.adding:
            self.fields["avatar"].required = False

# POST


class PostForm(forms.ModelForm):
    """Formulario para publicar o editar una crónica en el tablón."""
    image = forms.FileField(required=False, label="Imagen")

    class Meta:
        model = Post
        fields = ["content", "character"]
        labels = {
            "content": "Tu mensaje para el tablón",
            "character": "Añadir personaje (Opcional)",
        }
        widgets = {"content": forms.Textarea(
            attrs={"rows": 3, "placeholder": "¿Qué pasó anoche?"})}

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["character"].queryset = Character.objects.filter(
                user=user)

# COMMENT


class CommentForm(forms.ModelForm):
    """Formulario rápido para añadir un comentario a un post."""
    class Meta:
        model = Comment
        fields = ["content"]
        label = {"content": ""}
        widgets = {"content": forms.TextInput(
            attrs={"placeholder": "Escribe un comentario..."})}

# MENSAJES


class MessageForm(forms.ModelForm):
    """Formulario para enviar susurros filtrando destinatarios permitidos."""
    class Meta:
        model = Message
        fields = ["content", "receiver"]
        labels = {
            "content": "Mensaje",
            "receiver": "Destinatario",
        }
        widgets = {"content": forms.Textarea(
            attrs={"rows": 4, "placeholder": "Escribe en voz baja…"})}

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        destinatarios = kwargs.pop("destinatarios", None)
        super().__init__(*args, **kwargs)
        self.fields["receiver"].empty_label = "Elige un aventurero"
        if destinatarios is not None:
            self.fields["receiver"].queryset = destinatarios
        elif user:
            self.fields["receiver"].queryset = User.objects.exclude(id=user.id)


# CUSTOM LOGIN FORM

class CustomLoginForm(AuthenticationForm):
    """Formulario de inicio de sesión personalizado con mensajes de error en español."""
    error_messages = {
        "invalid_login": "Las credenciales no coinciden con ninguna cuenta",
        "inactive": "Esta cuenta está desactivada.",
    }

# CUSTOM REGISTRO FORM


class CustomRegistroForm(UserCreationForm):
    """Formulario de registro personalizado con mensajes de error en español."""
    error_messages = {
        "password_mismatch": "Las contraseñas que escribiste no son iguales",
    }

    class Meta:
        model = User
        fields = ["username"]
        labels = {"username": "Nombre de usuario"}

    def __init__(self, *args, **kwargs):
        """Inicializa el formulario personalizando los mensajes de error del campo username."""
        super().__init__(*args, **kwargs)
        self.fields["username"].error_messages = {
            "unique": "Ese nombre de usuario ya está ocupado",
            "required": "Debes elegir un nombre de usuario",
        }

    def save(self, commit=True):
        """Guarda el nuevo usuario y crea su perfil asociado si commit es True."""
        user = super().save(commit=commit)
        if commit:
            Profile.objects.get_or_create(user=user)
        return user
