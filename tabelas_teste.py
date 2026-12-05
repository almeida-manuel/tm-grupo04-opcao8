#!/usr/bin/env python3
"""Tabelas e figura do teste final para o artigo, a partir das previsões já guardadas.

    python tabelas_teste.py   # lê reports/previsoes_teste.csv -> reports/tabela_teste.tex,
                              # reports/tabela_teste_autores.tex e reports/figuras/matriz_confusao_teste.png

Não volta a treinar nem a prever: usa as previsões que `python classificacao.py teste` gravou na única
avaliação final. Os números (exatidão, F1-macro, F1 de cada autor e os intervalos de 95 %) são calculados com
as mesmas funções e a mesma semente do classificacao.py, por isso coincidem com reports/classificacao_teste.txt.
Escrito com o Claude Code a 05-12-2026, depois do teste; a rever pelo grupo.
"""
from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")  # grava as figuras sem abrir janelas
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

import classificacao as cl  # noqa: E402

SAIDA = cl.RELATORIOS
PREVISOES = SAIDA / "previsoes_teste.csv"
FIGURAS = SAIDA / "figuras"
AUTORES_CSV = SAIDA / "tabela_autores.csv"
# rótulos curtos para os eixos da matriz (os nomes completos vêm do corpus.yaml)
CURTO = {"eca": "Eça", "camilo": "Camilo", "dinis": "Júlio Dinis", "herculano": "Herculano", "fialho": "Fialho",
         "pimentel": "Pimentel", "chagas": "Chagas", "osorio": "Osório", "teixeira": "Teixeira",
         "machado": "Machado", "alencar": "Alencar", "julia": "Júlia Lopes", "aluisio": "Aluísio",
         "macedo": "Macedo", "bernardo": "Bernardo", "lima": "Lima Barreto", "tavora": "Távora",
         "coelho": "Coelho Neto", "caminha": "Caminha"}
MODELOS = [("previsto", "Caracteres, SVM $C=1$ (principal)"),
           ("previsto SVM linear (embeddings, 0.01)", "BERTimbau, SVM $C=0{,}01$"),
           ("previsto SVM linear (palavras funcionais, 1)", "Palavras funcionais, SVM $C=1$")]


def v(x: float) -> str:
    """0.853 -> 0,853 (vírgula decimal, como no resto do artigo)."""
    return f"{x:.3f}".replace(".", ",")


def com_ic(valor: float, baixo: float, alto: float) -> str:
    return f"{v(valor)} [{v(baixo)}; {v(alto)}]"


def autores_do_corpus() -> pd.DataFrame:
    """Chave, nome e país de cada autor, pela ordem do corpus.yaml."""
    corpus = yaml.safe_load(cl.CORPUS.read_text(encoding="utf-8"))
    return pd.DataFrame([{"chave": a["key"], "nome": a["name"], "pais": a["country"]} for a in corpus["authors"]])


def mais_frequente_no_desenvolvimento(autores: pd.DataFrame) -> str:
    """O autor que a baseline prevê sempre: o que tem mais excertos de desenvolvimento (tabela_autores.csv)."""
    t = pd.read_csv(AUTORES_CSV).merge(autores, left_on="autor", right_on="nome")
    return t.loc[t["excertos_dev"].idxmax(), "chave"]


def resumo(prev: pd.DataFrame, coluna: str, chaves: list[str]) -> dict:
    """Exatidão e F1-macro com intervalo, F1 de cada autor com intervalo e obras certas por votação."""
    verdadeiros, previstos = prev["autor"].to_numpy(), prev[coluna].to_numpy()
    valores = cl.metricas(verdadeiros, previstos, chaves)
    limites = cl.intervalos_bootstrap(verdadeiros, previstos, chaves)
    obras = cl.votacao_por_obra(prev.rename(columns={"autor": "author_key", "obra": "work_title"}), previstos)
    return {"valores": valores, "limites": limites, "obras": obras}


