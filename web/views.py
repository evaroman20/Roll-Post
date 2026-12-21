"""Vistas de la aplicación Roll & Post (tablón, gremio, perfiles y susurros)."""
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Profile, Character, Post, Like, Message, Follow
from .forms import ProfileForm, CharacterForm, PostForm, CommentForm, MessageForm, CustomRegistroForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
import base64
import logging

logging.basicConfig(filename = "rollpost.log", level = logging.INFO, format = "%(asctime)s - %(levelname)s - %(message)s", encoding = "utf-8")

class Formato_Imagen_Malo(Exception):
    pass

FORMATOS_PERMITIDOS = ("image/jpeg", "image/png", "image/webp")

"""Convierte un archivo de imagen subido a una cadena Data URI en Base64."""
def imagen_a_base64(archivo):
    if not archivo:
        return None
    if archivo.content_type not in FORMATOS_PERMITIDOS:
        raise Formato_Imagen_Malo(
            f"Este formato de imagen no está admitido."
        )
    datos = base64.b64encode(archivo.read()).decode("utf-8")
    return f"data:{archivo.content_type};base64,{datos}"

"""Redirige a la vista indicada por defecto (por defecto, el tablón)."""
def volver(por_defecto = "tablon"):
    return redirect (por_defecto)

"""Renderiza la página principal de bienvenida."""
def vista_inicio(request):
    return render(request, "inicio.html")

"""Gestiona el registro de nuevos usuarios y su inicio de sesión automático."""
def registro(request):
    if request.method == "POST":
        form = CustomRegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            logging.info(f"Nuevo usuario registrado: {user.username}")
            return redirect("web")
    else:
        form = CustomRegistroForm()
    return render(request, "registration/registro.html", {"form": form})

# VISTA TABLÓN PRINCIPAL (POSTS, LIKES Y COMMENTS)

"""Muestra el tablón de misiones con filtro 'todos'/'siguiendo' y buscador."""
def vista_tablon(request):
    ver = "siguiendo" if request.GET.get("ver") == "siguiendo" and request.user.is_authenticated else "todos"
    if ver == "siguiendo":
        post = Post.objects.filter(user__seguidores__follower = request.user).order_by("-created_at")
    else:
        post = Post.objects.all().order_by("-created_at")
    query = request.GET.get("q", "").strip()
    usuarios_encontrados = []
    if query: 
        if not request.user.is_authenticated:
            return redirect("login")
        usuarios_encontrados = User.objects.filter(username__icontains = query).exclude(id = request.user.id).select_related("profile")
    post_form = PostForm(user = request.user) if request.user.is_authenticated else None
    comment_form = CommentForm()
    mis_personajes = Character.objects.filter(user = request.user) if request.user.is_authenticated else []
    return render(request, "post/tablon.html", {
        "posts": post,
        "comment_form": comment_form,
        "ver": ver,
    })

"""Busca usuarios por nombre excluyendo al usuario actual y muestra los resultados."""
@login_required
def busqueda(request):
    query = request.GET.get("q", "").strip()
    usuarios_encontrados = []
    if query: 
        usuarios_encontrados = User.objects.filter(username__icontains = query).exclude(id = request.user.id).select_related("profile")
    return render(request, "buscar/buscar.html", {
        "usuarios_encontrados": usuarios_encontrados,
        "query": query,
    })

"""Devuelve el conjunto de IDs de publicaciones a las que el usuario ha dado like."""
def con_like(request):
    if not request.user.is_authenticated:
        return set()
    return set(Like.objects.filter(user = request.user).values_list("post_id", flat = True))

"""Crea una nueva publicación en el tablón, con soporte de imagen en Base64."""
@login_required
def vista_crear_post(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, user = request.user)
        if form.is_valid():
            post = form.save(commit = False)
            post.user = request.user
            archivo_subido = request.FILES.get("image")
            if archivo_subido:
                try:
                    post.image = imagen_a_base64(archivo_subido)
                except Formato_Imagen_Malo as e:
                    logging.warning(f"Formato inválido al crear post.")
                    messages.error(request, str(e))
                    return redirect("tablon")
            post.save()
            logging.info(f"Post {post.id} creado por {request.user.username}")
            return redirect("tablon")
    else:
        form = PostForm(user = request.user)
    return render (request, "post/formulario.html", {"form": form})

