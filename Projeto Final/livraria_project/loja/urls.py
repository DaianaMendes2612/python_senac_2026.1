from django.urls import path
from . import views

app_name = "loja"

urlpatterns = [
    path("", views.LivroListView.as_view(), name="catalogo"),
    path("categoria/<int:categoria_id>/", views.LivroListView.as_view(), name="por_categoria"),
    path("livro/<int:livro_id>/", views.detalhe_livro, name="detalhe_livro"),
    path("cadastro/", views.cadastrar_cliente, name="cadastro_cliente"),
    path("carrinho/", views.detalhe_carrinho, name="detalhe_carrinho"),
    path("carrinho/adicionar/<int:livro_id>/", views.adicionar_ao_carrinho, name="adicionar_ao_carrinho"),
    path("carrinho/atualizar/<int:livro_id>/", views.atualizar_quantidade_carrinho, name="atualizar_quantidade_carrinho"),
    path("carrinho/remover/<int:livro_id>/", views.remover_do_carrinho, name="remover_do_carrinho"),
    path("categorias/", views.categoria_lista, name="categoria_lista"),
    path("categorias/nova/", views.categoria_criar, name="categoria_criar"),
    path("categorias/<int:categoria_id>/editar/", views.categoria_editar, name="categoria_editar"),
    path("categorias/<int:categoria_id>/excluir/", views.categoria_excluir, name="categoria_excluir"),
    path("livros/", views.livro_lista, name="livro_lista"),
    path("livros/novo/", views.livro_criar, name="livro_criar"),
    path("livros/<int:livro_id>/editar/", views.livro_editar, name="livro_editar"),
    path("livros/<int:livro_id>/excluir/", views.livro_excluir, name="livro_excluir"),

]