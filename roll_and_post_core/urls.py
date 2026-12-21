"""
URL configuration for loop_core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf.urls.static import static

from web import views
from web.forms import CustomLoginForm

urlpatterns = [
    path('admin/', admin.site.urls),

    path("", views.vista_inicio, name = "web"),
    path("registro/", views.registro, name = "registro"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name = "registration/login.html",
            authentication_form = CustomLoginForm
        ),
        name = "login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name = "logout"),
    path("tablon/", views.vista_tablon, name = "tablon"),
    path("post/nuevo/", views.vista_crear_post, name = "crear_post"),
    path("post/<uuid:id_post>/editar/", views.vista_editar_post, name = "editar_post"),
    path("post/<uuid:id_post>/borrar/", views.borrar_post, name = "borrar_post"),
    path("post/<uuid:id_post>/like/", views.toggle_like, name = "toggle_like"),
    path("post/<uuid:id_post>/comentar/", views.crear_comentario, name = "crear_comentario"),

    path("gremio/", views.vista_gremio, name = "gremio"),
    path("personaje/nuevo/", views.vista_crear_characters, name = "crear_character"),
    path("personaje/<uuid:id_character>/", views.vista_characters, name = "detalle_character"),
    path("personaje/<uuid:id_character>/editar/", views.vista_editar_characters, name = "editar_character"),
    path("personaje/<uuid:id_character>/borrar/", views.borrar_characters, name = "borrar_character"),

    path("perfil/", views.mi_perfil, name = "mi_perfil"),
    path("perfil/editar/", views.vista_editar_profile, name = "editar_profile"),
    path("perfil/<uuid:id_profile>/", views.vista_detalle_profile, name = "detalle_profile"),
    path("perfil/<uuid:id_profile>/seguir", views.toggle_follow, name = "toggle_follow"),

    path("mensajes/", views.vista_susurros, name = "susurros"),

    path("buscar/", views.busqueda, name="busqueda"),
]