def tabela_principal(prev: pd.DataFrame, chaves: list[str], base: str) -> list[str]:
    linhas = [r"\begin{tabular}{@{}lccc@{}}", r"\toprule",
              r"Modelo & Exatidão [IC 95\,\%] & F1-macro [IC 95\,\%] & Obras certas \\", r"\midrule"]
    prev = prev.assign(baseline=base)
    for coluna, nome in [("baseline", "Baseline (autor mais frequente)"), *MODELOS]:
        r = resumo(prev, coluna, chaves)
        val, lim = r["valores"], r["limites"]
        obras = "--" if coluna == "baseline" else f"{int(r['obras']['certa'].sum())} de {len(r['obras'])}"
        linhas.append(f"{nome} & {com_ic(val['exatidão'], *lim.loc['exatidão'])} & "
                      f"{com_ic(val['F1-macro'], *lim.loc['F1-macro'])} & {obras} \\\\")
    return linhas + [r"\bottomrule", r"\end{tabular}"]


def tabela_autores(prev: pd.DataFrame, chaves: list[str], autores: pd.DataFrame) -> list[str]:
    car, bert = (resumo(prev, coluna, chaves) for coluna, _ in MODELOS[:2])
    obra = prev.groupby("autor")["obra"].first()
    excertos = prev["autor"].value_counts()
    linhas = [r"\begin{tabular}{@{}llrcc@{}}", r"\toprule",
              r"Autor & Obra de teste & Excertos & Caracteres & BERTimbau \\", r"\midrule"]
    for pais, grupo in autores.groupby("pais", sort=False):
        for _, a in grupo.sort_values("nome").iterrows():
            k = a["chave"]
            celulas = []
            for r in (car, bert):
                texto = com_ic(r["valores"][k], *r["limites"].loc[k])
                errada = not r["obras"].loc[(k, obra[k]), "certa"]
                celulas.append(texto + (r"$^{\dagger}$" if errada else ""))
            linhas.append(f"{a['nome']} ({pais}) & \\emph{{{obra[k]}}} & {excertos[k]} & {celulas[0]} & "
                          f"{celulas[1]} \\\\")
    return linhas + [r"\bottomrule", r"\end{tabular}"]


def figura_matriz(prev: pd.DataFrame, autores: pd.DataFrame) -> None:
    """Matriz de confusão do modelo principal: cor = proporção da linha, número = excertos."""
    ordem = [k for _, g in autores.groupby("pais", sort=False) for k in g.sort_values("nome")["chave"]]
    m = cl.matriz_confusao(prev["autor"], prev["previsto"], ordem).to_numpy()
    prop = m / m.sum(axis=1, keepdims=True)
    n_pt = int((autores["pais"] == autores["pais"].iloc[0]).sum())
    fig, ax = plt.subplots(figsize=(6.6, 5.8))
    ax.imshow(prop, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(ordem)):
        for j in range(len(ordem)):
            if m[i, j]:
                ax.text(j, i, str(m[i, j]), ha="center", va="center", fontsize=5.5,
                        color="white" if prop[i, j] > 0.55 else "#1f2328")
    rotulos = [CURTO.get(k, k) for k in ordem]
    ax.set_xticks(range(len(ordem)), rotulos, rotation=90, fontsize=7)
    ax.set_yticks(range(len(ordem)), rotulos, fontsize=7)
    for pos in (n_pt - 0.5,):
        ax.axhline(pos, color="#52514e", linewidth=0.8)
        ax.axvline(pos, color="#52514e", linewidth=0.8)
    ax.set_xlabel("Autor previsto", fontsize=8)
    ax.set_ylabel("Autor verdadeiro", fontsize=8)
    ax.tick_params(length=0)
    for lado in ax.spines.values():
        lado.set_visible(False)
    fig.tight_layout()
    FIGURAS.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURAS / "matriz_confusao_teste.png", dpi=200)
    plt.close(fig)


def main() -> None:
    if not PREVISOES.exists():
        sys.exit(f"Falta {PREVISOES}: o teste final ainda não foi corrido (python classificacao.py teste).")
    prev = pd.read_csv(PREVISOES)
    autores = autores_do_corpus()
    chaves = sorted(prev["autor"].unique())
    base = mais_frequente_no_desenvolvimento(autores)
    (SAIDA / "tabela_teste.tex").write_bytes(
        ("\n".join(tabela_principal(prev, chaves, base)) + "\n").encode("utf-8"))
    (SAIDA / "tabela_teste_autores.tex").write_bytes(
        ("\n".join(tabela_autores(prev, chaves, autores)) + "\n").encode("utf-8"))
    figura_matriz(prev, autores)
    print("escritos: tabela_teste.tex, tabela_teste_autores.tex e figuras/matriz_confusao_teste.png em reports")


if __name__ == "__main__":
    main()
