#!/usr/bin/env python3
"""Opção 8 (atribuição de autoria) — extração de informação: nomes de pessoas e de lugares nos excertos.

Uso:
    python extracao.py amostra   # sorteia 100 excertos de desenvolvimento e escreve os ficheiros para anotar à mão
                                 # (anotacao/anotacao_1.csv a anotacao_4.csv; regras em anotacao/LEIA-ME.md)
    python extracao.py avaliar   # compara os dois sistemas com a anotação -> reports/extracao.txt

Dois sistemas de extração, avaliados contra a anotação à mão (precisão, revocação e F1, com intervalos de 95 %):
  1. A regra do corpus: a mesma que troca os nomes por ZZZ na classificação (classificacao.lista_nomes). Um nome é
     uma palavra que aparece com maiúscula a meio da frase pelo menos 2 vezes e quase nunca em minúscula. Não
     distingue pessoas de lugares, por isso é avaliada contra os dois juntos («nomes próprios»). A revocação diz
     quantos nomes escapam ao ZZZ.
  2. O spaCy, modelo pt_core_news_sm (reconhecimento de entidades treinado em notícias em português de hoje):
     PER -> pessoa, LOC -> local; ORG e MISC ficam de fora.

Unidade de avaliação: as palavras com maiúscula dos nomes, num conjunto por excerto. «João da Ega» conta como
«João» e «Ega»; um nome repetido no excerto conta uma vez. Assim anota-se numa folha de cálculo, sem marcar
posições no texto, e os nomes compostos contam palavra a palavra.

Usa só o desenvolvimento e o texto normalizado (text_norm), o mesmo de onde a classificação tira os nomes. Na
avaliação, os sistemas correm sobre o texto guardado no ficheiro de anotação, o mesmo que os anotadores leram.
"""
from __future__ import annotations

import csv
import random
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

import classificacao as cl
import corpus as c

PASTA = c.ROOT / "anotacao"
N_ANOTADORES, POR_AUTOR, TOTAL, DUPLOS = 4, 5, 100, 3  # 3 excertos de cada ficheiro são anotados também por outra pessoa
COLUNAS = ["excerto", "autor", "obra", "dupla", "texto", "pessoas", "locais", "notas"]
NOME = re.compile(r"\b[A-ZÀ-Ý][\w'-]*")  # palavras com maiúscula
# Ficheiros que partiram de uma pré-anotação de assistente, revista depois por um elemento do grupo (LEIA-ME):
# na concordância entre anotadores contam à parte.
PRE_ANOTADOS = {"anotacao_4.csv"}


# --------------------------------------------------------------------------- amostra
def amostra(dev: pd.DataFrame, semente: int = cl.SEMENTE) -> pd.DataFrame:
    """100 excertos de desenvolvimento: 5 de cada autor (95) e mais 5 ao acaso, baralhados."""
    base = dev.groupby("author_key", group_keys=False).sample(POR_AUTOR, random_state=semente)
    resto = dev.drop(base.index).sample(TOTAL - len(base), random_state=semente)
    return pd.concat([base, resto]).sample(frac=1, random_state=semente)


def escrever_ficheiros(a: pd.DataFrame) -> list[Path]:
    """Um ficheiro por anotador (25 excertos), mais 3 do ficheiro seguinte marcados «dupla» (concordância)."""
    PASTA.mkdir(exist_ok=True)
    grupos = np.array_split(np.arange(len(a)), N_ANOTADORES)
    feitos = []
    for k, idx in enumerate(grupos):
        seguinte = grupos[(k + 1) % N_ANOTADORES][:DUPLOS]
        linhas = [(i, "") for i in idx] + [(i, "sim") for i in seguinte]
        f = PASTA / f"anotacao_{k + 1}.csv"
        with open(f, "w", encoding="utf-8-sig", newline="") as fh:  # utf-8-sig: o Excel lê bem os acentos
            w = csv.writer(fh, delimiter=";")
            w.writerow(COLUNAS)
            for i, dupla in linhas:
                r = a.iloc[i]
                w.writerow([r.excerpt_id, r.author, r.work_title, dupla, r.text_norm, "", "", ""])
        feitos.append(f)
    return feitos


# --------------------------------------------------------------------------- avaliação
def palavras(nomes: str) -> set[str]:
    """Os nomes escritos numa célula («João da Ega, Lisboa») -> as palavras com maiúscula ({João, Ega, Lisboa})."""
    if not isinstance(nomes, str) or nomes.strip() in ("", "-"):
        return set()
    return {p for nome in nomes.split(",") for p in NOME.findall(nome) if len(p) > 1}


