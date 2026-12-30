"""Modelos de datos de la red social Roll & Post."""
from django.db import models
from django.contrib.auth.models import User
import uuid
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator


class Profile(models.Model):
    """Perfil de usuario con biografía y foto en Base64"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bio = models.TextField(blank=True, default="")
    photo = models.TextField(blank=True, default="")
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        """Devuelve una representación legible del perfil."""
        return f"Hoja de {self.user.username}."


validador_nombre = RegexValidator(
    regex=r"^[a-zA-ZÀ-ÿ0-9 '-]+$",
    message="El nombre solo puede contener letras, números, espacios, guiones o apóstrofes.",
)

validadores_rango = [MinValueValidator(1), MaxValueValidator(20)]


class Character(models.Model):
    """Personaje de D&D asociado a un usuario, con atributos y rango."""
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
        stats = {
            "strength": self.strength,
            "dexterity": self.dexterity,
            "constitution": self.constitution,
            "intelligence": self.intelligence,
            "wisdom": self.wisdom,
            "charisma": self.charisma,
        }

        if len(set(stats.values())) == 10:
            return "Aventurero Equilibrado", "equilibrado"

        stat_mayor = max(stats, key=stats.get)
        return self._TITULOS_STATS[stat_mayor]

    @property
    def rango_aventurero(self):
        return self._obtener_rango()[0]
        
    @property
    def rango_slug(self):
        return self._obtener_rango()[1]
        

    @staticmethod
    def _calcular_modificador(valor):
        mod = (valor - 10) // 2
        return f"+{mod}" if mod > 0 else str(mod)

    @property
    def atributos(self):
        """Devuelve la lista de características de D&D con su modificador calculado."""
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
        """Devuelve una representación legible del personaje."""
        return f"{self.name}, {self.race} {self.character_class} de Nv.{self.level} ({self.rango_aventurero})."


class Post(models.Model):
    """Publicación del tablón, opcionalmente vinculada a un personaje."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content = models.TextField(blank=True, default="")
    image = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    character = models.ForeignKey(
        Character, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        """Devuelve una representación legible del post."""
        return f"Crónica de {self.user.username} ({self.created_at:%d/%m/%Y})."

    @property
    def total_likes(self):
        """Devuelve la cuenta de likes."""
        return self.like_set.count()


class Like(models.Model):
    """Like único de un usuario sobre una publicación."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        unique_together = [["user", "post"]]

    def __str__(self):
        """Devuelve una representación legible del like."""
        return f"Inspiración de {self.user.username} en {self.post.id}."


class Comment(models.Model):
    """Comentario realizado por un usuario en una publicación del tablón."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        """Devuelve una representación legible del comentario."""
        return f"Comentario de {self.user.username} en {self.post.id}."


class Message(models.Model):
    """Mensaje privado enviado entre dos usuarios."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content = models.TextField(default="")
    created_at = models.DateTimeField(auto_now_add=True)
    sender = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="mensajes_enviados")
    receiver = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="mensajes_recibidos")

    def __str__(self):
        """Devuelve una representación legible del susurro."""
        return f"Susurro de {self.sender.username} a {self.receiver.username}."


class Follow(models.Model):
    """Relación de seguimiento entre un seguidor y un usuario seguido."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    follower = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="siguiendo")
    followed = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="seguidores")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["follower", "followed"]]

    def __str__(self):
        """Devuelve una representación legible del follow entre usuarios."""
        return f"{self.follower.username} sigue a {self.followed.username}."
