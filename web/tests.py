from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .views import imagen_a_base64, Formato_Imagen_Malo

class Imagen_Base64_Tests(TestCase):
    def test_imagen_vacia_devuelve_none(self):
        self.assertIsNone(imagen_a_base64(None))

    def test_formato_no_admitido_excepcion(self):
        archivo_malo = SimpleUploadedFile(
            "documento.txt",
            b"contenido de prueba",
            content_type = "text/plain",
        )
        with self.assertRaises(Formato_Imagen_Malo):
            imagen_a_base64(archivo_malo)

    def test_formato_si_admitido(self):
            archivo_bueno = SimpleUploadedFile(
                "foto.png",
                b"datos_png",
                content_type = "image/png",
            )
            resultado = imagen_a_base64(archivo_bueno)
            self.assertTrue(resultado.startswith("data:image/png;base64,"))

class Vistas(TestCase):
    def test_inicio(self):
        respuesta = self.client.get(reverse("web"))
        self.assertEqual(respuesta.status_code, 200)

    def test_tablon(self):
            respuesta = self.client.get(reverse("tablon"))
            self.assertEqual(respuesta.status_code, 200)