def ler_anotacao() -> tuple[pd.DataFrame, pd.DataFrame]:
    """A anotação principal (uma por excerto) e a segunda anotação dos excertos «dupla»."""
    fs = sorted(PASTA.glob("anotacao_*.csv"))
    if not fs:
        sys.exit("Falta a anotação: corram primeiro 'python extracao.py amostra' e anotem os ficheiros.")
    df = pd.concat([pd.read_csv(f, sep=";", encoding="utf-8-sig", dtype=str).assign(ficheiro=f.name) for f in fs])
    df["anotado"] = df[["pessoas", "locais"]].notna().any(axis=1)  # «-» quando não há nomes
    principal, dupla = df[df.dupla.fillna("") != "sim"], df[df.dupla.fillna("") == "sim"]
    return principal, dupla


def regra_do_corpus(textos: pd.Series, nomes: set[str]) -> list[set[str]]:
    """Sistema 1: as palavras do excerto que estão na lista de nomes da classificação."""
    return [{p for p in NOME.findall(t) if p in nomes} for t in textos]


def spacy_entidades(textos: pd.Series) -> tuple[list[set[str]], list[set[str]]]:
    """Sistema 2: pessoas (PER) e locais (LOC) do spaCy, palavra a palavra."""
    import spacy
    nlp = spacy.load("pt_core_news_sm", disable=["parser", "lemmatizer"])
    pessoas, locais = [], []
    for doc in nlp.pipe(textos, batch_size=16):
        pessoas.append({p for e in doc.ents if e.label_ == "PER" for p in NOME.findall(e.text) if len(p) > 1})
        locais.append({p for e in doc.ents if e.label_ == "LOC" for p in NOME.findall(e.text) if len(p) > 1})
    return pessoas, locais


def prf(ouro: list[set[str]], sistema: list[set[str]]) -> tuple[float, float, float, int, int, int]:
    """Precisão, revocação e F1 (micro: somando acertos de todos os excertos), e os totais."""
    certos = sum(len(o & s) for o, s in zip(ouro, sistema))
    n_s, n_o = sum(map(len, sistema)), sum(map(len, ouro))
    p = certos / n_s if n_s else 0.0
    r = certos / n_o if n_o else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0), certos, n_s, n_o


def intervalo_f1(ouro: list[set[str]], sistema: list[set[str]], repeticoes: int = 1000) -> tuple[float, float]:
    """Intervalo de 95 % do F1, sorteando excertos com reposição."""
    rng = np.random.default_rng(cl.SEMENTE)
    n = len(ouro)
    f1s = [prf([ouro[i] for i in idx], [sistema[i] for i in idx])[2]
           for idx in (rng.integers(0, n, n) for _ in range(repeticoes))]
    return float(np.percentile(f1s, 2.5)), float(np.percentile(f1s, 97.5))


def linha(nome: str, ouro: list[set[str]], sistema: list[set[str]]) -> str:
    p, r, f, certos, n_s, n_o = prf(ouro, sistema)
    lo, hi = intervalo_f1(ouro, sistema)
    return (f"{nome:<44} precisão {p:.3f}  revocação {r:.3f}  F1 {f:.3f} [{lo:.3f}, {hi:.3f}]  "
            f"(certos {certos}; sistema {n_s}; anotação {n_o})")


def erros(ouro: list[set[str]], sistema: list[set[str]], n: int = 12) -> tuple[str, str]:
    """Os nomes que o sistema mais falha (na anotação, não no sistema) e os que mais inventa."""
    falta = Counter(p for o, s in zip(ouro, sistema) for p in o - s)
    a_mais = Counter(p for o, s in zip(ouro, sistema) for p in s - o)
    return ", ".join(f"{p} {k}" for p, k in falta.most_common(n)), ", ".join(f"{p} {k}" for p, k in a_mais.most_common(n))


