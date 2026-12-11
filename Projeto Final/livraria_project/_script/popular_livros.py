import io
import json
import os
import sys
import textwrap
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import django
from django.core.files.base import ContentFile
from django.utils.text import slugify
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from loja.models import Categoria, Livro  # noqa: E402

ARQUIVO_DADOS = BASE_DIR / "_dados_iniciais" / "livros.json"


def _hex_para_rgb(hex_cor: str) -> tuple[int, int, int]:
    limpa = hex_cor.lstrip("#")
    if len(limpa) != 6:
        return (30, 41, 59)
    return tuple(int(limpa[i : i + 2], 16) for i in (0, 2, 4))


def _ajustar_brilho(rgb: tuple[int, int, int], fator: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(canal * fator))) for canal in rgb)


def _carregar_fonte(tamanho: int, negrito: bool = False) -> ImageFont.ImageFont:
    candidatos = (
        [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
            r"C:\Windows\Fonts\calibrib.ttf",
        ]
        if negrito
        else [
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
        ]
    )
    for caminho in candidatos:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, size=tamanho)
    return ImageFont.load_default(size=tamanho)


def baixar_capa_open_library(isbn: str, titulo: str) -> ContentFile | None:
    isbn_limpo = "".join(ch for ch in isbn if ch.isdigit())
    if not isbn_limpo:
        return None

    url = f"https://covers.openlibrary.org/b/isbn/{isbn_limpo}-L.jpg?default=false"
    req = Request(url, headers={"User-Agent": "LivrariaDjango/1.0"})

    try:
        with urlopen(req, timeout=12) as resposta:
            conteudo = resposta.read()
            if len(conteudo) < 2000:
                return None
            return ContentFile(conteudo, name=f"capas_livros/{slugify(titulo)}.jpg")
    except (HTTPError, URLError, TimeoutError):
        return None


def gerar_imagem_capa(
    titulo: str,
    autor: str,
    cor_hex: str,
    categoria_nome: str = "",
) -> ContentFile:
    largura, altura = 400, 600
    cor_base = _hex_para_rgb(cor_hex)
    cor_topo = _ajustar_brilho(cor_base, 1.15)
    cor_baixo = _ajustar_brilho(cor_base, 0.58)

    imagem = Image.new("RGB", (largura, altura), color=cor_base)
    draw = ImageDraw.Draw(imagem)

    for y in range(altura):
        proporcao = y / (altura - 1)
        r = int(cor_topo[0] + (cor_baixo[0] - cor_topo[0]) * proporcao)
        g = int(cor_topo[1] + (cor_baixo[1] - cor_topo[1]) * proporcao)
        b = int(cor_topo[2] + (cor_baixo[2] - cor_topo[2]) * proporcao)
        draw.line([(0, y), (largura, y)], fill=(r, g, b))

    largura_lombada = 28
    draw.rectangle(
        [(0, 0), (largura_lombada, altura)],
        fill=_ajustar_brilho(cor_base, 0.42),
    )
    draw.line(
        [(largura_lombada, 0), (largura_lombada, altura)],
        fill=(255, 255, 255),
        width=1,
    )

    area_esq = largura_lombada + 18
    area_dir = largura - 22
    centro_x = (area_esq + area_dir) // 2
    draw.rectangle(
        [(area_esq, 24), (area_dir, altura - 24)],
        outline=(226, 232, 240),
        width=1,
    )

    fonte_cat = _carregar_fonte(13, negrito=True)
    fonte_titulo = _carregar_fonte(28, negrito=True)
    fonte_autor = _carregar_fonte(17, negrito=False)

    if categoria_nome:
        texto_cat = categoria_nome.upper()[:28]
        bbox_cat = draw.textbbox((0, 0), texto_cat, font=fonte_cat)
        w_cat = bbox_cat[2] - bbox_cat[0]
        draw.text(
            (centro_x - w_cat // 2, 54),
            texto_cat,
            fill=(226, 232, 240),
            font=fonte_cat,
        )

    linhas_titulo = textwrap.wrap(titulo, width=16)[:5]
    altura_linha_titulo = 36
    bloco_titulo_h = len(linhas_titulo) * altura_linha_titulo
    y_atual = (altura // 2) - (bloco_titulo_h // 2) - 20

    for linha in linhas_titulo:
        bbox = draw.textbbox((0, 0), linha, font=fonte_titulo)
        w_linha = bbox[2] - bbox[0]
        draw.text(
            (centro_x - w_linha // 2, y_atual),
            linha,
            fill=(255, 255, 255),
            font=fonte_titulo,
        )
        y_atual += altura_linha_titulo

    y_linha = altura - 125
    draw.line(
        [(centro_x - 55, y_linha), (centro_x + 55, y_linha)],
        fill=(203, 213, 225),
        width=2,
    )

    linhas_autor = textwrap.wrap(autor, width=24)[:2]
    y_autor = y_linha + 18
    for linha in linhas_autor:
        bbox_a = draw.textbbox((0, 0), linha, font=fonte_autor)
        w_autor = bbox_a[2] - bbox_a[0]
        draw.text(
            (centro_x - w_autor // 2, y_autor),
            linha,
            fill=(241, 245, 249),
            font=fonte_autor,
        )
        y_autor += 24

    buffer = io.BytesIO()
    imagem.save(buffer, format="JPEG", quality=92)
    return ContentFile(buffer.getvalue(), name=f"capas_livros/{slugify(titulo)}.jpg")


def obter_capa_livro(
    titulo: str,
    autor: str,
    isbn: str,
    cor_hex: str,
    categoria_nome: str,
) -> ContentFile:
    capa_real = baixar_capa_open_library(isbn, titulo)
    if capa_real:
        print(f"  [Open Library] Capa encontrada para: {titulo}")
        return capa_real

    print(f"  [Fallback Pillow] Capa gerada para: {titulo}")
    return gerar_imagem_capa(titulo, autor, cor_hex, categoria_nome)


def importar_livros():
    if not ARQUIVO_DADOS.exists():
        raise FileNotFoundError(f"Arquivo de dados não encontrado: {ARQUIVO_DADOS}")

    with ARQUIVO_DADOS.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    criados = 0
    existentes = 0

    for item in dados:
        nome_categoria = item["categoria"].strip()
        categoria, _ = Categoria.objects.get_or_create(nome=nome_categoria)

        titulo = item["titulo"].strip()
        autor = item["autor"].strip()
        isbn = item.get("isbn", "").strip()
        cor_capa = item.get("cor_capa", "#1e3a8a")

        livro = Livro.objects.filter(titulo__iexact=titulo).first()
        if not livro and isbn:
            livro = Livro.objects.filter(isbn=isbn).first()

        if livro:
            created = False
        else:
            livro = Livro.objects.create(
                titulo=titulo,
                categoria=categoria,
                autor=autor,
                isbn=isbn,
                sinopse=item.get("sinopse", "").strip(),
                preco=Decimal(str(item.get("preco", "0.00"))),
                estoque=int(item.get("estoque", 5)),
                ativo=True,
            )
            created = True

        arquivo_capa = obter_capa_livro(titulo, autor, isbn, cor_capa, nome_categoria)
        livro.capa.save(arquivo_capa.name, arquivo_capa, save=True)

        if created:
            criados += 1
        else:
            existentes += 1

    print(f"Concluído. Novos livros: {criados} | Já existentes: {existentes}")


if __name__ == "__main__":
    importar_livros()