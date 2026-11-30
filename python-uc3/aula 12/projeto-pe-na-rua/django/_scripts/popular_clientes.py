from datetime import date
import json
import os
import sys
from pathlib import Path

import django
from django.contrib.auth import get_user_model
from django.db import transaction

# 1. Configura o caminho raiz do projeto (um nível acima da pasta _scripts)
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

# 2. Define o módulo de configurações do projeto Django ("config") e inicializa
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

# 3. Importa os models somente após o django.setup()
from apps.produtos.models import Cliente  # noqa: E402

User = get_user_model()
SENHA_PADRAO = "Senha@123"


def carregar_dados_json(caminho_arquivo: Path) -> list[dict]:
    """Lê e valida o arquivo JSON contendo os dados dos clientes."""
    if not caminho_arquivo.exists():
        raise FileNotFoundError(f"Arquivo de dados não encontrado: {caminho_arquivo}")

    with caminho_arquivo.open("r", encoding="utf-8-sig") as arquivo:
        return json.load(arquivo)


def popular_clientes() -> None:
    """Cria ou atualiza os usuários e perfis de Cliente no SQLite de forma atômica."""
    caminho_dados = BASE_DIR / "_dados" / "clientes.json"
    clientes_data = carregar_dados_json(caminho_dados)

    criados = 0
    atualizados = 0

    with transaction.atomic():
        for item in clientes_data:
            username = item["username"].strip()

            # Cria ou atualiza o User vinculado
            usuario, user_created = User.objects.update_or_create(
                username=username,
                defaults={
                    "email": item["email"].strip(),
                    "first_name": item["first_name"].strip(),
                    "last_name": item["last_name"].strip(),
                    "is_active": True,
                },
            )

            if user_created:
                usuario.set_password(SENHA_PADRAO)
                usuario.save(update_fields=["password"])

            data_nasc_str = item.get("data_nascimento")
            data_nascimento = date.fromisoformat(data_nasc_str) if data_nasc_str else None

            # Cria ou atualiza o Cliente associado ao User (respeitando unique=True no CPF)
            _, cliente_created = Cliente.objects.update_or_create(
                usuario=usuario,
                defaults={
                    "telefone": item.get("telefone"),
                    "sexo": item.get("sexo", Cliente.Sexo.NAO_INFORMADO),
                    "nome_social": item.get("nome_social"),
                    "data_nascimento": data_nascimento,
                    "cpf": item["cpf"].strip(),
                },
            )

            if cliente_created:
                criados += 1
            else:
                atualizados += 1

    print(
        f"Processo concluído! "
        f"Clientes criados: {criados} | Atualizados: {atualizados} | "
        f"Total no banco: {Cliente.objects.count()} (senha padrão: {SENHA_PADRAO})"
    )


if __name__ == "__main__":
    popular_clientes()