from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils.text import slugify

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

class Pedido(models.Model):
    class Status(models.TextChoices):
        AGUARDANDO_PAGAMENTO = "aguardando_pagamento", "Aguardando pagamento"
        PAGO = "pago", "Pago"
        ENVIADO = "enviado", "Enviado"
        ENTREGUE = "entregue", "Entregue"
        CANCELADO = "cancelado", "Cancelado"

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="pedidos",
        verbose_name="Cliente",
    )
    status = models.CharField(
        "Status",
        max_length=25,
        choices=Status.choices,
        default=Status.AGUARDANDO_PAGAMENTO,
    )
    valor_total = models.DecimalField(
        "Valor total (R$)",
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    observacoes = models.TextField("Observações", blank=True)
    criado_em = models.DateTimeField("Data do pedido", auto_now_add=True)
    atualizado_em = models.DateTimeField("Atualizado em", auto_now=True)

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ["-criado_em"]

    def atualizar_total(self):
        total = sum(
            (item.subtotal for item in self.itens.all()),
            Decimal("0.00"),
        )
        self.valor_total = total
        self.save(update_fields=["valor_total", "atualizado_em"])

    @transaction.atomic
    def cancelar(self):
        if self.status == self.Status.CANCELADO:
            return
        if self.status in {self.Status.PAGO, self.Status.ENVIADO}:
            for item in self.itens.select_related("livro"):
                Livro.objects.filter(pk=item.livro_id).update(
                    estoque=models.F("estoque") + item.quantidade
                )
        self.status = self.Status.CANCELADO
        self.save(update_fields=["status", "atualizado_em"])

    def __str__(self):
        return f"Pedido #{self.pk} — {self.cliente.nome_completo}"


class ItemPedido(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="itens",
        verbose_name="Pedido",
    )
    livro = models.ForeignKey(
        Livro,
        on_delete=models.PROTECT,
        related_name="itens_pedido",
        verbose_name="Livro",
    )
    quantidade = models.PositiveIntegerField("Quantidade", default=1)
    preco_unitario = models.DecimalField(
        "Preço unitário (R$)",
        max_digits=10,
        decimal_places=2,
        blank=True,
    )

    class Meta:
        verbose_name = "Item do pedido"
        verbose_name_plural = "Itens do pedido"
        constraints = [
            models.UniqueConstraint(
                fields=["pedido", "livro"],
                name="unique_livro_por_pedido",
            )
        ]

    @property
    def subtotal(self):
        preco = (
            self.preco_unitario
            if self.preco_unitario is not None
            else self.livro.preco
        )
        return preco * self.quantidade

    def clean(self):
        if self.quantidade < 1:
            raise ValidationError({"quantidade": "A quantidade deve ser pelo menos 1."})
        if self.pk is None and self.livro_id:
            if self.quantidade > self.livro.estoque:
                raise ValidationError(
                    {
                        "quantidade": f"Estoque insuficiente ({self.livro.estoque} disponíveis)."
                    }
                )

    @transaction.atomic
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if self.preco_unitario is None:
            self.preco_unitario = self.livro.preco

        if is_new:
            atualizados = Livro.objects.filter(
                pk=self.livro_id,
                estoque__gte=self.quantidade,
            ).update(estoque=models.F("estoque") - self.quantidade)
            if atualizados == 0:
                raise ValidationError(
                    f"Estoque insuficiente para o livro '{self.livro.titulo}'."
                )

        super().save(*args, **kwargs)
        self.pedido.atualizar_total()

    @transaction.atomic
    def delete(self, *args, **kwargs):
        livro_id = self.livro_id
        qtd = self.quantidade
        pedido = self.pedido
        super().delete(*args, **kwargs)
        Livro.objects.filter(pk=livro_id).update(
            estoque=models.F("estoque") + qtd
        )
        pedido.atualizar_total()

    def __str__(self):
        return f"{self.quantidade}x {self.livro.titulo}"