"""Permite al autor editar el contenido o la imagen de una publicación existente."""
@login_required
def vista_editar_post(request, id_post):
    post_viejo = get_object_or_404(Post, id = id_post, user = request.user)
    if request.method == "POST":
        form = PostForm(request.POST, instance = post_viejo, user = request.user)
        if form.is_valid():
            post = form.save(commit = False)
            archivo_subido = request.FILES.get("image")
            if archivo_subido:
                try:
                    post.image = imagen_a_base64(archivo_subido)
                except Formato_Imagen_Malo as e:
                    logging.warning(f"Formato inválido al editar post.")
                    messages.error(request, str(e))
                    return redirect("tablon")
            post.save()
            logging.info(f"Post {post.id} editado por {request.user.username}")
            return redirect("tablon")
    else:
        form = PostForm(instance = post_viejo, user = request.user)
    return render(request, "post/formulario.html", {"form": form})

"""Elimina una publicación perteneciente al usuario actual tras confirmación."""
@login_required
def borrar_post(request, id_post):
    post = get_object_or_404(Post, id = id_post, user = request.user)
    if request.method == "POST":
        post.delete()
        logging.info(f"Post {post.id} borrado por {request.user.username}")
        return redirect("tablon")
    return render(request, "post/confirmar_borrado.html", {"post": post})

"""Añade o quita una inspiración (like) en la publicación indicada."""
@login_required
def toggle_like(request, id_post):
    post = get_object_or_404(Post, id = id_post)
    like, creado = Like.objects.get_or_create(user = request.user, post = post)
    if not creado:
        like.delete()
    return redirect("tablon")

"""Añade un comentario nuevo a una publicación del tablón."""
@login_required
def crear_comentario(request, id_post):
    post = get_object_or_404(Post, id = id_post)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit = False)
            comment.user = request.user
            comment.post = post
            comment.save()
            logging.info(f"Comentario en post {post.id} creado por {request.user.username}")
    return redirect("tablon")

# VISTAS DE PROFILES

"""Redirige al perfil del usuario autenticado (lo crea si no existe)."""
@login_required
def mi_perfil(request):
    profile, _ = Profile.objects.get_or_create(user = request.user)
    return redirect("detalle_profile", id_profile = profile.id)

"""Activa o desactiva el seguimiento hacia el usuario dueño del perfil."""
@login_required
def toggle_follow(request, id_profile):
    profile = get_object_or_404(Profile, id = id_profile)
    if request.method == "POST" and profile.user != request.user:
        follow, creado = Follow.objects.get_or_create(follower = request.user, followed = profile.user)
        if not creado:
            follow.delete()
    return redirect("detalle_profile", id_profile = profile.id)

"""Muestra el perfil de un usuario, sus personajes, sus posts y contadores de follow."""
def vista_detalle_profile(request, id_profile):
    profile_seleccionado = get_object_or_404(Profile, id = id_profile)
    es_mio = request.user == profile_seleccionado.user
    lo_sigo = (request.user.is_authenticated and not es_mio and Follow.objects.filter(follower = request.user, followed = profile_seleccionado.user).exists())
    character_user = Character.objects.filter(user = profile_seleccionado.user)
    if not es_mio:
        character_user = character_user.filter(is_public = True)
    post_user = Post.objects.filter(user = profile_seleccionado.user).order_by("-created_at")
    return render(request, "profile/detalle.html", {
        "profile": profile_seleccionado,
        "characters": character_user,
        "posts": post_user,
        "es_mio": es_mio,
        "lo_sigo": lo_sigo,
        "comment_form": CommentForm(),
        "con_like": con_like,
        "num_seguidores": profile_seleccionado.user.seguidores.count(),
        "num_siguiendo": profile_seleccionado.user.siguiendo.count(),
    })

"""Permite al usuario editar su biografía y su foto de perfil."""
@login_required
def vista_editar_profile(request):
    profile_viejo = get_object_or_404(Profile, user = request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance = profile_viejo)
        if form.is_valid():
            profile = form.save(commit = False)
            archivo_subido = request.FILES.get("photo")
            if archivo_subido:
                try:
                    profile.photo = imagen_a_base64(archivo_subido)
                except Formato_Imagen_Malo as e:
                    logging.warning(f"Formato inválido al editar perfil ({request.user.username}")
                    messages.error(request, str(e))
                    return redirect("tablon")
            profile.save()
            logging.info(f"Perfil de {request.user.username} actualizado")
            return redirect("detalle_profile", id_profile = profile_viejo.id)
    else:
        form = ProfileForm(instance = profile_viejo)
    return render(request, "profile/formulario.html", {"form": form})

