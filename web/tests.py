"""Pruebas automáticas de la aplicación web."""
from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .views import imagen_a_base64, FormatoImagenMalo

class ImagenBase64Tests(TestCase):
    """Pruebas para la función imagen_a_base64."""
    def test_imagen_vacia_devuelve_none(self):
        """Si no se proporciona ninguna imagen, la función devuelve None."""
        self.assertIsNone(imagen_a_base64(None))

    def test_formato_no_admitido_excepcion(self):
        """Si se proporciona un archivo que no es imagen, se lanza FormatoImagenMalo."""
        archivo_malo = SimpleUploadedFile(
            "documento.txt",
            b"contenido de prueba",
            content_type="text/plain",
        )
        with self.assertRaises(FormatoImagenMalo):
            imagen_a_base64(archivo_malo)

    def test_formato_si_admitido(self):
        """Si se proporciona un archivo de imagen válido, la función devuelve una cadena base64."""
        archivo_bueno = SimpleUploadedFile(
            "foto.png",
            b"datos_png",
            content_type="image/png",
        )
        resultado = imagen_a_base64(archivo_bueno)
        self.assertTrue(resultado.startswith("data:image/png;base64,"))

class Vistas(TestCase):
    """Pruebas para las vistas de la aplicación web."""
    def test_inicio(self):
        """La vista de inicio responde con un código 200."""
        respuesta = self.client.get(reverse("web"))
        self.assertEqual(respuesta.status_code, 200)

    def test_tablon(self):
        """La vista del tablón responde con un código 200."""
        respuesta = self.client.get(reverse("tablon"))
        self.assertEqual(respuesta.status_code, 200)
