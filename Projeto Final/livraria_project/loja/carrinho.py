from decimal import Decimal
from .models import Livro

CARRINHO_SESSION_KEY = "carrinho_livraria"


class Carrinho:
    def __init__(self, request):
        self.session = request.session
        carrinho = self.session.get(CARRINHO_SESSION_KEY)
        if not carrinho:
            carrinho = self.session[CARRINHO_SESSION_KEY] = {}
        self.carrinho = carrinho

    def adicionar(self, livro, quantidade=1, substituir=False):
        livro_id = str(livro.id)
        quantidade = int(quantidade)

        if quantidade < 1:
            self.remover(livro)
            return

        qtd_atual = self.carrinho[livro_id]["quantidade"] if livro_id in self.carrinho else 0
        nova_qtd = quantidade if substituir else qtd_atual + quantidade
        nova_qtd = min(nova_qtd, livro.estoque)

        if nova_qtd <= 0:
            self.remover(livro)
            return

        self.carrinho[livro_id] = {
            "quantidade": nova_qtd,
            "preco_unitario": str(livro.preco),
        }
        self.salvar()

    def remover(self, livro):
        livro_id = str(livro.id)
        if livro_id in self.carrinho:
            del self.carrinho[livro_id]
            self.salvar()

    def limpar(self):
        self.session[CARRINHO_SESSION_KEY] = {}
        self.session.modified = True

    def salvar(self):
        self.session[CARRINHO_SESSION_KEY] = self.carrinho
        self.session.modified = True

    def __iter__(self):
        livro_ids = [int(chave) for chave in self.carrinho.keys()]
        livros_map = {
            livro.id: livro
            for livro in Livro.objects.filter(id__in=livro_ids, ativo=True).select_related("categoria")
        }

        for livro_id_str, dados in list(self.carrinho.items()):
            livro = livros_map.get(int(livro_id_str))
            if not livro:
                continue

            preco = Decimal(dados["preco_unitario"])
            quantidade = min(int(dados["quantidade"]), livro.estoque)
            if quantidade <= 0:
                continue

            yield {
                "livro": livro,
                "quantidade": quantidade,
                "preco_unitario": preco,
                "subtotal": preco * quantidade,
            }

    def __len__(self):
        return sum(item["quantidade"] for item in self)

    def get_total(self):
        return sum((item["subtotal"] for item in self), Decimal("0.00"))