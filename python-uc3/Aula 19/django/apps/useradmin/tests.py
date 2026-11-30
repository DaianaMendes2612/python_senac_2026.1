from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.urls import reverse


User = get_user_model()


class UserCrudViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin_user = User.objects.create_superuser(
            username="gerente",
            email="gerente@example.com",
            password="senha-segura-123",
        )
        cls.managed_user = User.objects.create_user(
            username="cliente",
            first_name="Ana",
            last_name="Silva",
            email="ana@example.com",
            password="senha-original-123",
        )

    def setUp(self):
        self.client.force_login(self.admin_user)

    def test_user_list_and_details_are_available(self):
        response = self.client.get(reverse("useradmin:lista"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "useradmin/user_list.html")
        self.assertContains(response, self.managed_user.username)

        response = self.client.get(
            reverse("useradmin:detalhes", args=[self.managed_user.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "useradmin/user_detail.html")
        self.assertContains(response, self.managed_user.email)

    def test_create_user_with_crispy_form(self):
        response = self.client.get(reverse("useradmin:adicionar"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "useradmin/user_form.html")
        self.assertContains(response, "form-control")

        response = self.client.post(
            reverse("useradmin:adicionar"),
            {
                "username": "novo-usuario",
                "first_name": "Novo",
                "last_name": "Usuário",
                "email": "novo@example.com",
                "password1": "Senha-forte-908!",
                "password2": "Senha-forte-908!",
            },
        )

        self.assertRedirects(response, reverse("useradmin:lista"))
        user = User.objects.get(username="novo-usuario")
        self.assertTrue(user.check_password("Senha-forte-908!"))

    def test_update_user_keeps_existing_password(self):
        response = self.client.post(
            reverse("useradmin:editar", args=[self.managed_user.pk]),
            {
                "username": "cliente-atualizado",
                "first_name": "Ana Maria",
                "last_name": "Silva",
                "email": "ana.maria@example.com",
                "is_active": "on",
            },
        )

        self.assertRedirects(response, reverse("useradmin:lista"))
        self.managed_user.refresh_from_db()
        self.assertEqual(self.managed_user.first_name, "Ana Maria")
        self.assertEqual(self.managed_user.email, "ana.maria@example.com")
        self.assertTrue(self.managed_user.check_password("senha-original-123"))

    def test_update_user_can_change_password(self):
        response = self.client.post(
            reverse("useradmin:editar", args=[self.managed_user.pk]),
            {
                "username": self.managed_user.username,
                "first_name": self.managed_user.first_name,
                "last_name": self.managed_user.last_name,
                "email": self.managed_user.email,
                "is_active": "on",
                "password1": "Senha-nova-forte-908!",
                "password2": "Senha-nova-forte-908!",
            },
        )

        self.assertRedirects(response, reverse("useradmin:lista"))
        self.managed_user.refresh_from_db()
        self.assertTrue(self.managed_user.check_password("Senha-nova-forte-908!"))

    def test_delete_user_requires_post_and_removes_user(self):
        delete_url = reverse("useradmin:excluir", args=[self.managed_user.pk])
        response = self.client.get(delete_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "useradmin/user_confirm_delete.html")

        response = self.client.post(delete_url)

        self.assertRedirects(response, reverse("useradmin:lista"))
        self.assertFalse(User.objects.filter(pk=self.managed_user.pk).exists())

    def test_anonymous_user_is_redirected_to_login(self):
        self.client.logout()

        response = self.client.get(reverse("useradmin:lista"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('useradmin:lista')}",
        )

    def test_authenticated_user_without_permission_is_forbidden(self):
        user_without_permissions = User.objects.create_user(
            username="sem-permissao",
            password="senha-segura-123",
        )
        self.client.force_login(user_without_permissions)

        response = self.client.get(reverse("useradmin:lista"))

        self.assertEqual(response.status_code, 403)

    def test_staff_with_change_permission_cannot_edit_superuser(self):
        staff_user = User.objects.create_user(
            username="operador",
            password="senha-segura-123",
            is_staff=True,
        )
        staff_user.user_permissions.add(
            Permission.objects.get(
                codename="change_user",
                content_type__app_label="auth",
            )
        )
        self.client.force_login(staff_user)

        response = self.client.get(
            reverse("useradmin:editar", args=[self.admin_user.pk])
        )

        self.assertEqual(response.status_code, 404)
