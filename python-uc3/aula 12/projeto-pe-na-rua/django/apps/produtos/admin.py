from django.contrib import admin

# Importa os modelos que serão exibidos no painel administrativo.
# O ponto inicial indica importação relativa: estamos importando
# do arquivo models.py localizado na mesma aplicação.
from .models import Categoria, Produto, Cliente, EnderecoEntrega, Pedido, ComentarioAvaliacao


# Registra o modelo Receita com a configuração padrão do Django Admin.
#admin.site.register(Receita) # <-- Comentar (Aula 09)

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):

    list_display = ["nome"]
    search_fields = ["nome"]
    ordering = ["nome"]


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):

    list_display = ["nome"]
    search_fields = ["nome"]
    ordering = ["nome"]


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):

    list_display = ["usuario"]
    search_fields = ["usuario"]
    ordering = ["usuario"]

@admin.register(EnderecoEntrega)
class EnderecoEntregaAdmin(admin.ModelAdmin):

    list_display = ["cliente"]
    search_fields = ["cliente"]
    ordering = ["cliente"]

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):

    list_display = ["status"]
    search_fields = ["status"]
    ordering = ["status"]


@admin.register(ComentarioAvaliacao)
class ComentarioAvaliacaoAdmin(admin.ModelAdmin):

    list_display = ["criado_em"]
    search_fields = ["criado_em"]
    ordering = ["criado_em"]
