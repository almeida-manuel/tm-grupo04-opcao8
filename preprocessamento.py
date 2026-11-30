#!/usr/bin/env python3
"""Opção 8 (atribuição de autoria) — pré-processamento: o efeito de cada decisão no vocabulário.

Uso:
    python preprocessamento.py   # lê data/processed/excerpts.jsonl -> reports/preprocessamento.txt
                                 # e reports/tabela_vocabulario.{csv,tex}

Não altera o corpus nem os modelos. Mede, com exemplos, o que cada passo do pré-processamento faz às palavras
(tokenização, minúsculas, acentos, normalização ortográfica, stopwords, stemming), para justificar as decisões
no artigo. Usa só o desenvolvimento: as decisões não podem ter visto o teste.

A lista de stopwords do português e o stemmer RSLP vêm do NLTK. Na primeira execução, os dados do NLTK são
descarregados para data/nltk_data/ (fora do repositório, como o corpus).
"""
from __future__ import annotations

import re
import sys
import unicodedata
from collections import Counter
from functools import lru_cache
from typing import Callable, Iterable

import nltk
import pandas as pd

import corpus as c

NLTK_DADOS = c.ROOT / "data" / "nltk_data"
PALAVRA = r"\w+"                  # a tokenização de corpus.py e de classificacao.py: d'elle -> d + elle
COM_APOSTROFO = r"\w+(?:'\w+)*"  # a alternativa: d'elle fica uma só forma
CURTOS = {"eca": "Eça", "camilo": "Camilo", "dinis": "Dinis", "herculano": "Herculano", "fialho": "Fialho",
          "machado": "Machado", "alencar": "Alencar", "pimentel": "Pimentel", "chagas": "Chagas", "osorio": "Osório",
          "teixeira": "Teixeira", "julia": "Júlia", "aluisio": "Aluísio", "macedo": "Macedo", "bernardo": "Bernardo",
          "lima": "Lima", "tavora": "Távora", "coelho": "Coelho Neto", "caminha": "Caminha"}
PONTUACAO = {"vírgula": r",", "ponto e vírgula": r";", "dois pontos": r":", "exclamação": r"!",
             "interrogação": r"\?", "reticências": r"\.\.\.|…", "travessão": r"--"}
REFERENCIA = "Minúsculas (referência)"


# --------------------------------------------------------------------------- recursos do NLTK
def recursos_nltk() -> tuple[set[str], Callable[[str], str]]:
    """Lista de stopwords do português e stemmer RSLP; descarrega os dados para data/nltk_data na 1.ª vez."""
    nltk.data.path.insert(0, str(NLTK_DADOS))
    for recurso, caminho in [("stopwords", "corpora/stopwords"), ("rslp", "stemmers/rslp")]:
        try:
            nltk.data.find(caminho)
        except LookupError:
            nltk.download(recurso, download_dir=str(NLTK_DADOS), quiet=True)
    from nltk.corpus import stopwords
    from nltk.stem import RSLPStemmer
    # cada forma é reduzida uma só vez, mesmo que apareça em várias contagens
    return set(stopwords.words("portuguese")), lru_cache(maxsize=None)(RSLPStemmer().stem)


# --------------------------------------------------------------------------- medidas
def contar(textos: Iterable[str], padrao: str = PALAVRA, minusculas: bool = True) -> Counter:
    """Frequência de cada forma. Com os valores por defeito, é a contagem de caracterizacao.py."""
    rx = re.compile(padrao)
    return Counter(t for x in textos for t in rx.findall(x.lower() if minusculas else x))


def agrupar(cnt: Counter, f: Callable[[str], str]) -> Counter:
    """Junta as formas que f torna iguais (ex.: sem acentos, ou o mesmo radical) e soma as frequências."""
    novo: Counter = Counter()
    for forma, n in cnt.items():
        novo[f(forma)] += n
    return novo


