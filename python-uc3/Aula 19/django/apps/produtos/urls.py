from django.urls import path

from .views import (
    CategoriasListarView,
    ClientesListarView,
    PedidosListarView,
    ProdutoCreateView,
    ProdutoDeleteView,
    ProdutoDetailView,
    ProdutoListView,
    ProdutoUpdateView,
    ProdutosListarView,
)

app_name = "produtos"

urlpatterns = [
    path("", ProdutoListView.as_view(), name="lista"),
    path("itens/", ProdutosListarView.as_view(), name="produtos_listar"),
    path("itens/adicionar/", ProdutoCreateView.as_view(), name="adicionar"),
    path("itens/<int:pk>/", ProdutoDetailView.as_view(), name="detalhes"),
    path("itens/<int:pk>/editar/", ProdutoUpdateView.as_view(), name="editar"),
    path("itens/<int:pk>/remover/", ProdutoDeleteView.as_view(), name="remover"),
    path("categorias/", CategoriasListarView.as_view(), name="categorias_listar"),
    path("clientes/", ClientesListarView.as_view(), name="clientes_listar"),
    path("pedidos/", PedidosListarView.as_view(), name="pedidos_listar"),
]