def concordancia(dupla: pd.DataFrame, feita: pd.DataFrame) -> list[str]:
    """F1 entre as duas anotações dos excertos anotados duas vezes: todos, só entre pessoas e com pré-anotação.

    Os pares com um ficheiro de PRE_ANOTADOS medem-se à parte: aí compara-se uma pessoa com a pré-anotação
    de assistente revista por outra, e não duas pessoas (anotacao/LEIA-ME.md).
    """
    d = dupla[dupla.anotado].merge(feita, on="excerto", suffixes=("_b", "_a"))
    if d.empty:
        return []
    com_pre = d.ficheiro_a.isin(PRE_ANOTADOS) | d.ficheiro_b.isin(PRE_ANOTADOS)
    linhas = ["Concordância entre anotadores (F1 de uma anotação contra a outra, nos excertos anotados duas "
              "vezes; entre parênteses: palavras em comum / da primeira anotação / da segunda)"]
    for grupo, sel in [("todos", d), ("só entre pessoas", d[~com_pre]),
                       ("pessoa e pré-anotação revista", d[com_pre])]:
        if sel.empty:
            continue
        a = {t: [palavras(x) for x in sel[f"{t}_a"]] for t in ["pessoas", "locais"]}
        b = {t: [palavras(x) for x in sel[f"{t}_b"]] for t in ["pessoas", "locais"]}
        a["nomes"] = [x | y for x, y in zip(a["pessoas"], a["locais"])]
        b["nomes"] = [x | y for x, y in zip(b["pessoas"], b["locais"])]
        partes = []
        for t in ["nomes", "pessoas", "locais"]:
            _, _, f, certos, n_b, n_a = prf(a[t], b[t])
            partes.append(f"{t} {f:.3f} ({certos}/{n_a}/{n_b})")
        pares = ", ".join(sorted({"-".join(sorted([x.split("_")[1][0], y.split("_")[1][0]]))
                                  for x, y in zip(sel.ficheiro_a, sel.ficheiro_b)}))  # anotacao_4.csv -> 4
        n = f"{len(sel)} excerto" + ("s" if len(sel) != 1 else "")
        linhas.append(f"  {grupo} ({n}; ficheiros {pares}): " + "; ".join(partes))
    return linhas


def avaliar() -> int:
    principal, dupla = ler_anotacao()
    por_anotar = int((~principal.anotado).sum())
    feita = principal[principal.anotado]
    if feita.empty:
        sys.exit("Ainda não há excertos anotados (escrever os nomes, ou «-» quando não há nenhum).")
    dev = cl.desenvolvimento(cl.carregar())
    # o texto que os anotadores leram (o do ficheiro), mesmo que o corpus mude depois (ex.: travessões, 30-11)
    textos = feita.set_index("excerto")["texto"]
    ouro_p, ouro_l = [palavras(x) for x in feita.pessoas], [palavras(x) for x in feita.locais]
    ouro_n = [a | b for a, b in zip(ouro_p, ouro_l)]
    regra = regra_do_corpus(textos, cl.lista_nomes(dev.text_norm))  # a lista de nomes da classificação
    sp_p, sp_l = spacy_entidades(textos)
    sp_n = [a | b for a, b in zip(sp_p, sp_l)]

    linhas = [
        "Extração de informação: nomes de pessoas e de lugares (gerado por extracao.py)",
        f"Excertos anotados à mão: {len(feita)} (de desenvolvimento, texto normalizado); por anotar: {por_anotar}.",
        "Unidade: palavras com maiúscula dos nomes, um conjunto por excerto. Intervalos de 95 % sorteando excertos.",
        "A anotação só conta quando revista por uma pessoa: o estado de cada ficheiro está na tabela de "
        "anotacao/LEIA-ME.md (um ficheiro pode ser pré-anotação de assistente, e então estes números são preliminares).",
        "",
        "Nomes próprios (pessoas e lugares juntos)",
        linha("1. Regra do corpus (a que troca nomes por ZZZ)", ouro_n, regra),
        linha("2. spaCy pt_core_news_sm (PER + LOC)", ouro_n, sp_n),
        "",
        "Por tipo (só o spaCy distingue)",
        linha("spaCy, pessoas (PER)", ouro_p, sp_p),
        linha("spaCy, locais (LOC)", ouro_l, sp_l),
        "",
    ]
    for nome, sistema in [("Regra do corpus", regra), ("spaCy", sp_n)]:
        falta, a_mais = erros(ouro_n, sistema)
        linhas += [f"{nome}: nomes da anotação que falham mais: {falta}", f"{nome}: palavras a mais: {a_mais}", ""]
    linhas += concordancia(dupla, feita)
    texto = "\n".join(linhas) + "\n"
    (c.REPORTS / "extracao.txt").write_text(texto, encoding="utf-8", newline="\n")
    print(texto)
    return 0


def main() -> int:
    passo = sys.argv[1] if len(sys.argv) > 1 else ""
    if passo == "amostra":
        existentes = sorted(PASTA.glob("anotacao_*.csv"))
        if existentes and "--refazer" not in sys.argv:
            sys.exit(f"Já existem ficheiros de anotação ({', '.join(f.name for f in existentes)}); "
                     "não os reescrevo (usar --refazer para começar de novo e perder a anotação).")
        a = amostra(cl.desenvolvimento(cl.carregar()))
        for f in escrever_ficheiros(a):
            print("escrito:", f)
        print(f"{len(a)} excertos de {a.author_key.nunique()} autores; {DUPLOS} de cada ficheiro repetidos no anterior.")
        return 0
    if passo == "avaliar":
        return avaliar()
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
