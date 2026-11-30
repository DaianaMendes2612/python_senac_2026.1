import re
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Categoria, Cliente, EnderecoEntrega, ItemPedido, Pedido, Produto


class NavbarTests(TestCase):
    def test_administration_menu_is_shown_only_to_authenticated_users(self):
        response = self.client.get("/")
        self.assertNotContains(response, "Administração")

        user = get_user_model().objects.create_user(
            username="usuario",
            password="senha",
        )
        self.client.force_login(user)

        response = self.client.get("/")

        self.assertContains(response, "Administração")
        for label, url_name in (
            ("Produtos", "produtos:produtos_listar"),
            ("Categorias", "admin:produtos_categoria_changelist"),
            ("Clientes", "admin:produtos_cliente_changelist"),
            ("Pedidos", "admin:produtos_pedido_changelist"),
        ):
            self.assertRegex(
                response.content.decode(),
                rf'href="{re.escape(reverse(url_name))}"[^>]*>\s*'
                rf'(?:<i\b[^>]*></i>\s*)?{label}\s*</a>',
            )


class ProdutoListViewTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="admin-teste")
        self.client.force_login(user)

    def test_lista_exibe_todos_os_produtos_em_cards(self):
        categoria = Categoria.objects.create(nome="Calçados")
        Produto.objects.create(
            categoria=categoria,
            nome="Bota de trilha",
            descricao="Bota para caminhadas",
            preco="249.90",
            quantidade_estoque=5,
        )
        Produto.objects.create(
            categoria=categoria,
            nome="Tênis de caminhada",
            descricao="Tênis confortável",
            preco="179.90",
            quantidade_estoque=3,
            imagem="produtos/tenis.png",
        )

        response = self.client.get(reverse("produtos:lista"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "produtos/lista_produtos.html")
        self.assertContains(response, "Bota de trilha")
        self.assertContains(response, "Tênis de caminhada")
        self.assertEqual(response.content.count(b'class="card h-100"'), 2)
        self.assertContains(response, 'src="/static/produtos/imagem-padrao.svg"')
        self.assertContains(response, 'src="/media/produtos/tenis.png"')
        self.assertContains(response, "Adicionar ao carrinho")
        self.assertContains(response, "Detalhes")
        for produto in Produto.objects.all():
            self.assertContains(response, reverse("produtos:detalhes", args=[produto.pk]))

    def test_lista_exibe_mensagem_quando_nao_ha_produtos(self):
        response = self.client.get(reverse("produtos:lista"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Nenhum produto cadastrado.")

    def test_listagem_em_tabela_exibe_acoes(self):
        user = get_user_model().objects.get(username="admin-teste")
        user.user_permissions.add(
            *Permission.objects.filter(
                content_type__app_label="produtos",
                codename__in=("add_produto", "change_produto", "delete_produto"),
            )
        )
        categoria = Categoria.objects.create(nome="Calçados")
        produto = Produto.objects.create(
            categoria=categoria,
            nome="Bota de trilha",
            preco="249.90",
            quantidade_estoque=5,
        )

        response = self.client.get(reverse("produtos:produtos_listar"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "produtos/lista_produtos-tabela.html")
        self.assertContains(response, reverse("produtos:adicionar"))
        for action in ("detalhes", "editar", "remover"):
            self.assertContains(response, reverse(f"produtos:{action}", args=[produto.pk]))
        self.assertLess(
            response.content.index(b"Adicionar"),
            response.content.index(b"<table"),
        )
        self.assertContains(response, "<table")
        self.assertContains(response, "Bota de trilha")
        self.assertContains(response, "Visualizar")
        self.assertContains(response, "Editar")
        self.assertContains(response, "Remover")


class CadastrosListViewTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="admin-teste")
        self.client.force_login(user)

        self.categoria = Categoria.objects.create(
            nome="Calçados",
            descricao="Calçados para trilha",
        )
        usuario = get_user_model().objects.create_user(
            username="cliente-teste",
            first_name="Cliente",
            last_name="Teste",
        )
        self.cliente = Cliente.objects.create(
            usuario=usuario,
            telefone="11999990000",
            cpf="123.456.789-00",
        )
        self.endereco = EnderecoEntrega.objects.create(
            cliente=self.cliente,
            logradouro="Rua das Trilhas",
            numero="10",
            bairro="Centro",
            cidade="São Paulo",
            estado="SP",
            cep="01000-000",
        )
        self.pedido = Pedido.objects.create(
            cliente=self.cliente,
            endereco_entrega=self.endereco,
        )

    def test_lista_categorias(self):
        response = self.client.get(reverse("produtos:categorias_listar"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "produtos/lista_categorias.html")
        self.assertContains(response, self.categoria.nome)
        self.assertContains(response, self.categoria.descricao)

    def test_lista_clientes(self):
        response = self.client.get(reverse("produtos:clientes_listar"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "produtos/lista_clientes.html")
        self.assertContains(response, "Cliente Teste")
        self.assertContains(response, self.cliente.cpf)

    def test_lista_pedidos(self):
        response = self.client.get(reverse("produtos:pedidos_listar"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "produtos/lista_pedidos.html")
        self.assertContains(response, f"#{self.pedido.pk}")
        self.assertContains(response, "Cliente Teste")
        self.assertContains(response, "Pendente")
        self.assertContains(response, "R$ 0.00")


class ProtectedProductListViewsTests(TestCase):
    protected_views = (
        "produtos:produtos_listar",
        "produtos:categorias_listar",
        "produtos:clientes_listar",
        "produtos:pedidos_listar",
    )

    def test_anonymous_users_are_redirected_to_login(self):
        for view_name in self.protected_views:
            with self.subTest(view=view_name):
                response = self.client.get(reverse(view_name))

                self.assertRedirects(
                    response,
                    f"{reverse('login')}?next={reverse(view_name)}",
                )

    def test_authenticated_users_can_access_protected_views(self):
        user = get_user_model().objects.create_user(username="admin-teste")
        self.client.force_login(user)

        for view_name in self.protected_views:
            with self.subTest(view=view_name):
                response = self.client.get(reverse(view_name))
                self.assertEqual(response.status_code, 200)


class ProdutoCrudTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(
            username="gerente", email="gerente@example.com", password="senha-teste"
        )
        cls.categoria = Categoria.objects.create(nome="Calçados")
        cls.produto = Produto.objects.create(
            categoria=cls.categoria,
            nome="Bota",
            descricao="Para trilhas",
            preco="150.00",
            quantidade_estoque=4,
        )

    def setUp(self):
        self.client.force_login(self.admin)
        self.dados = {
            "categoria": self.categoria.pk,
            "nome": "Tênis",
            "descricao": "Para caminhada",
            "preco": "99.90",
            "quantidade_estoque": 7,
        }

    def test_formularios_crispy_e_criacao_com_imagem(self):
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                url = reverse("produtos:adicionar")
                response = self.client.get(url)
                self.assertContains(response, "form-control")
                self.assertContains(response, 'enctype="multipart/form-data"')
                self.assertContains(response, 'name="csrfmiddlewaretoken"')
                imagem = SimpleUploadedFile(
                    "foto.gif",
                    (
                        b"GIF89a\x01\x00\x01\x00\x80\x00\x00"
                        b"\x00\x00\x00\xff\xff\xff!\xf9\x04\x00"
                        b"\x00\x00\x00\x00,\x00\x00\x00\x00\x01"
                        b"\x00\x01\x00\x00\x02\x02D\x01\x00;"
                    ),
                    content_type="image/gif",
                )
                response = self.client.post(url, {**self.dados, "imagem": imagem})
                self.assertRedirects(response, reverse("produtos:produtos_listar"))
                produto = Produto.objects.get(nome="Tênis")
                self.assertTrue(produto.imagem.storage.exists(produto.imagem.name))
                self.assertEqual(produto.quantidade_estoque, 7)
                response = self.client.post(
                    reverse("produtos:editar", args=[produto.pk]), self.dados
                )
                self.assertRedirects(response, reverse("produtos:produtos_listar"))
                produto.refresh_from_db()
                self.assertTrue(produto.imagem.storage.exists(produto.imagem.name))

    def test_edicao_e_validacao_do_formulario(self):
        url = reverse("produtos:editar", args=[self.produto.pk])
        response = self.client.get(url)
        self.assertContains(response, "form-control")
        self.assertContains(response, "Bota")
        response = self.client.post(url, {**self.dados, "preco": "inválido"})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context["form"], "preco", "Enter a number.")
        self.produto.refresh_from_db()
        self.assertEqual(self.produto.nome, "Bota")
        response = self.client.post(url, self.dados)
        self.assertRedirects(response, reverse("produtos:produtos_listar"))
        self.produto.refresh_from_db()
        self.assertEqual(self.produto.nome, "Tênis")
        self.assertEqual(str(self.produto.preco), "99.90")

    def test_campos_obrigatorios_estoque_e_imagem_invalidos(self):
        response = self.client.post(
            reverse("produtos:adicionar"),
            {
                **self.dados,
                "nome": "",
                "quantidade_estoque": -1,
                "imagem": SimpleUploadedFile("invalida.png", b"nao e imagem"),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.context["form"].errors), {"nome", "quantidade_estoque", "imagem"})
        self.assertEqual(Produto.objects.count(), 1)

    def test_detalhes_publicos_e_exclusao_confirmada(self):
        self.client.logout()
        response = self.client.get(reverse("produtos:detalhes", args=[self.produto.pk]))
        self.assertContains(response, "Para trilhas")
        self.assertContains(response, "Calçados")
        self.assertContains(response, "/static/produtos/imagem-padrao.svg")
        self.client.force_login(self.admin)
        url = reverse("produtos:remover", args=[self.produto.pk])
        response = self.client.get(url)
        self.assertContains(response, "Confirmar exclusão")
        self.assertTrue(Produto.objects.filter(pk=self.produto.pk).exists())
        response = self.client.post(url)
        self.assertRedirects(response, reverse("produtos:produtos_listar"))
        self.assertFalse(Produto.objects.filter(pk=self.produto.pk).exists())

    def test_produto_de_pedido_nao_pode_ser_removido(self):
        usuario = get_user_model().objects.create_user(username="cliente")
        cliente = Cliente.objects.create(usuario=usuario, cpf="12345678900")
        endereco = EnderecoEntrega.objects.create(
            cliente=cliente, logradouro="Rua", numero="1", bairro="Centro",
            cidade="São Paulo", estado="SP", cep="01000000",
        )
        pedido = Pedido.objects.create(cliente=cliente, endereco_entrega=endereco)
        ItemPedido.objects.create(
            pedido=pedido, produto=self.produto, quantidade=1, preco_unitario="150.00"
        )
        url = reverse("produtos:remover", args=[self.produto.pk])
        for method in (self.client.post, self.client.delete):
            with self.subTest(method=method.__name__):
                response = method(url)
                self.assertContains(response, "vinculado a pedidos", status_code=409)
                self.assertTrue(Produto.objects.filter(pk=self.produto.pk).exists())

    def test_permissoes_e_produto_inexistente(self):
        urls = [
            reverse("produtos:adicionar"),
            reverse("produtos:editar", args=[self.produto.pk]),
            reverse("produtos:remover", args=[self.produto.pk]),
        ]
        self.client.logout()
        for url in urls:
            self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")
        usuario = get_user_model().objects.create_user(username="sem-permissao")
        self.client.force_login(usuario)
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 403)
            self.assertEqual(self.client.post(url, self.dados).status_code, 403)
        response = self.client.get(reverse("produtos:produtos_listar"))
        for url in urls:
            self.assertNotContains(response, url)
        usuario.user_permissions.add(
            Permission.objects.get(content_type__app_label="produtos", codename="change_produto")
        )
        self.client.force_login(usuario)
        self.assertEqual(self.client.get(urls[0]).status_code, 403)
        self.assertEqual(self.client.get(urls[1]).status_code, 200)
        self.assertEqual(self.client.get(urls[2]).status_code, 403)
        response = self.client.get(reverse("produtos:produtos_listar"))
        self.assertContains(response, urls[1])
        self.assertNotContains(response, urls[0])
        self.assertNotContains(response, urls[2])
        self.client.force_login(self.admin)
        for action in ("detalhes", "editar", "remover"):
            self.assertEqual(self.client.get(reverse(f"produtos:{action}", args=[99999])).status_code, 404)
