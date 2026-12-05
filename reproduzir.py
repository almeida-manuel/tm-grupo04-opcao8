"""Reproduz a tabela principal do artigo (Tabela «Teste final») com um único comando.

    pip install -r requirements.lock
    python reproduzir.py

Corre, por esta ordem, os mesmos comandos que o grupo usou:
  1. python corpus.py all          descarrega as 123 obras, limpa, normaliza e corta em excertos
                                   (cerca de 1 hora: o Wikisource é lento; as obras ficam em data/raw/);
  2. python classificacao.py teste treina os três modelos aprovados com o desenvolvimento e avalia-os
                                   nas 19 obras de teste (os vetores do BERTimbau que faltarem são
                                   calculados aqui: cerca de 4 horas na CPU, 15 minutos numa GPU);
  3. python tabelas_teste.py       escreve reports/tabela_teste.tex, a tabela que entra no artigo.

No fim, diz se a tabela gerada é igual à que veio no repositório (a que está no artigo). As sementes
estão fixadas no código; as versões, no requirements.lock.

Para o grupo: o teste final foi corrido uma única vez, a 05-12-2026, e não se usa para escolher nada.
Este script é para um leitor externo confirmar os números, não para voltar a decidir com o teste.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PASSOS = [
    [sys.executable, "corpus.py", "all"],
    [sys.executable, "classificacao.py", "teste"],
    [sys.executable, "tabelas_teste.py"],
]
TABELA = Path("reports/tabela_teste.tex")


def main() -> int:
    antes = TABELA.read_text(encoding="utf-8") if TABELA.exists() else None
    for comando in PASSOS:
        print(f"\n>>> {' '.join(comando[1:])}", flush=True)
        if subprocess.run(comando).returncode != 0:
            print(f"Parou em «{' '.join(comando[1:])}».")
            return 1
    if antes is None:
        print(f"\n{TABELA} não vinha no repositório: comparar à mão com a Tabela «Teste final» do artigo.")
    elif TABELA.read_text(encoding="utf-8") == antes:
        print(f"\n{TABELA} ficou igual à do artigo: resultados reproduzidos.")
    else:
        print(f"\n{TABELA} mudou: os números não são os do artigo (ver as versões no requirements.lock).")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
