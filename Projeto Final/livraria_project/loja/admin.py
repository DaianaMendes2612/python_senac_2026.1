from django.contrib import admin
from .models import Categoria, Cliente, Livro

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