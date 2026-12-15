from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Mascota, Perfil


class RegistroTests(TestCase):
    def _datos_validos(self, **overrides):
        base = {
            "first_name": "Laura",
            "last_name": "Gómez",
            "username": "laura",
            "telefono": "3001234567",
            "email": "laura@correo.example",
            "email2": "laura@correo.example",
            "barrio": "San Fernando",
            "direccion": "Calle 5 # 38-20",
            "password": "ClaveSegura123!",
            "password2": "ClaveSegura123!",
        }
        base.update(overrides)
        return base

    def test_registro_valido_crea_usuario_perfil_rol_y_sesion(self):
        respuesta = self.client.post(
            reverse("registro"),
            self._datos_validos(),
        )
        self.assertRedirects(respuesta, reverse("verificar_correo"))

        pendiente = self.client.session.get("registro_pendiente")
        self.assertIsNotNone(pendiente)
        codigo = pendiente["codigo"]

        confirmacion = self.client.post(
            reverse("verificar_correo"),
            {"codigo": codigo},
        )
        self.assertRedirects(confirmacion, reverse("inicio"))

        usuario = User.objects.get(username="laura")
        self.assertEqual(usuario.email, "laura@correo.example")
        self.assertTrue(usuario.groups.filter(name="Cliente").exists())
        self.assertTrue(Perfil.objects.filter(usuario=usuario, barrio="San Fernando").exists())

    def test_usuario_duplicado_es_rechazado(self):
        User.objects.create_user(username="laura", email="otro@correo.example", password="Password123!")
        respuesta = self.client.post(reverse("registro"), self._datos_validos())
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Ese nombre de usuario ya está registrado.")

    def test_correo_invalido_es_rechazado(self):
        respuesta = self.client.post(
            reverse("registro"),
            self._datos_validos(email="sin-arroba", email2="sin-arroba"),
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Ingresa un correo electrónico válido.")

    def test_correos_distintos_son_rechazados(self):
        respuesta = self.client.post(
            reverse("registro"),
            self._datos_validos(email="laura@correo.example", email2="distinto@correo.example"),
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Los dos correos electrónicos no coinciden.")

    def test_telefono_corto_es_rechazado(self):
        respuesta = self.client.post(reverse("registro"), self._datos_validos(telefono="12345"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "El teléfono debe tener exactamente 10 dígitos numéricos.")


class MascotaTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(username="carlos", password="Password123!")
        self.client.force_login(self.usuario)

    def test_crear_y_eliminar_mascota(self):
        respuesta = self.client.post(
            reverse("nueva_mascota"),
            {"nombre": "Toby", "especie": "PERRO", "raza": "Criollo", "edad_anios": "3"},
        )
        self.assertRedirects(respuesta, reverse("perfil"))
        mascota = Mascota.objects.get(propietario=self.usuario, nombre="Toby")
        self.assertEqual(mascota.edad_anios, 3)

        eliminar = self.client.post(reverse("eliminar_mascota", args=[mascota.id]))
        self.assertRedirects(eliminar, reverse("perfil"))
        self.assertFalse(Mascota.objects.filter(id=mascota.id).exists())
