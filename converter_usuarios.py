#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import argparse
import re
from pathlib import Path
from math import ceil

DEFAULT_POSITION = "Systems Administrator"


def separar_nome(email):
    """
    Converte:

        bob.silva@teste.com

    Em:

        Bob, Silva
    """

    local_part = email.split("@")[0]

    partes = [p for p in re.split(r"[._-]+", local_part) if p]

    if not partes:
        return "", ""

    first_name = partes[0].title()
    last_name = " ".join(partes[1:]).title()

    return first_name, last_name


def detectar_email_coluna(header):
    """
    Procura automaticamente uma coluna de e-mail.
    """

    for coluna in header:
        nome = coluna.strip().lower()

        if any(chave in nome for chave in [
            "email",
            "e-mail",
            "mail",
            "smtp",
            "userprincipalname"
        ]):
            return coluna

    return None


def ler_emails(arquivo):
    """
    Aceita:
      - TXT com um email por linha
      - CSV contendo uma coluna de email
    """

    with open(
        arquivo,
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as f:

        linhas = [
            linha.strip()
            for linha in f
            if linha.strip()
        ]

    if not linhas:
        return []

    # Um email por linha
    if "@" in linhas[0]:
        return linhas

    # CSV
    with open(
        arquivo,
        "r",
        encoding="utf-8",
        errors="ignore"
    ) as f:

        amostra = f.read(2048)
        f.seek(0)

        try:
            dialect = csv.Sniffer().sniff(amostra)
            delimitador = dialect.delimiter
        except Exception:
            delimitador = ","

        reader = csv.DictReader(
            f,
            delimiter=delimitador
        )

        coluna_email = detectar_email_coluna(
            reader.fieldnames
        )

        if not coluna_email:
            raise Exception(
                f"Coluna de e-mail não encontrada. "
                f"Colunas disponíveis: {reader.fieldnames}"
            )

        emails = []

        for row in reader:
            email = (
                row.get(coluna_email) or ""
            ).strip()

            if email:
                emails.append(email)

        return emails


def gerar_csv(emails, arquivo_saida):
    """
    Gera um CSV no formato do template.
    """

    with open(
        arquivo_saida,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        writer.writerow([
            "First Name",
            "Last Name",
            "Email",
            "Position"
        ])

        for email in emails:

            first_name, last_name = separar_nome(
                email
            )

            writer.writerow([
                first_name,
                last_name,
                email.lower(),
                DEFAULT_POSITION
            ])


def gerar_csv_split(
    emails,
    arquivo_saida,
    tamanho_lote
):
    """
    Divide os resultados em múltiplos arquivos.
    """

    total = len(emails)

    quantidade_arquivos = ceil(
        total / tamanho_lote
    )

    base = Path(arquivo_saida)

    for indice in range(quantidade_arquivos):

        inicio = indice * tamanho_lote
        fim = inicio + tamanho_lote

        lote = emails[inicio:fim]

        nome_arquivo = (
            f"{base.stem}_{indice + 1}{base.suffix}"
        )

        gerar_csv(
            lote,
            nome_arquivo
        )

        print(
            f"Arquivo gerado: "
            f"{nome_arquivo} "
            f"({len(lote)} registros)"
        )


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Converte lista de usuários "
            "para o template de grupos."
        )
    )

    parser.add_argument(
        "entrada",
        help="Arquivo de entrada TXT ou CSV"
    )

    parser.add_argument(
        "saida",
        help="Arquivo CSV de saída"
    )

    parser.add_argument(
        "--split",
        type=int,
        default=0,
        help=(
            "Quantidade de registros por "
            "arquivo de saída"
        )
    )

    args = parser.parse_args()

    if not Path(args.entrada).exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: "
            f"{args.entrada}"
        )

    emails = ler_emails(
        args.entrada
    )

    if not emails:
        raise Exception(
            "Nenhum e-mail encontrado."
        )

    if args.split > 0:

        gerar_csv_split(
            emails,
            args.saida,
            args.split
        )

        print(
            f"Total processado: "
            f"{len(emails)} usuários"
        )

    else:

        gerar_csv(
            emails,
            args.saida
        )

        print(
            f"Usuários processados: "
            f"{len(emails)}"
        )

        print(
            f"Arquivo gerado: "
            f"{args.saida}"
        )


if __name__ == "__main__":
    main()
