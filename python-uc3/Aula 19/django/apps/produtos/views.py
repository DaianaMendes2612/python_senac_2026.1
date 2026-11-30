"""
MÓDULO: views.py
OBJETIVO:
    Apresentar dados do banco em páginas HTML utilizando as Class-Based Views (CBVs)
    do Django para listar e gerenciar registros.
"""

# 1. IMPORTAÇÕES DO DJANGO
# A ListView é uma classe pronta do Django que automatiza todo o processo de:
# - Consultar o banco de dados
# - Paginar ou filtrar registros (se necessário)
# - Enviar os dados para um arquivo HTML (template)
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import ProtectedError
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

# 2. IMPORTAÇÕES DOS NOSSOS MODELOS
# Importamos as tabelas/classes definidas no arquivo models.py do mesmo app (.)
from .forms import ProdutoForm
from .models import Categoria, Cliente, Pedido, Produto


# ==============================================================================
# VIEW 1: Exibição de Produtos em Formato de Cards / Catálogo
# ==============================================================================
class ProdutoListView(ListView):
    # 'model': Informa ao Django qual tabela do banco de dados será consultada.
    model = Produto

    # 'template_name': Caminho do arquivo HTML que vai receber os dados e renderizar a tela.
    template_name = "produtos/lista_produtos.html"

    # 'context_object_name': Nome da variável que você usará dentro do HTML para percorrer os itens.
    # Exemplo no HTML: {% for produto in produtos %} ... {% endfor %}
    # (Se não definir, o Django cria por padrão 'object_list' ou 'produto_list').
    context_object_name = "produtos"

    # 'queryset': Sobrescreve a consulta padrão (Produto.objects.all()).
    # DICA DE PERFORMANCE (Problema do N+1):
    # Como Produto possui uma ForeignKey para Categoria, o método 'select_related("categoria")'
    # realiza um INNER/LEFT JOIN no SQL. Isso carrega os dados da categoria na MESMA consulta,
    # evitando que o banco seja chamado novamente a cada produto exibido no loop do template.
    queryset = Produto.objects.select_related("categoria")


# ==============================================================================
# VIEW 2: Exibição de Produtos em Formato de Tabela Administrativa
# ==============================================================================
class ProdutosListarView(LoginRequiredMixin, ListView):
    # Demonstra a flexibilidade do Django: podemos consultar os mesmos dados (Produto),
    # mas exibi-los em um template visualmente diferente (lista_produtos-tabela.html).
    model = Produto
    template_name = "produtos/lista_produtos-tabela.html"
    context_object_name = "produtos"

    # Otimização com JOIN para trazer a categoria junto com o produto.
    queryset = Produto.objects.select_related("categoria")


class ProdutoDetailView(DetailView):
    model = Produto
    template_name = "produtos/produto_detail.html"
    context_object_name = "produto"
    queryset = Produto.objects.select_related("categoria")


class ProdutoCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Produto
    form_class = ProdutoForm
    template_name = "produtos/produto_form.html"
    permission_required = "produtos.add_produto"
    success_url = reverse_lazy("produtos:produtos_listar")
    extra_context = {"page_title": "Adicionar produto", "submit_label": "Criar produto"}


class ProdutoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Produto
    form_class = ProdutoForm
    template_name = "produtos/produto_form.html"
    permission_required = "produtos.change_produto"
    success_url = reverse_lazy("produtos:produtos_listar")
    extra_context = {"page_title": "Editar produto", "submit_label": "Salvar alterações"}


class ProdutoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Produto
    template_name = "produtos/produto_confirm_delete.html"
    context_object_name = "produto"
    permission_required = "produtos.delete_produto"
    success_url = reverse_lazy("produtos:produtos_listar")

    def dispatch(self, request, *args, **kwargs):
        try:
            return super().dispatch(request, *args, **kwargs)
        except ProtectedError:
            context = self.get_context_data(
                delete_error="Este produto não pode ser removido porque está vinculado a pedidos."
            )
            return self.render_to_response(context, status=409)


# ==============================================================================
# VIEW 3: Listagem de Categorias
# ==============================================================================
class CategoriasListarView(LoginRequiredMixin, ListView):
    # Modelo a ser listado
    model = Categoria

    # Template HTML que exibirá as categorias cadastradas
    template_name = "produtos/lista_categorias.html"

    # Variável acessível dentro do HTML ({% for categoria in categorias %})
    context_object_name = "categorias"

    # NOTA DIDÁTICA:
    # Observe que aqui NÃO definimos o atributo 'queryset'.
    # Quando 'queryset' é omitido, o Django executa automaticamente: Categoria.objects.all().
    # Como Categoria não possui relacionamentos diretos que precisamos carregar antecipadamente,
    # o comportamento padrão é suficiente.


# ==============================================================================
# VIEW 4: Listagem de Clientes
# ==============================================================================
class ClientesListarView(LoginRequiredMixin, ListView):
    model = Cliente
    template_name = "produtos/lista_clientes.html"
    context_object_name = "clientes"

    # O modelo Cliente possui uma relação 1-para-1 com o modelo User padrão do Django:
    # usuario = models.OneToOneField(User, ...)
    # O 'select_related("usuario")' faz o JOIN antecipado com a tabela de usuários,
    # permitindo acessar cliente.usuario.username ou cliente.usuario.email no HTML sem queries extras.
    queryset = Cliente.objects.select_related("usuario")


# ==============================================================================
# VIEW 5: Listagem de Pedidos (Consulta Avançada com Múltiplos Relacionamentos)
# ==============================================================================
class PedidosListarView(LoginRequiredMixin, ListView):
    model = Pedido
    template_name = "produtos/lista_pedidos.html"
    context_object_name = "pedidos"

    # OTIMIZAÇÃO AVANÇADA DE BANCO DE DADOS:
    #
    # 1. select_related("cliente__usuario", "endereco_entrega"):
    #    - Usado para relacionamentos de chave única (ForeignKey ou OneToOne).
    #    - Faz um JOIN SQL direto.
    #    - "cliente__usuario": Navega em cadeia! Traz o Cliente E o Usuário daquele cliente em uma tacada só.
    #    - "endereco_entrega": Traz também os dados do endereço de entrega vinculado ao pedido.
    #
    # 2. prefetch_related("itens"):
    #    - Usado para relacionamentos múltiplos (ManyToMany ou o inverso de uma ForeignKey, 1-para-N).
    #    - Como um Pedido possui muitos itens (Pedido -> ItemPedido), o SQL não resolve isso bem com um simples JOIN.
    #    - O Django faz 2 consultas separadas de alta performance e junta tudo em memória Python,
    #      permitindo acessar 'pedido.itens.all()' no HTML sem disparar novas requisições ao banco.
    queryset = (
        Pedido.objects.select_related("cliente__usuario", "endereco_entrega")
        .prefetch_related("itens")
    )