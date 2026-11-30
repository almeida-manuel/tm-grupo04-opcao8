#!/usr/bin/env python3
"""Opção 8 (atribuição de autoria) — caracterização do corpus: rótulos, comprimento, lei de Zipf e obras.

Uso:
    python caracterizacao.py   # lê data/processed/excerpts.jsonl e corpus.yaml -> reports/ e reports/figuras/

A tabela das obras (reports/tabela_obras.tex) entra diretamente no artigo, com \\input.
As contagens (obras, excertos, palavras) descrevem os dois conjuntos, para mostrar a composição do teste.
O que olha para as palavras (Zipf, formas mais frequentes, hapax) usa só o desenvolvimento: as decisões
tiradas destes números (ex.: tamanho do vocabulário) não podem ter visto o teste.
"""
from __future__ import annotations

import sys
from collections import Counter

import matplotlib

matplotlib.use("Agg")  # grava as figuras sem abrir janelas
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import corpus as c  # noqa: E402

FIGURAS = c.REPORTS / "figuras"
# duas primeiras cores de uma paleta validada para daltonismo; o texto fica sempre a preto ou cinzento
AZUL, LARANJA, PRETO, CINZA, GRELHA = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({
    "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": CINZA,
    "axes.labelcolor": PRETO, "xtick.color": CINZA, "ytick.color": CINZA, "legend.frameon": False,
})


# --------------------------------------------------------------------------- medidas
def contar(textos) -> Counter:
    """Frequência de cada forma (tokens de corpus.py: \\w+ em minúsculas)."""
    return Counter(t for x in textos for t in c.tokens(x))


def cobertura(cnt: Counter, k: int) -> float:
    """Percentagem dos tokens ocupada pelas k formas mais frequentes (a cabeça da curva de Zipf)."""
    return 100 * sum(f for _, f in cnt.most_common(k)) / sum(cnt.values())


def hapax(cnt: Counter) -> int:
    """Número de formas que aparecem uma só vez (a cauda longa)."""
    return sum(f == 1 for f in cnt.values())


def pt(x: float, casas: int = 1) -> str:
    """Número com vírgula decimal, para as figuras do artigo."""
    return f"{x:.{casas}f}".replace(".", ",")


def distribuicao(df: pd.DataFrame) -> pd.DataFrame:
    """Obras, excertos e palavras por autor e conjunto; pct_excertos é a fatia do autor dentro do conjunto."""
    d = (df.groupby(["author", "split"], sort=False)
           .agg(obras=("work_id", "nunique"), excertos=("excerpt_id", "size"),
                palavras=("n_words", "sum"), mediana_palavras_excerto=("n_words", "median"))
           .reset_index().rename(columns={"author": "autor", "split": "conjunto"}))
    d["pct_excertos"] = (100 * d.excertos / d.groupby("conjunto").excertos.transform("sum")).round(1)
    d = d.sort_values("conjunto", kind="stable")  # desenvolvimento e depois teste, com os autores pela ordem do yaml
    return d[["autor", "conjunto", "obras", "excertos", "pct_excertos", "palavras", "mediana_palavras_excerto"]]


TIPOS = {"novel": "romance", "collection": "contos"}


