from django.contrib import admin
from .models import Categoria, Cliente, ItemPedido, Livro, Pedido


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["id", "nome", "descricao"]
    search_fields = ["nome", "descricao"]
    ordering = ["nome"]


@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = ["titulo", "autor", "categoria", "preco", "estoque", "ativo"]
    list_filter = ["ativo", "categoria"]
    search_fields = ["titulo", "autor", "isbn"]
    list_editable = ["preco", "estoque", "ativo"]


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ["nome_completo", "email", "telefone", "cidade", "estado"]
    search_fields = ["nome_completo", "email", "cidade"]
    list_filter = ["estado"]


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 1
    readonly_fields = ["subtotal"]


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ["id", "cliente", "status", "valor_total", "criado_em"]
    list_filter = ["status", "criado_em"]
    search_fields = ["id", "cliente__nome_completo", "cliente__email"]
    readonly_fields = ["valor_total", "criado_em", "atualizado_em"]
    inlines = [ItemPedidoInline]


@admin.register(ItemPedido)
class ItemPedidoAdmin(admin.ModelAdmin):
    list_display = ["id", "pedido", "livro", "quantidade", "preco_unitario", "subtotal"]
    list_filter = ["pedido__status"]
    search_fields = ["pedido__id", "livro__titulo"]