def sem_stopwords(cnt: Counter, sw: set[str]) -> Counter:
    return Counter({forma: n for forma, n in cnt.items() if forma not in sw})


def pct_stopwords(cnt: Counter, sw: set[str]) -> float:
    """Percentagem dos tokens que a lista de stopwords apagaria."""
    return 100 * sum(n for forma, n in cnt.items() if forma in sw) / sum(cnt.values())


def sem_acentos(palavra: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFKD", palavra) if not unicodedata.combining(ch))


def grupos(cnt: Counter, f: Callable[[str], str], n: int) -> list[list[str]]:
    """As n junções de f que mudam mais tokens: formas diferentes que f torna iguais, por frequência.

    Uma junção muda os tokens de todas as formas do grupo menos a mais frequente (ex.: sem acentos, «é»
    passa a «e»). Empates resolvidos pela ordem alfabética, para o relatório ser sempre igual."""
    membros: dict[str, list[str]] = {}
    for forma in sorted(cnt, key=lambda x: (-cnt[x], x)):
        membros.setdefault(f(forma), []).append(forma)
    juntos = [v for v in membros.values() if len(v) > 1]
    juntos.sort(key=lambda v: (-sum(cnt[x] for x in v[1:]), v[0]))
    return juntos[:n]


def origem_d(texto: str) -> dict[str, int]:
    """De onde vem o token «d»: elisão com apóstrofo (d'elle, d'amor) ou abreviatura (D. Maria, D. João)."""
    total = contar([texto])["d"]
    elisao = len(re.findall(r"\b[dD]'\w", texto))
    abreviatura = len(re.findall(r"\bD\.", texto))
    return {"total": total, "elisao": elisao, "abreviatura": abreviatura, "outros": total - elisao - abreviatura}


def formas_por_espacos(textos: Iterable[str], palavra: str) -> Counter:
    """As formas que «separar por espaços» cria para a mesma palavra (Elle, elle, elle. e elle,)."""
    return Counter(t for x in textos for t in x.split() if re.sub(r"\W", "", t.lower()) == palavra)


def stopwords_antigas(cnt: Counter, sw: set[str]) -> Counter:
    """Formas que a lista (grafia atual) não apanha, mas apanharia depois de normalizadas (elle -> ele)."""
    return Counter({f: n for f, n in cnt.items() if f not in sw and c.normalize_orthography(f) in sw})


def tabela_vocabulario(dev: pd.DataFrame, sw: set[str], stem: Callable[[str], str]) -> pd.DataFrame:
    """Formas e tokens de cada passo, em text e text_norm.

    A referência é a tokenização da classificação (\\w+ em minúsculas). As duas primeiras linhas são passos
    anteriores a ela; as seguintes mudam uma só coisa em relação a ela."""
    from classificacao import lista_nomes, tirar_nomes  # aqui dentro: o classificacao.py importa este ficheiro

    linhas = []
    for versao in ["text", "text_norm"]:
        textos = dev[versao]
        ref = contar(textos)
        nomes = lista_nomes(textos)
        sem_nomes = contar(textos.map(lambda t: tirar_nomes(t, nomes)))
        passos = {
            "Separar por espaços": Counter(t for x in textos for t in x.split()),
            "Palavras com maiúsculas": contar(textos, minusculas=False),
            REFERENCIA: ref,
            "Contrações juntas (d'elle)": contar(textos, COM_APOSTROFO),
            "Sem acentos": agrupar(ref, sem_acentos),
            "Sem stopwords": sem_stopwords(ref, sw),
            "Stemming (RSLP)": agrupar(ref, stem),
            "Sem stopwords + stemming": agrupar(sem_stopwords(ref, sw), stem),
            "Nomes próprios trocados por ZZZ": sem_nomes,
            "Sem nomes nem acentos (versão principal)": agrupar(sem_nomes, sem_acentos),
        }
        for passo, cnt in passos.items():
            linhas.append({
                "passo": passo, "versao": versao, "formas": len(cnt), "tokens": sum(cnt.values()),
                "var_formas_pct": round(100 * (len(cnt) / len(ref) - 1), 1),
                "tokens_pct": round(100 * sum(cnt.values()) / sum(ref.values()), 1),
            })
    return pd.DataFrame(linhas)


def funcionais_por_autor(dev: pd.DataFrame, sw: set[str], n: int = 10, minimo: float = 1.0) -> pd.DataFrame:
    """Stopwords por mil tokens em cada autor (text_norm): as n com maior razão entre o autor que mais as usa e
    o que menos as usa, entre as que têm pelo menos `minimo` por mil no desenvolvimento."""
    por_autor = {CURTOS.get(k, k): contar(g.text_norm) for k, g in dev.groupby("author_key", sort=False)}
    tamanho = {a: sum(cnt.values()) for a, cnt in por_autor.items()}
    total = sum(por_autor.values(), Counter())
    n_total = sum(total.values())
    linhas = [{"palavra": w, **{a: 1000 * cnt[w] / tamanho[a] for a, cnt in por_autor.items()}}
              for w in sorted(sw) if 1000 * total[w] / n_total >= minimo]
    t = pd.DataFrame(linhas).set_index("palavra")
    t["razao"] = t.max(axis=1) / t.min(axis=1)
    return t.sort_values("razao", ascending=False, kind="stable").head(n).round(2)


def pontuacao_por_autor(dev: pd.DataFrame) -> pd.DataFrame:
    """Sinais de pontuação por mil palavras, por autor (text)."""
    linhas = []
    for k, g in dev.groupby("author_key", sort=False):
        texto, palavras = " ".join(g.text), g.n_words.sum()
        linhas.append({"autor": CURTOS.get(k, k),
                       **{s: round(1000 * len(re.findall(p, texto)) / palavras, 1) for s, p in PONTUACAO.items()}})
    return pd.DataFrame(linhas).set_index("autor")


# --------------------------------------------------------------------------- saída
def pt(x: float, casas: int = 1) -> str:
    return f"{x:.{casas}f}".replace(".", ",")


def milhares(n: int) -> str:
    """63105 -> 63\\,105 (espaço fino do LaTeX entre os milhares)."""
    return f"{n:,}".replace(",", r"\,")


def latex_vocabulario(t: pd.DataFrame) -> str:
    """A tabela do vocabulário em LaTeX (booktabs): formas e variação em text e text_norm, tokens em text."""
    def var(x: float) -> str:
        return "---" if x == 0 else (r"$-$" if x < 0 else "+") + pt(abs(x))

    linhas = [r"\begin{tabular}{lrrrrr}", r"\toprule",
              r" & \multicolumn{2}{c}{\texttt{text}} & \multicolumn{2}{c}{\texttt{text\_norm}} & \\",
              r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}",
              r"Passo & Formas & Var.\ (\%) & Formas & Var.\ (\%) & Tokens (\%) \\", r"\midrule"]
    passos = list(dict.fromkeys(t.passo))
    for i, passo in enumerate(passos):
        a = t[(t.passo == passo) & (t.versao == "text")].iloc[0]
        b = t[(t.passo == passo) & (t.versao == "text_norm")].iloc[0]
        if i == passos.index(REFERENCIA) + 1:
            linhas.append(r"\multicolumn{6}{l}{\textit{Variantes da referência}} \\")
        nome = (r"\quad " if i > passos.index(REFERENCIA) else "") + passo
        linhas.append(rf"{nome} & {milhares(a.formas)} & {var(a.var_formas_pct)} & {milhares(b.formas)} & "
                      rf"{var(b.var_formas_pct)} & {pt(a.tokens_pct)} \\")
    linhas += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(linhas) + "\n"


