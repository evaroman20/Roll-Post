from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import Profile, Character, Post, Like, Message
from .forms import ProfileForm, CharacterForm, PostForm, CommentForm, MessageForm, CustomRegistroForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
import base64

def imagen_a_base64(archivo):
    if not archivo:
        return None
    datos = base64.b64encode(archivo.read()).decode("utf-8")
    return f"data:{archivo.content_type};base64,{datos}"

def vista_inicio(request):
    return render(request, "inicio.html")

def registro(request):
    if request.method == "POST":
        form = CustomRegistroForm(request.POST)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("web")
    else:
        form = CustomRegistroForm()
    return render(request, "registration/registro.html", {"form": form})

# VISTA TABLÓN PRINCIPAL (POSTS, LIKES Y COMMENTS)

def vista_tablon(request):
    post = Post.objects.all().order_by("-created_at")
    post_form = PostForm(user = request.user) if request.user.is_authenticated else None
    comment_form = CommentForm()
    mis_personajes = Character.objects.filter(user = request.user) if request.user.is_authenticated else []
    return render(request, "post/tablon.html", {
        "posts": post,
        "post_form": post_form,
        "comment_form": comment_form,
        "mis personajes": mis_personajes,
    })

@login_required
def vista_crear_post(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, user = request.user)
        if form.is_valid():
            post = form.save(commit = False)
            post.user = request.user
            archivo_subido = request.FILES.get("image")
            if archivo_subido:
                post.image = imagen_a_base64(archivo_subido)
            post.save()
            return redirect("tablon")
    else:
        form = PostForm(user = request.user)
    return render (request, "post/formulario.html", {"form": form})

@login_required
def vista_editar_post(request, id_post):
    post_viejo = get_object_or_404(Post, id = id_post, user = request.user)
    if request.method == "POST":
        form = PostForm(request.POST, instance = post_viejo, user = request.user)
        if form.is_valid():
            post = form.save(commit = False)
            archivo_subido = request.FILES.get("image")
            if archivo_subido:
                post.image = imagen_a_base64(archivo_subido)
            post.save()
            return redirect("tablon")
    else:
        form = PostForm(instance = post_viejo, user = request.user)
    return render(request, "post/formulario.html", {"form": form})

@login_required
def borrar_post(request, id_post):
    post = get_object_or_404(Post, id = id_post, user = request.user)
    if request.method == "POST":
        post.delete()
        return redirect("tablon")
    return render(request, "post/confirmar_borrado.html", {"post": post})

@login_required
def toggle_like(request, id_post):
    post = get_object_or_404(Post, id = id_post)
    like, creado = Like.objects.get_or_create(user = request.user, post = post)
    if not creado:
        like.delete()
    return redirect("tablon")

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
    return redirect("tablon")


# VISTAS DE PROFILES

def vista_detalle_profile(request, id_profile):
    profile_seleccionado = get_object_or_404(Profile, id = id_profile)
    character_user = Character.objects.filter(user = profile_seleccionado.user)
    post_user = Post.objects.filter(user = profile_seleccionado.user).order_by("-id")
    return render(request, "profile/detalle.html", {
        "profiles": profile_seleccionado,
        "characters": character_user,
        "posts": post_user,
    })

@login_required
def vista_editar_profile(request, id_profile):
    profile_viejo = get_object_or_404(Profile, id = id_profile, user = request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, instance = profile_viejo)
        if form.is_valid():
            profile = form.save(commit = False)
            archivo_subido = request.FILES.get("photo")
            if archivo_subido:
                profile.photo = imagen_a_base64(archivo_subido)
            profile.save()
        return redirect("detalle_profile", id_profile = profile_viejo.id)
    else:
        form = ProfileForm(instance = profile_viejo)
    return render(request, "profile/formulario.html", {"form": form})


# VISTAS DE GREMIO/CHARACTERS

def vista_gremio(request):
    characters = Character.objects.filter(is_public = True).order_by("-level")
    return render(request, "character/gremio.html", {"characters": characters})

def vista_characters(request, id_character):
    character_seleccionado = get_object_or_404(Character, id = id_character)
    return render(request, "character/detalle.html", {"character": character_seleccionado})

@login_required
def vista_crear_characters(request):
    if request.method == "POST":
        form = CharacterForm(request.POST, request.FILES)
        if form.is_valid():
            character = form.save(commit = False)
            character.user = request.user
            character_subido = request.FILES.get("avatar")
            if character_subido:
                character.avatar = imagen_a_base64(character_subido)
            character.save()
            return redirect("gremio")
    else:
        form = CharacterForm()
    return render(request, "character/formulario.html", {"form": form})


@login_required
def vista_editar_characters(request, id_character):
    character_viejo = get_object_or_404(Character, id = id_character, user = request.user)
    if request.method == "POST":
        form = CharacterForm(request.POST, request.FILES, instance = character_viejo)
        if form.is_valid():
            character = form.save(commit = False)
            character_subido = request.FILES.get("avatar")
            if character_subido:
                character.avatar = imagen_a_base64(character_subido)
            character.save()
            return redirect("detalle_character", id_character = character_viejo.id)
        else:
            form = CharacterForm(instance = character_viejo)
        return render(request, "character/formulario.html", {"form": form, "character": character_viejo})

@login_required
def borrar_characters(request, id_character):
    character = get_object_or_404(Character, id = id_character, user = request.user)
    if request.method == "POST":
            character.delete()
            return redirect("gremio")
    return render(request, "character/confirmar_borrado.html", {"character": character})


# VISTAS DE MENSAJES

@login_required
def vista_susurros(request):
    mensajes = Message.objects.filter(Q(sender = request.user) | Q(receiver = request.user)).select_related("sender", "receiver", "sender__profile", "receiver__profile").order_by("-created_at")
    if request.method == "POST":
        form = MessageForm(request.POST, user = request.user)
        if form.is_valid():
            mensaje = form.save(commit = False)
            mensaje.sender = request.user
            mensaje.save()
            return redirect("susurros")
    else:
        form = MessageForm()
    return render(request, "message/susurros.html", {"mensajes": mensajes, "form": form})




