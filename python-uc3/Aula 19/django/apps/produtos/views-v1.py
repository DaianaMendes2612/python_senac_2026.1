from django.views.generic import ListView

from .models import Categoria, Cliente, Pedido, Produto


class ProdutoListView(ListView):
    model = Produto
    template_name = "produtos/lista_produtos.html"
    context_object_name = "produtos"
    queryset = Produto.objects.select_related("categoria")


class ProdutosListarView(ListView):
    model = Produto
    template_name = "produtos/lista_produtos-tabela.html"
    context_object_name = "produtos"
    queryset = Produto.objects.select_related("categoria")


class CategoriasListarView(ListView):
    model = Categoria
    template_name = "produtos/lista_categorias.html"
    context_object_name = "categorias"


class ClientesListarView(ListView):
    model = Cliente
    template_name = "produtos/lista_clientes.html"
    context_object_name = "clientes"
    queryset = Cliente.objects.select_related("usuario")


class PedidosListarView(ListView):
    model = Pedido
    template_name = "produtos/lista_pedidos.html"
    context_object_name = "pedidos"
    queryset = (
        Pedido.objects.select_related("cliente__usuario", "endereco_entrega")
        .prefetch_related("itens")
    )
