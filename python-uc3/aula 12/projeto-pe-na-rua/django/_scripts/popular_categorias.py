import json
import os
import sys
from pathlib import Path

import django
from django.db import transaction

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.produtos.models import Categoria


def carregar_dados_json(caminho_arquivo: Path) -> list[dict]:
    if not caminho_arquivo.exists():
        raise FileNotFoundError(f"Arquivo de dados não encontrado: {caminho_arquivo}")

    with caminho_arquivo.open("r", encoding="utf-8-sig") as arquivo:
        return json.load(arquivo)


def popular_categorias() -> None:
    caminho_dados = BASE_DIR / "_dados" / "categorias.json"
    categorias_data = carregar_dados_json(caminho_dados)

    criadas = 0
    atualizadas = 0

    with transaction.atomic():
        for item in categorias_data:
            nome = item["nome"].strip()
            descricao = item.get("descricao", "").strip()

            _, created = Categoria.objects.update_or_create(
                nome=nome,
                defaults={"descricao": descricao},
            )

            if created:
                criadas += 1
            else:
                atualizadas += 1

    print(
        f"Processo concluído! "
        f"Criadas: {criadas} | Atualizadas: {atualizadas} | Total no banco: {Categoria.objects.count()}"
    )


if __name__ == "__main__":
    popular_categorias()