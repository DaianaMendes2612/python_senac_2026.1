from django.db import models
from django.conf import settings
from decimal import Decimal
from django.core.exceptions import ValidationError

"""
    Agrupa livros por gênero.

    Exemplos:
    - Romance
    - Fantasia
    - Ficção científica
    - Suspense e Policial (Thriller)
    """

class Categoria(models.Model):
    nome = models.CharField("Nome", max_length=100, unique=True)
    descricao = models.TextField(blank=True, null=True, verbose_name="Descrição")


    class Meta:
        # Nome legível exibido no Django Admin.
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"

        # Ordena as categorias em ordem alfabética pelo nome.
        ordering = ["nome"]

    def __str__(self):
        # Representação textual do objeto.
        return self.nome

class Livro(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="livros", verbose_name="Categoria",)
    titulo = models.CharField("Título", max_length=200)
    autor = models.CharField("Autor(a)", max_length=150)
    isbn = models.CharField("ISBN", max_length=20, blank=True, null=True, unique=True)
    sinopse = models.TextField("Sinopse", blank=True)
    preco = models.DecimalField("Preço (R$)", max_digits=10, decimal_places=2)
    estoque = models.PositiveIntegerField("Estoque", default=0)
    capa = models.ImageField("Capa", upload_to="capas_livros/", blank=True, null=True)
    ativo = models.BooleanField("Ativo na loja", default=True)
    criado_em = models.DateTimeField("Criado em", auto_now_add=True)
    atualizado_em = models.DateTimeField("Atualizado em", auto_now=True)

    class Meta:
        verbose_name = "Livro"
        verbose_name_plural = "Livros"
        ordering = ["titulo"]

    def clean(self):
        if self.preco is not None and self.preco <= Decimal("0.00"):
            raise ValidationError({"preco": "O preço deve ser maior que zero."})

    @property
    def disponivel(self):
        return self.ativo and self.estoque > 0

    def __str__(self):
        return f"{self.titulo} — {self.autor}"


class Cliente(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="cliente",
        verbose_name="Usuário",
    )
    nome_completo = models.CharField("Nome completo", max_length=180)
    email = models.EmailField("E-mail")
    telefone = models.CharField("Telefone", max_length=20, blank=True)
    cep = models.CharField("CEP", max_length=10, blank=True)
    endereco = models.CharField("Endereço", max_length=255)
    numero = models.CharField("Número", max_length=20)
    complemento = models.CharField("Complemento", max_length=100, blank=True)
    bairro = models.CharField("Bairro", max_length=100)
    cidade = models.CharField("Cidade", max_length=100)
    estado = models.CharField("UF", max_length=2)
    criado_em = models.DateTimeField("Cadastrado em", auto_now_add=True)

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ["nome_completo"]

    def __str__(self):
        if self.usuario:
            nome_usuario = self.usuario.get_full_name() or self.usuario.username
            return f"{self.nome_completo} ({nome_usuario})"
        return f"{self.nome_completo} ({self.email})"

