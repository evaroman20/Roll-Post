# Roll & Post

Red social sencilla desarrollada con Django como proyecto final para la comunidad de D&D.

# Lenguajes y librerías utilizadas

- Python 3
- Django
- SQLite (entorno local)
- PostgreSQL en Neon (producción en Vercel mediante 'DATABASE_URL')
- HTML
- CSS

# Instalación y ejecución en local

1) Clonar el repositorio (o abrir la carpeta del proyecto):
    
    git clone https://github.com/evaroman20/Roll-Post.git
    cd Roll-Post

2) Crear y activar el entorno virtual (venv):
    
    python -m venv env
    .\env\Scripts\Activate.ps1

3) Instalar dependencias:

    pip install -r requirements.txt

4) Aplicar migraciones de la BD:

    python manage.py migrate

5) Crear un superusuario (opcional, para acceder a /admin):

    python manage.py createsuperuser

6) Ejecutar el servidor de desarrollo:

    python manage.py runserver

7) Ejecutar los tests (opcional, en caso de que querer probar los tests):

    python manage.py test