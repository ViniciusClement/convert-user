#!/usr/bin/env python3
"""
Converte um arquivo de entrada contendo apenas e-mails (um por linha,
ou uma coluna de CSV) em um CSV de saída no formato:

First Name,Last Name,Email,Position

O First Name e o Last Name são extraídos da parte do e-mail antes do
"@", dividindo por ".", "_" ou "-".

Exemplo:
    entrada: bob.silva@teste.com
    saida:   bob,silva,bob.silva@teste.com,

O campo Position sempre fica vazio.

Uso:
    python converter_usuarios.py entrada.csv saida.csv [--debug]
"""

import argparse
import csv
import os
import re
import sys


def separar_nome_do_email(email: str):
    """Extrai (FirstName, LastName) da parte local do e-mail (antes do @)."""
    email = email.strip()
    parte_local = email.split("@")[0] if "@" in email else email

    partes = [p for p in re.split(r"[._-]+", parte_local) if p]

    if len(partes) == 0:
        return "", ""
    elif len(partes) == 1:
        return partes[0], ""
    else:
        first = partes[0]
        last = " ".join(partes[1:])
        return first, last


def detectar_encoding(caminho_arquivo: str) -> str:
    """Tenta descobrir o encoding do arquivo testando os mais comuns.
    Se nenhum bater perfeitamente, cai para latin-1 (nunca falha,
    pois mapeia todos os 256 valores de byte)."""
    with open(caminho_arquivo, "rb") as f:
        raw = f.read()

    # Detecta BOM (comum em exports do PowerShell / Exchange)
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        return "utf-16"
    if raw.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"

    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            raw.decode(enc)
            return enc
        except UnicodeDecodeError:
            continue

    return "latin-1"  # fallback final, nunca deveria chegar aqui


def detectar_delimitador(caminho_arquivo: str, encoding: str) -> str:
    """Detecta se o arquivo usa TAB ou vírgula como separador."""
    with open(caminho_arquivo, "r", encoding=encoding) as f:
        primeira_linha = f.readline()
    return "\t" if "\t" in primeira_linha else ","


def normalizar(texto: str) -> str:
    """Remove BOM, espaços, aspas e deixa em minúsculo para comparação."""
    if texto is None:
        return ""
    return texto.replace("\ufeff", "").strip().strip('"').strip().lower()


def parece_email(texto: str) -> bool:
    return "@" in texto and "." in texto.split("@")[-1]


def extrair_emails(caminho_arquivo: str, encoding: str, delimitador: str, debug: bool = False):
    """Extrai a lista de e-mails do arquivo, funcionando tanto para:
    - arquivo texto puro com um e-mail por linha
    - CSV/TSV com cabeçalho, onde uma das colunas contém e-mails
    """
    with open(caminho_arquivo, "r", newline="", encoding=encoding) as f:
        conteudo = f.read()

    linhas = [l for l in conteudo.splitlines() if l.strip()]
    if not linhas:
        return []

    primeira_linha = linhas[0]

    # Caso 1: primeira linha já parece um e-mail -> não tem cabeçalho,
    # o arquivo é só uma lista de e-mails (um por linha)
    if parece_email(primeira_linha):
        emails = [l.strip().strip('"') for l in linhas]
        if debug:
            print(f"[debug] Detectado arquivo sem cabeçalho (lista simples de e-mails).")
        return emails

    # Caso 2: tem cabeçalho -> procura a coluna que contém e-mails
    leitor = csv.DictReader(linhas, delimiter=delimitador)
    print(f"Colunas encontradas no arquivo: {leitor.fieldnames}")

    col_email = None
    for nome in leitor.fieldnames:
        if any(p in normalizar(nome) for p in ["email", "e-mail", "smtp", "mail"]):
            col_email = nome
            break

    if col_email is None:
        # Nenhuma coluna com nome óbvio: usa a primeira coluna que tiver "@" nos valores
        primeira_linha_dados = list(csv.DictReader(linhas, delimiter=delimitador))[0]
        for nome, valor in primeira_linha_dados.items():
            if valor and "@" in valor:
                col_email = nome
                break

    if col_email is None:
        print("\nERRO: não foi possível identificar a coluna de e-mail.")
        print(f"Colunas disponíveis: {leitor.fieldnames}")
        sys.exit(1)

    print(f"Coluna usada para email: {col_email!r}")

    emails = []
    for linha in leitor:
        valor = (linha.get(col_email) or "").strip().strip('"')
        if valor:
            emails.append(valor)

    return emails


def dividir_em_partes(lista, n_partes):
    """Divide uma lista em n_partes de tamanho igual ou o mais próximo
    possível (as primeiras partes recebem 1 item a mais quando a divisão
    não é exata)."""
    total = len(lista)
    tamanho_base = total // n_partes
    resto = total % n_partes

    partes = []
    inicio = 0
    for i in range(n_partes):
        tamanho = tamanho_base + (1 if i < resto else 0)
        partes.append(lista[inicio:inicio + tamanho])
        inicio += tamanho
    return partes


def escrever_csv(caminho, linhas):
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["First Name", "Last Name", "Email", "Position"])
        escritor.writerows(linhas)


def main(arquivo_entrada: str, arquivo_saida: str, debug: bool = False, n_partes: int = 1):
    encoding = detectar_encoding(arquivo_entrada)
    delimitador = detectar_delimitador(arquivo_entrada, encoding)
    print(f"Encoding detectado: {encoding} | Delimitador: {'TAB' if delimitador == chr(9) else 'vírgula'}")

    emails = extrair_emails(arquivo_entrada, encoding, delimitador, debug=debug)

    if debug:
        for e in emails[:5]:
            print(f"[debug] email lido: {e!r}")

    linhas_saida = []
    for email in emails:
        first, last = separar_nome_do_email(email)
        linhas_saida.append([first, last, email, ""])

    print(f"\nTotal de e-mails lidos: {len(emails)}")

    if n_partes <= 1:
        escrever_csv(arquivo_saida, linhas_saida)
        print(f"Arquivo gerado com sucesso: {arquivo_saida}")
        print(f"Total de linhas escritas no output: {len(linhas_saida)}")
    else:
        base, ext = os.path.splitext(arquivo_saida)
        ext = ext or ".csv"
        partes = dividir_em_partes(linhas_saida, n_partes)

        for i, parte in enumerate(partes, start=1):
            caminho_parte = f"{base}_{i}{ext}"
            escrever_csv(caminho_parte, parte)
            print(f"Arquivo gerado: {caminho_parte} ({len(parte)} linhas)")

        print(f"\nTotal de e-mails distribuídos em {n_partes} arquivos: {len(linhas_saida)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Converte um arquivo de e-mails em CSV no formato First Name,Last Name,Email,Position"
    )
    parser.add_argument("arquivo_entrada", help="Caminho do arquivo de entrada (lista de e-mails ou CSV)")
    parser.add_argument("arquivo_saida", help="Caminho do arquivo de saída (.csv)")
    parser.add_argument("--debug", action="store_true", help="Mostra informações de depuração")
    parser.add_argument(
        "--split", type=int, default=1, metavar="N",
        help="Divide o output em N arquivos de tamanho igual/similar (ex: --split 4)"
    )

    args = parser.parse_args()
    main(args.arquivo_entrada, args.arquivo_saida, debug=args.debug, n_partes=args.split)