def tabela_texto(t: pd.DataFrame, casas: int = 1) -> list[str]:
    """Uma tabela pandas em linhas de texto alinhadas (ponto decimal, como em caracterizacao.txt)."""
    return t.to_string(float_format=lambda x: f"{x:.{casas}f}").split("\n")


# --------------------------------------------------------------------------- principal
def main() -> int:
    f = c.OUT / "excerpts.jsonl"
    if not f.exists():
        sys.exit("Falta data/processed/excerpts.jsonl: corram primeiro 'python corpus.py build'.")
    dev = pd.read_json(f, lines=True).query("split == 'desenvolvimento'")
    sw, stem = recursos_nltk()
    texto, texto_norm = " ".join(dev.text), " ".join(dev.text_norm)
    ref, ref_norm = contar(dev.text), contar(dev.text_norm)
    n_ref = sum(ref.values())

    t = tabela_vocabulario(dev, sw, stem)
    t.to_csv(c.REPORTS / "tabela_vocabulario.csv", index=False, lineterminator="\n")
    (c.REPORTS / "tabela_vocabulario.tex").write_text(latex_vocabulario(t), encoding="utf-8", newline="\n")
    larga = t.pivot(index="passo", columns="versao", values=["formas", "var_formas_pct", "tokens_pct"])
    larga = larga.loc[list(dict.fromkeys(t.passo))]
    larga.columns = [f"{m.split('_')[0]}_{'norm' if v == 'text_norm' else v}" for m, v in larga.columns]
    larga = larga.astype({"formas_text": int, "formas_norm": int})
    linhas = [
        "Pré-processamento: efeito de cada decisão no vocabulário (gerado por preprocessamento.py)",
        f"Só desenvolvimento: {len(dev)} excertos. Formas = palavras diferentes (vocabulário); tokens = ocorrências.",
        "",
        "1) Vocabulário por passo (tabela_vocabulario.csv e .tex). Referência: \\w+ em minúsculas, como na",
        "   classificação. As duas primeiras linhas são passos anteriores; as outras mudam uma coisa de cada vez.",
        "   var = variação do vocabulário face à referência (%); tokens = tokens que ficam (% da referência).",
        "   Separar por espaços dá menos tokens porque disse-lhe e d'elle ficam inteiros.",
        *tabela_texto(larga[["formas_text", "var_text", "formas_norm", "var_norm", "tokens_text", "tokens_norm"]]),
        "",
    ]

    # 2) tokenização
    elle = formas_por_espacos(dev.text, "elle")
    d, d_norm = origem_d(texto), origem_d(texto_norm)
    contr = Counter(re.findall(r"\w+'\w+", texto.lower()))
    contr_norm = Counter(re.findall(r"\w+'\w+", texto_norm.lower()))
    hifen = Counter(re.findall(r"\w+(?:-\w+)+", texto.lower()))
    digitos = sum(n for forma, n in ref.items() if any(ch.isdigit() for ch in forma))
    linhas += [
        "2) Tokenização",
        f"Separar por espaços deixa a pontuação colada: «elle» aparece em {len(elle)} formas diferentes "
        f"({', '.join(x for x, _ in elle.most_common(8))}, ...).",
        f"\\w+ separa a pontuação, os pronomes ligados por hífen e as contrações com apóstrofo. Hífen: "
        f"{sum(hifen.values())} ocorrências em text ({', '.join(f'{x} {n}' for x, n in hifen.most_common(6))});",
        "  disse-lhe -> disse + lhe: o pronome fica como palavra funcional.",
        f"Contrações com apóstrofo em text: {sum(contr.values())} ocorrências, {len(contr)} formas "
        f"({', '.join(f'{x} {n}' for x, n in contr.most_common(8))}).",
        f"  Em text_norm sobram {sum(contr_norm.values())} ({', '.join(f'{x} {n}' for x, n in contr_norm.most_common(5))}):"
        " a normalização junta as de d' e n' (d'elle -> dele, n'um -> num, d'amor -> de amor).",
        f"Token «d» em text: {d['total']} = {d['elisao']} de elisões (d'elle) + {d['abreviatura']} da abreviatura "
        f"«D.» (Dom, Dona) + {d['outros']} outros; em text_norm: {d_norm['total']} "
        f"({d_norm['abreviatura']} de «D.»).",
        f"Formas com algarismos: {digitos} tokens ({100 * digitos / n_ref:.2f}% da referência em text).",
        "",
    ]

    # 3) minúsculas e acentos
    com_maiusc = contar(dev.text, minusculas=False)
    acentos = grupos(ref, sem_acentos, 10)
    linhas += [
        "3) Minúsculas e acentos (text)",
        f"Minúsculas: {len(com_maiusc)} -> {len(ref)} formas (ex.: Elle {com_maiusc['Elle']} + elle "
        f"{com_maiusc['elle']} -> elle {ref['elle']}).",
        f"Tirar os acentos: {len(ref)} -> {len(agrupar(ref, sem_acentos))} formas, mas junta palavras diferentes. "
        "Junções que mudam mais tokens (forma: ocorrências):",
        *["  " + " / ".join(f"{x} {ref[x]}" for x in g) for g in acentos],
        "",
    ]

    # 4) normalização ortográfica
    norm = {forma: c.normalize_orthography(forma) for forma in ref}
    mudam = Counter({forma: n for forma, n in ref.items() if norm[forma] != forma})
    duas_grafias = grupos(ref, lambda x: norm[x], 6)
    linhas += [
        "4) Normalização ortográfica, palavra a palavra (text -> regras de text_norm)",
        f"Formas que as regras mudam: {len(mudam)} ({100 * len(mudam) / len(ref):.1f}% do vocabulário), "
        f"{sum(mudam.values())} tokens ({100 * sum(mudam.values()) / n_ref:.1f}%).",
        "Mais frequentes: " + ", ".join(f"{x} -> {norm[x]} {n}" for x, n in mudam.most_common(10)),
        "A mesma palavra com duas grafias em text (diferenças entre edições ou dentro da mesma edição):",
        *["  " + " / ".join(f"{x} {ref[x]}" for x in g) for g in duas_grafias],
        "",
    ]

    # 5) stopwords
    antigas = stopwords_antigas(ref, sw)
    sw_por_autor = pd.DataFrame([
        {"autor": CURTOS.get(k, k), "text": pct_stopwords(contar(g.text), sw),
         "text_norm": pct_stopwords(contar(g.text_norm), sw)}
        for k, g in dev.groupby("author_key", sort=False)]).set_index("autor")
    sw_por_autor["diferenca"] = sw_por_autor.text_norm - sw_por_autor.text
    apagados = t[t.passo == "Sem stopwords"].set_index("versao").tokens_pct.rsub(100)
    linhas += [
        f"5) Stopwords (lista do NLTK para o português: {len(sw)} palavras, na grafia atual)",
        f"Só {sum(f in sw for f in ref)} formas de text estão na lista ({100 * sum(f in sw for f in ref) / len(ref):.1f}% "
        f"do vocabulário), mas apagam {apagados['text']:.1f}% dos tokens em text e {apagados['text_norm']:.1f}% em "
        "text_norm: as palavras funcionais são poucas formas e quase metade do texto.",
        f"Na grafia antiga escapam {sum(antigas.values())} tokens ({100 * sum(antigas.values()) / n_ref:.1f}%): "
        + ", ".join(f"{x} {n}" for x, n in antigas.most_common(8)) + ".",
        "Tokens apagados pela lista, por autor (%), em text e text_norm:",
        *tabela_texto(sw_por_autor),
        "A lista também apaga palavras com sentido (não, nem, só, muito, mais).",
        "Palavras da lista que mais variam entre autores (por mil tokens, text_norm; razão = máximo / mínimo):",
        *tabela_texto(funcionais_por_autor(dev, sw), 2),
        "",
    ]

    # 6) stemming
    radical = {forma: stem(forma) for forma in ref_norm}
    familias = grupos(ref_norm, lambda x: radical[x], 5)
    separadas = Counter({x: n for x, n in mudam.items() if stem(x) != stem(norm[x])})
    linhas += [
        "6) Stemming (RSLP do NLTK)",
        f"text_norm: {len(ref_norm)} -> {len(set(radical.values()))} formas. Junta flexões (pessoa, tempo, número,"
        " género), que também são estilo. Radicais que juntam mais tokens:",
        *[f"  {radical[g[0]]}: " + ", ".join(g[:10]) for g in familias],
        f"Em text, a grafia antiga continua separada: das {len(mudam)} formas que a normalização muda, "
        f"{len(separadas)} ficam com radical diferente do da forma normalizada, porque a diferença está no radical ("
        + ", ".join(f"{x} -> {stem(x)} / {norm[x]} -> {stem(norm[x])}" for x, _ in separadas.most_common(4)) + ").",
        "",
    ]

    # 7) pontuação
    linhas += [
        "7) Pontuação por mil palavras, por autor (text). As palavras (\\w+) perdem-na; os n-gramas de",
        "   caracteres (char_wb) mantêm-na. Parte é da edição (tipografia), não só do autor.",
        *tabela_texto(pontuacao_por_autor(dev)),
    ]

    # 8) as decisões do pipeline e o efeito das que mudam o texto
    from classificacao import lista_nomes, tirar_nomes, MARCADOR
    antiga = re.compile(r"\b\w*?[aeiouáéíóúâêô]l-(?:os|as|o|a)\b", re.I)  # dizel-o, vel-a (grafia antiga)
    pron = Counter(m.group(0).lower() for t in dev.text for m in antiga.finditer(t))
    nomes = lista_nomes(dev.text_norm)
    trocas = sum(len(re.findall(rf"\b{MARCADOR}\b", tirar_nomes(t, nomes))) for t in dev.text_norm)
    n_tok = sum(contar(dev.text_norm).values())
    principal = t[(t.passo == "Sem nomes nem acentos (versão principal)") & (t.versao == "text_norm")].iloc[0]
    linhas += [
        "",
        "8) Decisões do pipeline (aprovadas pelo grupo a 18-11 e 30-11) e efeito das que mudam o texto",
        "   No corpus.py (build): tipografia das duas fontes uniformizada (docs/fontes_dados.md) e text_norm com a",
        "   ortografia atualizada, incluindo os pronomes depois do verbo (regra de 30-11).",
        f"   Pronomes: {sum(pron.values())} tokens em text na grafia antiga ({len(pron)} formas), já na moderna em "
        f"text_norm: " + ", ".join(f"{p} {n}" for p, n in pron.most_common(6)) + ".",
        "   Na classificação: text_norm, nomes trocados por ZZZ, sem acentos (versão principal); \\w+ em minúsculas;",
        "   sem tirar stopwords nem fazer stemming; contrações como estão. Pontuação só nos n-gramas de caracteres.",
        f"   Nomes: {len(nomes)} nomes encontrados no desenvolvimento; {trocas} tokens trocados por ZZZ "
        f"({100 * trocas / n_tok:.1f}% dos tokens). Mais frequentes: " + ", ".join(
            p for p, _ in Counter(w for x in dev.text_norm for w in re.findall(r"\b[A-ZÀ-Ý]\w*", x)
                                  if w in nomes).most_common(10)) + ".",
        f"   Versão principal: {principal.formas} formas ({principal.var_formas_pct:+.1f}% face à referência de "
        f"text_norm) e os mesmos tokens.",
    ]

    (c.REPORTS / "preprocessamento.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8", newline="\n")
    print(f"Relatórios em {c.REPORTS}/: preprocessamento.txt, tabela_vocabulario.csv e tabela_vocabulario.tex")
    return 0


if __name__ == "__main__":
    sys.exit(main())