def tabela_obras(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Uma linha por obra: tipo e datas (do corpus.yaml), excertos e formas antigas por mil palavras."""
    linhas = []
    for a, w in c.iter_works(cfg):
        sub = df[df.work_id == w["id"]]
        linhas.append({
            "autor": a["name"], "obra": w["title"], "tipo": TIPOS.get(w.get("kind"), "?"),
            "conjunto": "teste" if w.get("test") else "desenvolvimento",
            "publicacao": w.get("published"), "edicao": w.get("edition_year"),
            "excertos": len(sub), "palavras": int(sub.n_words.sum()),
            "antigas_por_mil": round(c.archaic_rate(" ".join(sub.text)), 1),
            "antigas_por_mil_norm": round(c.archaic_rate(" ".join(sub.text_norm)), 1),
        })
    return pd.DataFrame(linhas).astype({"publicacao": "Int64", "edicao": "Int64"})  # Int64 aceita anos em falta


def latex_obras(t: pd.DataFrame) -> str:
    """A tabela das obras em LaTeX (booktabs), agrupada por autor; † marca as obras de teste."""
    linhas = [r"\begin{tabular}{llrrrr}", r"\toprule",
              r"Obra & Tipo & 1.ª publ. & Edição & Excertos & Grafia antiga (\textperthousand) \\", r"\midrule"]
    for autor, g in t.groupby("autor", sort=False):
        linhas.append(rf"\multicolumn{{6}}{{l}}{{\textit{{{autor}}}}} \\")
        for r in g.itertuples():
            teste = r"$^\dagger$" if r.conjunto == "teste" else ""
            edicao = "s.d." if pd.isna(r.edicao) else str(r.edicao)
            publicacao = "--" if pd.isna(r.publicacao) else str(r.publicacao)
            linhas.append(rf"\quad {r.obra}{teste} & {r.tipo} & {publicacao} & {edicao} & {r.excertos} & "
                          rf"{pt(r.antigas_por_mil)} \\")
    linhas += [r"\midrule", rf"Total ({len(t)} obras) & & & & {t.excertos.sum()} & \\", r"\bottomrule",
               r"\end{tabular}"]
    return "\n".join(linhas) + "\n"


# --------------------------------------------------------------------------- figuras
def tabela_autores(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Uma linha por autor (resumo para o artigo): país, obras e excertos por conjunto, fontes e obra de teste."""
    linhas = []
    for a in cfg["authors"]:
        sub = df[df.author_key == a["key"]]
        obras = sub.drop_duplicates("work_id")
        linhas.append({
            "autor": a["name"], "pais": a.get("country", "?"),
            "obras_dev": int((obras.split == "desenvolvimento").sum()), "obras_teste": int((obras.split == "teste").sum()),
            "excertos_dev": int((sub.split == "desenvolvimento").sum()), "excertos_teste": int((sub.split == "teste").sum()),
            "obras_gutenberg": int((obras.work_id < 10_000_000).sum()), "obras_wikisource": int((obras.work_id >= 10_000_000).sum()),
            "obra_teste": ", ".join(obras[obras.split == "teste"].work_title),
        })
    return pd.DataFrame(linhas)


def latex_autores(t: pd.DataFrame) -> str:
    """A tabela dos autores em LaTeX (booktabs); G = Gutenberg, W = Wikisource."""
    linhas = [r"\begin{tabular}{llrrrcl}", r"\toprule",
              r" & & & \multicolumn{2}{c}{Excertos} & & \\", r"\cmidrule(lr){4-5}",
              r"Autor & País & Obras & Desenv. & Teste & G/W & Obra de teste \\",
              r"\midrule"]
    for r in t.itertuples():
        linhas.append(rf"{r.autor} & {r.pais} & {r.obras_dev + r.obras_teste} & {r.excertos_dev} & {r.excertos_teste} & "
                      rf"{r.obras_gutenberg}/{r.obras_wikisource} & \textit{{{r.obra_teste}}} \\")
    linhas += [r"\midrule", rf"Total ({len(t)} autores) & & {t.obras_dev.sum() + t.obras_teste.sum()} & "
               rf"{t.excertos_dev.sum()} & {t.excertos_teste.sum()} & {t.obras_gutenberg.sum()}/{t.obras_wikisource.sum()} & \\",
               r"\bottomrule", r"\end{tabular}"]
    return "\n".join(linhas) + "\n"


def figura_distribuicao(d: pd.DataFrame) -> None:
    t = d.pivot(index="autor", columns="conjunto", values="excertos").sort_values("desenvolvimento")
    y, h = np.arange(len(t)), 0.38
    fig, ax = plt.subplots(figsize=(4.8, 0.3 * len(t) + 0.9))  # a altura cresce com o número de autores
    for desvio, conjunto, cor in [(h / 2, "desenvolvimento", AZUL), (-h / 2, "teste", LARANJA)]:
        barras = ax.barh(y + desvio, t[conjunto], height=h, color=cor, edgecolor="white", linewidth=0.5,
                         label=conjunto.capitalize())
        ax.bar_label(barras, padding=2, fontsize=6.5, color=CINZA)
    ax.set_yticks(y, t.index, fontsize=8)
    ax.set_xlim(0, t.values.max() * 1.15)  # espaço para os números à direita das barras
    ax.set_xlabel("Excertos")
    ax.xaxis.grid(True, color=GRELHA, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(FIGURAS / "distribuicao.png", dpi=200)
    plt.close(fig)


def figura_zipf(cnt: Counter, declive: float) -> None:
    freqs = np.array(sorted(cnt.values(), reverse=True), dtype=float)
    r = np.arange(1, len(freqs) + 1)
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.loglog(r, freqs, color=AZUL, linewidth=2, label=f"Desenvolvimento (declive ajustado {pt(declive, 2)})")
    ax.loglog(r, freqs[0] / r, color=CINZA, linewidth=1, linestyle="--", label="Zipf ideal: f(r) = f(1) / r")
    seta = {"arrowstyle": "-", "color": CINZA, "linewidth": 0.8}
    ax.annotate(f"{', '.join(w for w, _ in cnt.most_common(5))}...\n"  # cabeça: as formas mais frequentes
                f"10 formas = {pt(cobertura(cnt, 10))}% dos tokens",
                xy=(3, freqs[2]), xytext=(1.15, 150), fontsize=8, color=PRETO, arrowprops=seta)
    n1 = hapax(cnt)  # cauda: o patamar de frequência 1 à direita
    ax.annotate(f"{n1} formas com frequência 1\n({pt(100 * n1 / len(cnt))}% do vocabulário)",
                xy=(np.sqrt((len(cnt) - n1 + 1) * len(cnt)), 1), xytext=(2, 3), fontsize=8, color=PRETO,
                arrowprops=seta)
    ax.set_xlabel("Posição no ranking (r)")
    ax.set_ylabel("Frequência f(r)")
    ax.grid(True, which="major", color=GRELHA, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURAS / "zipf.png", dpi=200)
    plt.close(fig)


# --------------------------------------------------------------------------- principal
def main() -> int:
    f = c.OUT / "excerpts.jsonl"
    if not f.exists():
        sys.exit("Falta data/processed/excerpts.jsonl: corram primeiro 'python corpus.py build'.")
    df = pd.read_json(f, lines=True)
    dev = df[df.split == "desenvolvimento"]
    FIGURAS.mkdir(parents=True, exist_ok=True)

    # 1) documentos e rótulos, nos dois conjuntos
    d = distribuicao(df)
    d.to_csv(c.REPORTS / "distribuicao.csv", index=False, lineterminator="\n")
    figura_distribuicao(d)
    obras = df.groupby("split").work_id.nunique()
    dd = d[d.conjunto == "desenvolvimento"].sort_values("excertos", ascending=False)
    maior, menor = dd.iloc[0], dd.iloc[-1]
    p = maior.excertos / dd.excertos.sum()
    # sempre a classe maioritária: precisão p e cobertura 1 nessa classe, F1 = 0 nas outras
    f1_macro = 2 * p / (1 + p) / len(dd)
    linhas = [
        "Caracterização do corpus (gerado por caracterizacao.py)",
        "",
        "1) Documentos e rótulos (distribuicao.csv, figuras/distribuicao.png)",
        f"Excertos: {len(df)} (desenvolvimento {len(dev)}, teste {len(df) - len(dev)}) em {df.work_id.nunique()} "
        f"obras ({obras['desenvolvimento']} + {obras['teste']})",
        f"Palavras por excerto: mínimo {df.n_words.min()}, mediana {df.n_words.median():.0f}, "
        f"máximo {df.n_words.max()} (alvo 400)",
        f"Desequilíbrio no desenvolvimento: {maior.autor} {maior.excertos} excertos ({maior.pct_excertos}%), "
        f"{menor.autor} {menor.excertos} ({menor.pct_excertos}%); razão {maior.excertos / menor.excertos:.1f}",
        f"Responder sempre '{maior.autor}' acerta {100 * p:.1f}% dos excertos de desenvolvimento, "
        f"mas tem F1-macro {100 * f1_macro:.1f}%",
        "",
    ]

    # 2) lei de Zipf, só no desenvolvimento, com e sem a ortografia da edição
    cnt, cnt_norm = contar(dev.text), contar(dev.text_norm)
    declive = c.zipf_slope(cnt)
    linhas += [
        "2) Lei de Zipf, só desenvolvimento (figuras/zipf.png; declive log-log nas 5000 formas mais frequentes)",
        f"{'':<10}{'tokens':>10}{'vocabulário':>13}{'declive':>9}",
        f"{'text':<10}{sum(cnt.values()):>10}{len(cnt):>13}{declive:>9.2f}",
        f"{'text_norm':<10}{sum(cnt_norm.values()):>10}{len(cnt_norm):>13}{c.zipf_slope(cnt_norm):>9.2f}",
        "Declive por autor (text): " + "; ".join(
            f"{a} {c.zipf_slope(contar(g.text)):.2f}" for a, g in dev.groupby("author", sort=False)),
        "",
    ]
    figura_zipf(cnt, declive)

    # 3) cabeça e cauda: as palavras funcionais dominam o texto, as raras dominam o vocabulário
    n1, n2 = hapax(cnt), sum(f <= 2 for f in cnt.values())
    linhas += [
        "3) Cabeça e cauda (text, desenvolvimento)",
        "20 formas mais frequentes: " + ", ".join(w for w, _ in cnt.most_common(20)),
        f"As 10 mais frequentes ocupam {cobertura(cnt, 10):.1f}% dos tokens; as 100 mais frequentes "
        f"({100 * 100 / len(cnt):.1f}% do vocabulário) ocupam {cobertura(cnt, 100):.1f}%",
        f"Frequência 1 (hapax): {n1} formas, {100 * n1 / len(cnt):.1f}% do vocabulário e "
        f"{100 * n1 / sum(cnt.values()):.1f}% dos tokens",
        f"Frequência <= 2: {n2} formas, {100 * n2 / len(cnt):.1f}% do vocabulário",
        "",
    ]

    # 4) obras, período e ortografia das edições (datas do corpus.yaml; fontes em docs/fontes_dados.md)
    t = tabela_obras(df, c.load_config())
    t.to_csv(c.REPORTS / "tabela_obras.csv", index=False, lineterminator="\n")
    (c.REPORTS / "tabela_obras.tex").write_text(latex_obras(t), encoding="utf-8", newline="\n")
    ed = t.dropna(subset=["edicao"])
    depois_1911 = ed[ed.edicao > 1911]
    linhas += [
        "4) Obras, período e ortografia (tabela_obras.csv, tabela_obras.tex)",
        f"1.ª publicação: de {t.publicacao.min()} a {t.publicacao.max()} ({t.publicacao.isna().sum()} obras por "
        f"preencher no corpus.yaml); edições transcritas: de "
        f"{ed.edicao.min()} a {ed.edicao.max()} ({t.edicao.isna().sum()} sem ano no ebook)",
        "Edições posteriores à reforma ortográfica de 1911: "
        + ", ".join(f"{r.obra} ({r.edicao})" for r in depois_1911.itertuples()),
        f"Formas antigas por mil palavras, por obra: de {t.antigas_por_mil.min()} a {t.antigas_por_mil.max()} em text; "
        f"de {t.antigas_por_mil_norm.min()} a {t.antigas_por_mil_norm.max()} em text_norm",
        "Obras por tipo: " + "; ".join(f"{a} ({', '.join(f'{k} {n}' for k, n in g.tipo.value_counts().items())})"
                                       for a, g in t.groupby("autor", sort=False)),
    ]

    # 5) autores: resumo para o artigo (a tabela das obras é longa de mais para o corpo do texto)
    ta = tabela_autores(df, c.load_config())
    ta.to_csv(c.REPORTS / "tabela_autores.csv", index=False, lineterminator="\n")
    (c.REPORTS / "tabela_autores.tex").write_text(latex_autores(ta), encoding="utf-8", newline="\n")
    so_g = ta[ta.obras_wikisource == 0].autor.tolist()
    so_w = ta[ta.obras_gutenberg == 0].autor.tolist()
    linhas += [
        "",
        "5) Autores (tabela_autores.csv, tabela_autores.tex)",
        f"{len(ta)} autores: " + ", ".join(f"{p} {n}" for p, n in ta.pais.value_counts().items())
        + f". Fontes: {ta.obras_gutenberg.sum()} obras do Gutenberg e {ta.obras_wikisource.sum()} do Wikisource.",
        f"Só do Gutenberg ({len(so_g)}): {', '.join(so_g)}. Só do Wikisource ({len(so_w)}): {', '.join(so_w)}.",
        f"Obras de desenvolvimento por autor: de {ta.obras_dev.min()} a {ta.obras_dev.max()} "
        f"({(ta.obras_dev == 2).sum()} autores com 2).",
    ]

    texto = "\n".join(linhas) + "\n"
    (c.REPORTS / "caracterizacao.txt").write_text(texto, encoding="utf-8", newline="\n")
    print(texto + f"\nEscrito em {c.REPORTS}/ (caracterizacao.txt, distribuicao.csv, tabela_obras.*, "
                  "tabela_autores.*, figuras/).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
