from django.db import models
from django.contrib.auth.models import User
import uuid


class Profile(models.Model):
    id = models.UUIDField(primary_key = True, default = uuid.uuid4, editable = False)
    bio = models.TextField(blank = True, default = "")
    photo = models.TextField(blank = True, default = "")
    user = models.OneToOneField(User, on_delete = models.CASCADE)
        
    def __str__(self):
        return f"Hoja de {self.user.username}."

class Character(models.Model):
    id = models.UUIDField(primary_key = True, default = uuid.uuid4, editable = False)
    user = models.ForeignKey(User, on_delete = models.CASCADE)
    name = models.CharField(max_length = 100)
    race = models.CharField(max_length = 50)
    character_class = models.CharField(max_length = 50)
    level = models.IntegerField(default = 1)
    backstory = models.TextField(blank = True, default = "")
    avatar = models.TextField(blank = True, default = "")
    strength = models.IntegerField(default = 10)
    dexterity = models.IntegerField(default = 10)
    constitution = models.IntegerField(default = 10)
    wisdom = models.IntegerField(default = 10)
    charisma = models.IntegerField(default = 10)
    intelligence = models.IntegerField(default = 10)
    is_public = models.BooleanField(default = True)
    created_at = models.DateTimeField(auto_now_add = True)

    @property
    def rango_aventurero(self):
        if self.level < 5:
            return "Carne de Goblin"
        elif self.level < 10:
            return "Cazarratas de Taberna"
        elif self.level < 15:
            return "Terror de Mazmorras"
        return "Leyenda del Crítico"

    @property
    def rango_slug(self):
        if self.level < 5:
            return "goblin"
        elif self.level < 10:
            return "rata"
        elif self.level < 15:
            return "terror"
        return "leyenda"

    @property
    def atributos(self):
        datos = [
            ("FUE", "Fuerza", self.strength)
            ("DES", "Destreza", self.dexterity)
            ("CON", "Constitución", self.constitution)
            ("INT", "Inteligencia", self.intelligence)
            ("SAB", "Sabiduría", self.wisdom)
            ("CAR", "Carisma", self.charisma)
        ]

        resultado = []
        for abreviatura, nombre, valor in datos:
            mod = (valor - 10) // 2
            resultado.append({
                "abreviatura": abreviatura,
                "nombre": nombre,
                "valor": valor
                "modificador": f"+{mod}" if mod >= 0 else str(mod),
            })
        return resultado

    def __str__(self):
        return f"{self.name}, {self.race} {self.character_class} de Nv.{self.level} {(self.rango_aventurero)}."

class Post(models.Model):
    id = models.UUIDField(primary_key = True, default = uuid.uuid4, editable = False)
    content = models.TextField(blank = True, default = "")
    image = models.TextField(blank = True, null = True)
    created_at = models.DateTimeField(auto_now_add = True)
    user = models.ForeignKey(User, on_delete = models.CASCADE)
    character = models.ForeignKey(Character, on_delete = models.SET_NULL, null = True, blank = True)

    def __str__(self):
        return f"Crónica de {self.user.username} ({self.created_at:%d/%m/%Y})."

    @property
    def total_likes(self):
        return self.like_set.count()

class Like(models.Model):
    id = models.UUIDField(primary_key = True, default = uuid.uuid4, editable = False)
    post = models.ForeignKey(Post, on_delete = models.CASCADE)
    user = models.ForeignKey(User, on_delete = models.CASCADE)

    class Meta:
        unique_together = [["user", "post"]]

    def __str__(self):
        return f"Inspiración de {self.user.username} en {self.post.id}."


class Comment(models.Model):
    id = models.UUIDField(primary_key = True, default = uuid.uuid4, editable = False)
    content = models.TextField(blank = True, default = "")
    created_at = models.DateTimeField(auto_now_add = True)
    post = models.ForeignKey(Post, on_delete = models.CASCADE)
    user = models.ForeignKey(User, on_delete = models.CASCADE)

    def __str__(self):
        return f"Comentario de {self.user.username} en {self.post.id}."


class Message(models.Model):
    id = models.UUIDField(primary_key = True, default = uuid.uuid4, editable = False)
    content = models.TextField(blank = True, default = "")
    created_at = models.DateTimeField(auto_now_add = True)
    sender = models.ForeignKey(User, on_delete = models.CASCADE, related_name="mensajes_enviados")
    receiver = models.ForeignKey(User, on_delete = models.CASCADE, related_name="mensajes_recibidos")

    def __str__(self):
        return f"Susurro de {self.sender.username} a {self.receiver.username}."


class Follow(models.Model):
    id = models.UUIDField(primary_key = True, default = uuid.uuid4, editable = False)
    follower = models.ForeignKey(User, on_delete = models.CASCADE, related_name="siguiendo")
    followed =models.ForeignKey(User, on_delete = models.CASCADE, related_name="seguidores")
    created_at = models.DateTimeField(auto_now_add = True)

    class Meta:
        unique_together = [["follower", "followed"]]

    def __init__(self):
        return f"{self.follower.username} sigue a {self.followed.username}."

@receiver(post_save, sender = user)
def crear_perfil(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user = instance)