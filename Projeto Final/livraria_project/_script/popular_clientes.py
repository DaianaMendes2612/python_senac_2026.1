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

from loja.models import Cliente  # noqa: E402

ARQUIVO_DADOS = BASE_DIR / "_dados_iniciais" / "clientes.json"


def importar_clientes():
    if not ARQUIVO_DADOS.exists():
        raise FileNotFoundError(f"Ficheiro de dados não encontrado: {ARQUIVO_DADOS}")

    with ARQUIVO_DADOS.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    criados = 0
    existentes = 0

    for item in dados:
        email = item.get("email", "").strip().lower()
        if not email:
            print("Aviso: registo ignorado por não ter e-mail.")
            continue

        _, created = Cliente.objects.get_or_create(
            email__iexact=email,
            defaults={
                "nome_completo": item.get("nome_completo", "").strip(),
                "email": email,
                "telefone": item.get("telefone", "").strip(),
                "cep": item.get("cep", "").strip(),
                "endereco": item.get("endereco", "").strip(),
                "numero": item.get("numero", "").strip(),
                "complemento": item.get("complemento", "").strip(),
                "bairro": item.get("bairro", "").strip(),
                "cidade": item.get("cidade", "").strip(),
                "estado": item.get("estado", "").strip().upper()[:2],
            },
        )

        if created:
            criados += 1
        else:
            existentes += 1

    print(f"Concluído. Novos clientes: {criados} | Já existentes: {existentes}")


if __name__ == "__main__":
    importar_clientes()