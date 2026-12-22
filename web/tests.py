"""Pruebas unitarias de la red social Roll & Post."""
from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .views import imagen_a_base64, Formato_Imagen_Malo

class Imagen_Base64_Tests(TestCase):
    """Pruebas para la conversión y validación de imágenes a Base64."""

    def test_imagen_vacia_devuelve_none(self):
        """Comprueba que pasar None devuelve None."""
        self.assertIsNone(imagen_a_base64(None))

    def test_formato_no_admitido_excepcion(self):
        """Comprueba que un archivo no válido lanza Formato_Imagen_Malo."""
        archivo_malo = SimpleUploadedFile(
            "documento.txt",
            b"contenido de prueba",
            content_type = "text/plain",
        )
        with self.assertRaises(Formato_Imagen_Malo):
            imagen_a_base64(archivo_malo)

    def test_formato_si_admitido(self):
        """Comprueba que una imagen PNG se convierte correctamente a Data URI Base64."""
        archivo_bueno = SimpleUploadedFile(
            "foto.png",
            b"datos_png",
            content_type = "image/png",
        )
        resultado = imagen_a_base64(archivo_bueno)
        self.assertTrue(resultado.startswith("data:image/png;base64,"))

class Vistas(TestCase):
    """Pruebas de respuesta básica de las vistas públicas."""

    def test_inicio(self):
        """Comprueba que la página de inicio responde con código 200."""
        respuesta = self.client.get(reverse("web"))
        self.assertEqual(respuesta.status_code, 200)

    def test_tablon(self):
        """Comprueba que la vista del tablón responde con código 200."""
        respuesta = self.client.get(reverse("tablon"))
        self.assertEqual(respuesta.status_code, 200)