# VISTAS DE GREMIO/CHARACTERS

"""Lista todos los personajes públicos ordenados de mayor a menor nivel."""
def vista_gremio(request):
    characters = Character.objects.filter(is_public = True).order_by("-level")
    return render(request, "character/gremio.html", {"characters": characters})

"""Muestra la ficha detallada de un personaje si es público o del usuario actual."""
def vista_characters(request, id_character):
    character_seleccionado = get_object_or_404(Character, id = id_character)
    if not character_seleccionado.is_public and character_seleccionado.user != request.user:
        return redirect("gremio")
    return render(request, "character/detalle.html", {"character": character_seleccionado})

"""Crea un nuevo personaje de D&D asignado al usuario autenticado."""
@login_required
def vista_crear_characters(request):
    if request.method == "POST":
        form = CharacterForm(request.POST, request.FILES)
        if form.is_valid():
            character = form.save(commit = False)
            character.user = request.user
            character_subido = request.FILES.get("avatar")
            if character_subido:
                try:
                    character.avatar = imagen_a_base64(character_subido)
                except Formato_Imagen_Malo as e:
                    logging.warning(f"Formato inválido al crear personaje ({request.user.username}")
                    messages.error(request, str(e))
                    return redirect("tablon")
            character.save()
            logging.info(f"Personaje '{character.name}' creado por {request.user.username}")
            return redirect("gremio")
    else:
        form = CharacterForm()
    return render(request, "character/formulario.html", {"form": form})

"""Permite al propietario modificar la ficha y el retrato de su personaje."""
@login_required
def vista_editar_characters(request, id_character):
    character_viejo = get_object_or_404(Character, id = id_character, user = request.user)
    if request.method == "POST":
        form = CharacterForm(request.POST, request.FILES, instance = character_viejo)
        if form.is_valid():
            character = form.save(commit = False)
            character_subido = request.FILES.get("avatar")
            if character_subido:
                try:
                    character.avatar = imagen_a_base64(character_subido)
                except Formato_Imagen_Malo as e:
                    logging.warning(f"Formato inválido al editar personaje ({request.user.username}")
                    messages.error(request, str(e))
                    return redirect("tablon")
            character.save()
            logging.info(f"Personaje '{character.name}' editado por {request.user.username}")
            return redirect("detalle_character", id_character = character_viejo.id)
    else:
        form = CharacterForm(instance = character_viejo)
    return render(request, "character/formulario.html", {"form": form, "character": character_viejo})

"""Elimina un personaje perteneciente al usuario tras confirmación."""
@login_required
def borrar_characters(request, id_character):
    character = get_object_or_404(Character, id = id_character, user = request.user)
    if request.method == "POST":
            character.delete()
            logging.info(f"Personaje ({id_character}) borrado por {request.user.username}")
            return redirect("gremio")
    return render(request, "character/confirmar_borrado.html", {"character": character})

# VISTAS DE MENSAJES

"""Muestra el historial de mensajes privados y el formulario para enviar susurros."""
@login_required
def vista_susurros(request):
    contactos = User.objects.filter(Q(seguidores__follower = request.user) | Q(mensajes_enviados__receiver = request.user) | Q(mensajes_enviados__sender = request.user)).exclude(id = request.user.id).distinct().order_by("username")
    username_activo = request.GET.get("con") or request.GET.get("stop")
    chat_activo = contactos.filter(username = username_activo).first()

    if not chat_activo and contactos.exists():
        chat_activo = contactos.first()

    if request.method == "POST" and chat_activo:
        contenido = request.POST.get("content", "").strip()
        if contenido:
            Message.objects.create(sender = request.user, receiver = chat_activo, content = contenido)
            logging.info(f"Susurro enviado de {request.user.username} a {chat_activo.username}")
        return redirect(f"{reverse('susurros')}?con={chat_activo.username}")

    mensajes = []
    if chat_activo:
        mensajes = Message.objects.filter(Q(sender = request.user) & Q(receiver = chat_activo) | Q(sender = chat_activo) & Q(receiver = request.user)).order_by("created_at")

    return render(request, "message/susurros.html", {
        "contactos": contactos,
        "chat_activo": chat_activo,
        "mensajes": mensajes,
    })