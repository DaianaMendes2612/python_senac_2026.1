import json
import os
import sys
from pathlib import Path
import django

# Localiza a raiz do projeto (livraria_project/) a partir de _script/
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from loja.models import Categoria  # noqa: E402

ARQUIVO_DADOS = BASE_DIR / "_dados_iniciais" / "categorias.json"


def importar_categorias():
    if not ARQUIVO_DADOS.exists():
        raise FileNotFoundError(f"Arquivo de dados não encontrado: {ARQUIVO_DADOS}")

    with ARQUIVO_DADOS.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    criadas = 0
    existentes = 0

    for item in dados:
        nome = item["nome"].strip()
        descricao = item.get("descricao", "").strip()

        _, created = Categoria.objects.get_or_create(
            nome=nome,
            defaults={"descricao": descricao},
        )
        if created:
            criadas += 1
        else:
            existentes += 1

    print(f"Concluído. Novas categorias: {criadas} | Já existentes: {existentes}")


if __name__ == "__main__":
    importar_categorias()