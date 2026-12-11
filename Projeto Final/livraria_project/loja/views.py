from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import ListView
from .carrinho import Carrinho
from .forms import ClienteForm
from .models import Categoria, Livro
from .forms import CategoriaForm
from .forms import LivroForm


class LivroListView(ListView):
    model = Livro
    template_name = "loja/catalogo.html"
    context_object_name = "livros"

    def get_queryset(self):
        self.categoria_atual = None
        self.busca = self.request.GET.get("q", "").strip()

        queryset = Livro.objects.filter(ativo=True).select_related("categoria")

        categoria_id = self.kwargs.get("categoria_id")
        if categoria_id:
            self.categoria_atual = get_object_or_404(Categoria, pk=categoria_id)
            queryset = queryset.filter(categoria=self.categoria_atual)

        if self.busca:
            queryset = queryset.filter(
                Q(titulo__icontains=self.busca) | Q(autor__icontains=self.busca)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categorias"] = Categoria.objects.all()
        context["categoria_atual"] = getattr(self, "categoria_atual", None)
        context["busca"] = getattr(self, "busca", "")
        context["carrinho"] = Carrinho(self.request)
        return context


def detalhe_livro(request, livro_id):
    livro = get_object_or_404(
        Livro.objects.select_related("categoria"),
        pk=livro_id,
        ativo=True,
    )
    livros_relacionados = (
        Livro.objects.filter(categoria=livro.categoria, ativo=True)
        .exclude(pk=livro.pk)[:4]
    )
    contexto = {
        "livro": livro,
        "livros_relacionados": livros_relacionados,
        "carrinho": Carrinho(request),
    }
    return render(request, "loja/detalhe_livro.html", contexto)


def cadastrar_cliente(request):
    if request.method == "POST":
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            messages.success(
                request,
                f"Cadastro concluído para {cliente.nome_completo}!",
            )
            return redirect("loja:catalogo")
    else:
        form = ClienteForm()

    return render(
        request,
        "loja/cadastro_cliente.html",
        {"form": form, "carrinho": Carrinho(request)},
    )


def detalhe_carrinho(request):
    carrinho = Carrinho(request)
    return render(request, "loja/carrinho.html", {"carrinho": carrinho})


@require_POST
def adicionar_ao_carrinho(request, livro_id):
    livro = get_object_or_404(Livro, pk=livro_id, ativo=True)
    carrinho = Carrinho(request)

    try:
        quantidade = int(request.POST.get("quantidade", 1))
    except (TypeError, ValueError):
        quantidade = 1

    if livro.estoque < 1:
        messages.error(request, f"'{livro.titulo}' está sem estoque no momento.")
        return redirect("loja:detalhe_livro", livro_id=livro.pk)

    carrinho.adicionar(livro, quantidade=quantidade, substituir=False)
    messages.success(request, f"'{livro.titulo}' adicionado ao carrinho.")

    destino = request.POST.get("destino")
    if destino == "carrinho":
        return redirect("loja:detalhe_carrinho")
    return redirect("loja:detalhe_livro", livro_id=livro.pk)


@require_POST
def atualizar_quantidade_carrinho(request, livro_id):
    livro = get_object_or_404(Livro, pk=livro_id, ativo=True)
    carrinho = Carrinho(request)

    try:
        quantidade = int(request.POST.get("quantidade", 1))
    except (TypeError, ValueError):
        quantidade = 1

    carrinho.adicionar(livro, quantidade=quantidade, substituir=True)
    messages.success(request, f"Quantidade atualizada para '{livro.titulo}'.")
    return redirect("loja:detalhe_carrinho")


@require_POST
def remover_do_carrinho(request, livro_id):
    livro = get_object_or_404(Livro, pk=livro_id)
    carrinho = Carrinho(request)
    carrinho.remover(livro)
    messages.info(request, f"'{livro.titulo}' removido do carrinho.")
    return redirect("loja:detalhe_carrinho")

def categoria_lista(request):
    categorias = Categoria.objects.order_by("nome")
    return render(request, "loja/categoria_lista.html", {"categorias": categorias})


def categoria_criar(request):
    if request.method == "POST":
        form = CategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.save()
            messages.success(request, f'Categoria "{categoria.nome}" cadastrada com sucesso.')
            return redirect("loja:categoria_lista")
    else:
        form = CategoriaForm()

    return render(
        request,
        "loja/categoria_form.html",
        {"form": form, "titulo_pagina": "Nova Categoria", "botao_texto": "Salvar categoria"},
    )


def categoria_editar(request, categoria_id):
    categoria = get_object_or_404(Categoria, pk=categoria_id)
    if request.method == "POST":
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, f'Categoria "{categoria.nome}" atualizada com sucesso.')
            return redirect("loja:categoria_lista")
    else:
        form = CategoriaForm(instance=categoria)

    return render(
        request,
        "loja/categoria_form.html",
        {"form": form, "titulo_pagina": "Editar Categoria", "botao_texto": "Atualizar categoria"},
    )


def categoria_excluir(request, categoria_id):
    categoria = get_object_or_404(Categoria, pk=categoria_id)
    if request.method == "POST":
        nome = categoria.nome
        categoria.delete()
        messages.success(request, f'Categoria "{nome}" excluída.')
        return redirect("loja:categoria_lista")

    return render(request, "loja/categoria_confirmar_exclusao.html", {"categoria": categoria})

def livro_lista(request):
    livros = Livro.objects.select_related("categoria").order_by("titulo")
    return render(request, "loja/livro_lista.html", {"livros": livros})


def livro_criar(request):
    if request.method == "POST":
        form = LivroForm(request.POST, request.FILES)
        if form.is_valid():
            livro = form.save()
            messages.success(request, f'Livro "{livro.titulo}" cadastrado com sucesso.')
            return redirect("loja:livro_lista")
    else:
        form = LivroForm(initial={"ativo": True, "estoque": 5})

    return render(
        request,
        "loja/livro_form.html",
        {"form": form, "titulo_pagina": "Novo Livro", "botao_texto": "Salvar livro"},
    )


def livro_editar(request, livro_id):
    livro = get_object_or_404(Livro, pk=livro_id)
    if request.method == "POST":
        form = LivroForm(request.POST, request.FILES, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, f'Livro "{livro.titulo}" atualizado com sucesso.')
            return redirect("loja:livro_lista")
    else:
        form = LivroForm(instance=livro)

    return render(
        request,
        "loja/livro_form.html",
        {"form": form, "titulo_pagina": "Editar Livro", "botao_texto": "Atualizar livro"},
    )


def livro_excluir(request, livro_id):
    livro = get_object_or_404(Livro, pk=livro_id)
    if request.method == "POST":
        titulo = livro.titulo
        livro.delete()
        messages.success(request, f'Livro "{titulo}" excluído.')
        return redirect("loja:livro_lista")

    return render(request, "loja/livro_confirmar_exclusao.html", {"livro": livro})