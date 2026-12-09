from django.shortcuts import render, get_object_or_404, redirect
from .models import Profile, Character, Post, Like, Comment, Message
from .forms import ProfileForm, CharacterForm, PostForm, LikeForm, CommentForm, MessageForm
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import permission_required

def vista_inicio(request):
    return render(request, "inicio.html")

# VISTAS DE PROFILES

def vista_detalle_profiles(request, id_user):
    profile_seleccionado = get_object_or_404(Profile, id = id_user)
    return render(request, "profile/detalle.html", {"profile": profile_seleccionado})

def vista_crear_profile(request):
    if request.method == "POST":
      form = ProfileForm(request.POST)
      if form.is_valid():
            form.save()
            return redirect("web")
    else:
         form = ProfileForm()

    return render(request, "profile/formulario.html", {"form": form})

def vista_editar_profile(request, id_user):
    profile_viejo = get_object_or_404(Profile, id = id_user)
    if request.method == "POST":
       form = ProfileForm(request.POST, instance = profile_viejo)
       if form.is_valid():
          form.save()
          return redirect("detalle", id_user = profile_viejo.id)
    else:
       form = ProfileForm(instance = profile_viejo)
    return render(request, "profile/formulario.html", {"form": form})

def borrar_profile(request, id_user):
    profile = get_object_or_404(Profile, id = id_user)
    if request.method == "POST":
            profile.delete()
            return redirect("profile")
    return render(request, "profile/confirmar_borrado.html", {"profile": profile})

   

def registro(request):
  if request.method == "POST":
    form = UserCreationForm(request.POST)
    if form.is_valid():
      user = form.save()
      login(request, user)
      return redirect("catalogo")
  else:
    form = UserCreationForm()
  return render(request, "registration/registro.html", {"form": form})

