from unittest.mock import Mock, patch
import base64
import json

import requests
from django.test import TestCase, override_settings
from django.urls import reverse

from .services.auth_service import AuthenticationService


@override_settings(AUTH_MOCK=True)
class AuthenticationTests(TestCase):
    def test_login_page_loads(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)

    def test_login_with_invalid_credentials(self):
        response = self.client.post(
            reverse("login"),
            {
                "email": "usuario@teste.com",
                "senha": "senha-invalida",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "E-mail ou senha inválidos.")

    def test_login_with_valid_credentials(self):
        response = self.client.post(
            reverse("login"),
            {
                "email": "teste@unisync.com",
                "senha": "123456",
            },
        )

        self.assertRedirects(response, reverse("app"))
        self.assertIn("auth_token", self.client.session)

    @override_settings(AUTH_MOCK=False, API_BASE_URL="https://localhost:7129")
    @patch("authentication.services.auth_service.requests.post")
    def test_login_rejects_success_without_token(self, mock_post):
        response_api = Mock()
        response_api.status_code = 200
        response_api.json.return_value = {}
        mock_post.return_value = response_api

        response = self.client.post(
            reverse("login"),
            {"email": "usuario@teste.com", "senha": "senha-teste"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "O serviço de autenticação não retornou uma sessão válida.",
        )

    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse("dashboard"))

        self.assertRedirects(response, reverse("login"))

    def test_expired_jwt_clears_session_before_opening_app(self):
        payload = base64.urlsafe_b64encode(
            json.dumps({"exp": 1}).encode("utf-8")
        ).decode("ascii").rstrip("=")
        session = self.client.session
        session["auth_token"] = f"header.{payload}.signature"
        session.save()

        response = self.client.get(reverse("app"))

        self.assertRedirects(response, reverse("login"))
        self.assertNotIn("auth_token", self.client.session)

    def test_authenticated_user_can_access_app(self):
        session = self.client.session
        session["auth_token"] = "token-de-desenvolvimento"
        session.save()

        response = self.client.get(reverse("app"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="app"')

    def test_logout_clears_session(self):
        session = self.client.session
        session["auth_token"] = "token-de-desenvolvimento"
        session.save()

        response = self.client.get(reverse("logout"))

        self.assertRedirects(response, reverse("login"))
        self.assertNotIn("auth_token", self.client.session)

    @override_settings(
        AUTH_MOCK=False,
        API_BASE_URL="https://localhost:7129",
    )
    @patch("authentication.services.auth_service.requests.post")
    def test_api_login_success(self, mock_post):
        response_api = Mock()
        response_api.status_code = 200
        response_api.json.return_value = {
            "token": "token-real-de-teste",
        }
        mock_post.return_value = response_api

        resultado = AuthenticationService().login(
            email="usuario@teste.com",
            senha="123456",
        )

        self.assertTrue(resultado.success)
        self.assertEqual(resultado.token, "token-real-de-teste")

    @override_settings(
        AUTH_MOCK=False,
        API_BASE_URL="https://localhost:7129",
    )
    @patch("authentication.services.auth_service.requests.post")
    def test_api_login_invalid_credentials(self, mock_post):
        response_api = Mock()
        response_api.status_code = 401
        mock_post.return_value = response_api

        resultado = AuthenticationService().login(
            email="usuario@teste.com",
            senha="senha-invalida",
        )

        self.assertFalse(resultado.success)
        self.assertEqual(
            resultado.message,
            "E-mail ou senha inválidos.",
        )

    @override_settings(
        AUTH_MOCK=False,
        API_BASE_URL="https://localhost:7129",
    )
    @patch("authentication.services.auth_service.requests.post")
    def test_api_login_connection_error(self, mock_post):
        mock_post.side_effect = requests.RequestException

        resultado = AuthenticationService().login(
            email="usuario@teste.com",
            senha="123456",
        )

        self.assertFalse(resultado.success)
        self.assertEqual(
            resultado.message,
            "Não foi possível conectar ao serviço de autenticação.",
        )

    def test_register_mock_success(self):
        resultado = AuthenticationService().register(
            nome="Usuário de Teste",
            email="novo@unisync.com",
            senha="12345678",
        )

        self.assertTrue(resultado.success)
        self.assertEqual(
            resultado.user["nome"],
            "Usuário de Teste",
        )
        self.assertEqual(
            resultado.user["email"],
            "novo@unisync.com",
        )

    def test_register_mock_existing_email(self):
        resultado = AuthenticationService().register(
            nome="Usuário Existente",
            email="cadastrado@unisync.com",
            senha="12345678",
        )

        self.assertFalse(resultado.success)
        self.assertEqual(
            resultado.message,
            "O e-mail informado já está cadastrado.",
        )

    @override_settings(
        AUTH_MOCK=False,
        API_BASE_URL="https://localhost:7129",
    )
    @patch("authentication.services.auth_service.requests.post")
    def test_api_register_success(self, mock_post):
        response_api = Mock()
        response_api.status_code = 201
        response_api.json.return_value = {
            "id": "usuario-de-teste",
            "nome": "Usuário de Teste",
            "email": "novo@unisync.com",
            "dataCriacaoUtc": "2026-11-10T00:00:00Z",
        }
        mock_post.return_value = response_api

        resultado = AuthenticationService().register(
            nome="Usuário de Teste",
            email="novo@unisync.com",
            senha="12345678",
        )

        self.assertTrue(resultado.success)
        self.assertEqual(
            resultado.user["email"],
            "novo@unisync.com",
        )

    def test_home_page_loads(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("login"))
        self.assertContains(response, "Criar minha conta")

    def test_register_choice_page_loads(self):
        response = self.client.get(reverse("register"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Aluno")
        self.assertContains(response, "Professor")

    def test_student_register_page_loads(self):
        response = self.client.get(
            reverse(
                "register_form",
                kwargs={"tipo_usuario": "aluno"},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cadastro de aluno")
        self.assertNotContains(response, "Código do professor")

    def test_professor_register_page_loads(self):
        response = self.client.get(
            reverse(
                "register_form",
                kwargs={"tipo_usuario": "professor"},
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cadastro de professor")
        self.assertContains(response, "Código do professor")

    def test_invalid_user_type_redirects_to_register_choice(self):
        response = self.client.get(
            reverse(
                "register_form",
                kwargs={"tipo_usuario": "diretor"},
            )
        )

        self.assertRedirects(response, reverse("register"))

    def test_professor_register_requires_code(self):
        response = self.client.post(
            reverse(
                "register_form",
                kwargs={"tipo_usuario": "professor"},
            ),
            {
                "nome": "Professor de Teste",
                "email": "professor@teste.com",
                "senha": "12345678",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "O código do professor é obrigatório.",
        )

    @override_settings(AUTH_MOCK=True)
    def test_professor_mock_register_success(self):
        resultado = AuthenticationService().register(
            nome="Professor de Teste",
            email="professor@teste.com",
            senha="12345678",
            tipo_usuario="professor",
            codigo_professor="codigo-de-teste",
        )

        self.assertTrue(resultado.success)
        self.assertEqual(
            resultado.user["tipo"],
            "professor",
        )

@override_settings(AUTH_MOCK=False, API_BASE_URL="http://api-dotnet:8080")
class RealAuthenticationFlowTests(TestCase):
    def test_professor_form_has_code(self):
        response = self.client.get("/cadastro/professor/")
        self.assertContains(response, 'name="codigo_professor"')
        from .forms import RegisterForm
        self.assertTrue(RegisterForm(tipo_usuario="professor").fields["codigo_professor"].required)

    @patch("authentication.services.auth_service.requests.post")
    def test_login_uses_our_api_and_refuses_redirect(self, post):
        post.return_value.status_code = 302
        result = AuthenticationService().login("teste@example.com", "senha-teste")
        self.assertFalse(result.success)
        self.assertEqual(post.call_args.args[0], "http://api-dotnet:8080/api/usuarios/login")
        self.assertFalse(post.call_args.kwargs["allow_redirects"])

    @patch("authentication.services.auth_service.requests.post")
    def test_professor_code_sent_to_our_api(self, post):
        post.return_value.status_code = 201
        post.return_value.json.return_value = {"id":"teste"}
        result = AuthenticationService().register("Teste", "teste@example.com", "senha-teste", "professor", "CODIGO-TESTE")
        self.assertTrue(result.success)
        self.assertEqual(post.call_args.args[0], "http://api-dotnet:8080/api/usuarios/professores")
        self.assertEqual(post.call_args.kwargs["json"]["codigoProfessor"], "CODIGO-TESTE")
