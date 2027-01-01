"""Modelos de datos de la aplicación web."""
from django.db import models
from django.contrib.auth.models import User
import uuid
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator

class Profile(models.Model):
    """Perfil de usuario, con biografía y foto de perfil."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bio = models.TextField(blank=True, default="")
    photo = models.TextField(blank=True, default="")
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        """Devuelve el nombre descriptivo del perfil."""
        return f"Hoja de {self.user.username}."

validador_nombre = RegexValidator(
    regex=r"^[a-zA-ZÀ-ÿ0-9 '-]+$",
    message="El nombre solo puede contener letras, números, espacios, guiones o apóstrofes.",
)

validadores_rango = [MinValueValidator(1), MaxValueValidator(20)]

class Character(models.Model):
    """Personaje de rol asociado a un usuario, con atributos y estadísticas."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, validators=[validador_nombre])
    race = models.CharField(max_length=50)
    character_class = models.CharField(max_length=50)
    level = models.IntegerField(default=1, validators=validadores_rango)
    backstory = models.TextField(blank=True, default="")
    avatar = models.TextField(blank=True, default="")
    strength = models.IntegerField(default=10, validators=validadores_rango)
    dexterity = models.IntegerField(default=10, validators=validadores_rango)
    constitution = models.IntegerField(default=10, validators=validadores_rango)
    intelligence = models.IntegerField(default=10, validators=validadores_rango)
    wisdom = models.IntegerField(default=10, validators=validadores_rango)
    charisma = models.IntegerField(default=10, validators=validadores_rango)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    _TITULOS_STATS = {
        "strength": ("Rompepuertas", "fuerza"),
        "dexterity": ("Sombra silenciosa", "destreza"),
        "constitution": ("Muralla viviente", "constitucion"),
        "intelligence": ("Erudito arcano", "inteligencia"),
        "wisdom": ("Oráculo del Grupo", "sabiduria"),
        "charisma": ("Alma de Taberna", "carisma"),
    }

    def _obtener_rango(self):
        """Calcula el rango del personaje basado en sus estadísticas."""
        stats = {
            "strength": self.strength,
            "dexterity": self.dexterity,
            "constitution": self.constitution,
            "intelligence": self.intelligence,
            "wisdom": self.wisdom,
            "charisma": self.charisma,
        }

        if set(stats.values()) == {10}:
            return "Aventurero Equilibrado", "equilibrado"

        stat_mayor = max(stats, key=stats.get)
        return self._TITULOS_STATS[stat_mayor]

    @property
    def rango_stats(self):
        """Devuelve el título del personaje basado en sus estadísticas."""
        return self._obtener_rango()[0]

    @property
    def rango_plantilla(self):
        """Devuelve la plantilla del personaje basada en sus estadísticas."""
        return self._obtener_rango()[1]

    @staticmethod
    def _calcular_modificador(valor):
        """Calcula el modificador de una estadística basada en su valor."""
        mod = (valor - 10) // 2
        return f"+{mod}" if mod > 0 else str(mod)

    @property
    def atributos(self):
        """Lista de atributos del personaje con sus valores y modificadores."""
        datos = [
            ("FUE", self.strength),
            ("DES", self.dexterity),
            ("CON", self.constitution),
            ("INT", self.intelligence),
            ("SAB", self.wisdom),
            ("CAR", self.charisma),
        ]

        resultado = []
        for abreviatura, valor in datos:
            resultado.append({
                "abreviatura": abreviatura,
                "valor": valor,
                "modificador": self._calcular_modificador(valor),
            })
        return resultado

    def __str__(self):
        """Devuelve el nombre, raza, clase y nivel del personaje junto con su rango de estadísticas."""
        return f"{self.name}, {self.race} {self.character_class} de Nv.{
            self.level} ({self.rango_stats})."


class Post(models.Model):
    """Publicación del usuario, que puede contener texto, imágenes y estar asociada a un personaje."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content = models.TextField(blank=True, default="")
    image = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    character = models.ForeignKey(
        Character, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        """Devuelve el autor y la fecha de creación de la publicación."""
        return f"Crónica de {self.user.username} ({self.created_at:%d/%m/%Y})."

    @property
    def total_likes(self):
        """Devuelve el número total de 'me gusta' que ha recibido la publicación."""
        return self.like_set.count()


class Like(models.Model):
    """Modelo que representa un 'me gusta' en una publicación."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        """Impide que un usuario pueda dar 'me gusta' a la misma publicación más de una vez."""
        unique_together = [["user", "post"]]

    def __str__(self):
        """Devuelve el usuario que dio 'me gusta' y la publicación asociada."""
        return f"Inspiración de {self.user.username} en {self.post.id}."


class Comment(models.Model):
    """Modelo que representa un comentario en una publicación."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        """Devuelve el usuario que hizo el comentario y la publicación asociada."""
        return f"Comentario de {self.user.username} en {self.post.id}."

class Message(models.Model):
    """Modelo que representa un mensaje privado entre usuarios."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content = models.TextField(default="")
    created_at = models.DateTimeField(auto_now_add=True)
    sender = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="mensajes_enviados")
    receiver = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="mensajes_recibidos")

    def __str__(self):
        """Devuelve el remitente y el destinatario del mensaje."""
        return f"Susurro de {self.sender.username} a {self.receiver.username}."


class Follow(models.Model):
    """Modelo que representa la relación de seguimiento entre usuarios."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    follower = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="siguiendo")
    followed = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="seguidores")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Impide que un usuario pueda seguir a otro más de una vez."""
        unique_together = [["follower", "followed"]]

    def __str__(self):
        """Devuelve el usuario que sigue y el usuario seguido."""
        return f"{self.follower.username} sigue a {self.followed.username}."
