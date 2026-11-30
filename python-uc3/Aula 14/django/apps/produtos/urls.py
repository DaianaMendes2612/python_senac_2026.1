from django.urls import path

# CategoriasListarView, ClientesListarView, PedidosListarView,ProdutosListarView,
from .views import (
    ProdutoListView,
    CategoriaListView,
    ClienteListView,
)

app_name = "produtos"

urlpatterns = [
    path("", ProdutoListView.as_view(), name="lista"),
    path("categorias/", CategoriaListView.as_view(), name="categoria"),
    path("clientes/", ClienteListView.as_view(), name="cliente"),
]