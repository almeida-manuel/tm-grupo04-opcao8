"""Análise de falhas do teste final, com as categorias fixadas antes do teste.

    python falhas.py        # precisa de reports/previsoes_teste.csv (o teste já tem de ter corrido)

Este script existe para que a análise de pelo menos 30 falhas não seja escolhida a olho nu. As
regras seguintes foram escritas a 01-12-2026, quando `reports/previsoes_teste.csv` ainda não
existia e o teste não tinha sido corrido (`TESTE_APROVADO = False`). Estão transcritas na
Secção "Discussão" do artigo (`artigo/seccoes/discussao.tex`). Mudar uma categoria depois de ver as
falhas só é legítimo com a mudança no git e uma frase no artigo a dizê-lo.

QUEM É ESCOLHIDO
  30 falhas do modelo principal (a coluna `previsto` de reports/previsoes_teste.csv), sorteadas ao
  acaso com a semente do projeto (`cl.SEMENTE`, 20261031); se houver menos de 30, entram todas.
  Como linha de referência, 30 excertos CERTOS sorteados da mesma maneira, para saber se uma
  categoria é um fator de erro ou só uma característica do corpus.

  Regra alterada a 05-12-2026, também antes do teste (`TESTE_APROVADO = False`, sem
  previsoes_teste.csv). A regra de 01-12 tomava as 30 primeiras falhas por ordem de `excerpt_id`.
  Mas essa ordem junta os excertos de cada obra e põe primeiro as obras do Wikisource (ids 100...).
  As duas primeiras obras de teste são a do Bernardo Guimarães (101 excertos) e a do Caminha (141).
  As 30 falhas viriam de 1 ou 2 obras brasileiras do Wikisource, e as categorias país e fonte
  ficariam enviesadas. O sorteio dá a cada falha a mesma probabilidade e repete-se igual em
  qualquer computador.

CORREÇÃO DE 05-12-2026, DEPOIS DO TESTE (commit à parte; dita na Discussão do artigo)
  Até aqui cada categoria era «errado & ...»: só se media nos excertos errados. Os 30 certos de
  referência davam sempre 0 em tudo, e a linha de referência não comparava nada. Deu-se por isso ao
  ler o primeiro relatório. Agora as categorias medem-se em todos os excertos de teste, e o relatório
  compara as 30 falhas com os 30 certos e com todos os errados e todos os certos do teste. Não mudam
  as categorias, os cortes (as medianas) nem os excertos sorteados. País só pode acontecer num erro:
  num excerto certo, o autor previsto é o verdadeiro.

CATEGORIAS (não exclusivas: uma falha pode ter três; as medianas são as do conjunto de teste)
  país         o autor previsto é do outro país (Portugal/Brasil), do corpus.yaml
  fonte        a fonte do excerto (Gutenberg < 10 000 000 / Wikisource) é diferente da fonte com
               mais obras do autor previsto
  obra         a obra do excerto tem 50 % ou mais dos seus excertos mal previstos
  comprimento  menos de 250 ou mais de 500 palavras
  ortografia   formas de ortografia antiga por mil palavras acima da mediana do teste (em `text`)
  ZZZ          ocorrências de ZZZ por mil palavras acima da mediana do teste (texto principal)
  tipo         o tipo da obra (romance/contos) difere do tipo com mais obras do autor previsto

SAÍDA
  reports/falhas_teste.txt  o relatório para ler e para citar na Discussão
  reports/falhas_teste.csv  as 30 falhas e os 30 certos de referência com as categorias, uma linha
                            por excerto (coluna `errado`)

Os excertos aparecem truncados a 240 caracteres: o suficiente para ler a falha, sem reproduzir as
obras de teste no repositório (ver artigo/seccoes/etica.tex).
"""
from __future__ import annotations

import re
import sys

import pandas as pd

import classificacao as cl
import corpus as c

PREVISOES = cl.RELATORIOS / "previsoes_teste.csv"
SAIDA_TXT = cl.RELATORIOS / "falhas_teste.txt"
SAIDA_CSV = cl.RELATORIOS / "falhas_teste.csv"
N_FALHAS = 30          # o enunciado pede pelo menos 30
CURTO, LONGO = 250, 500
TRUNCAR = 240
ZZZ = re.compile(r"\bZZZ\b")
COLUNAS_CATEGORIA = ["c_pais", "c_fonte", "c_obra", "c_comprimento", "c_ortografia", "c_zzz", "c_tipo"]


def paises() -> dict[str, str]:
    """author_key -> país, do corpus.yaml."""
    return {a["key"]: a.get("country", "?") for a in c.load_config()["authors"]}


def fonte(work_id: int) -> str:
    """A mesma convenção do caracterizacao.py: identificadores grandes são do Wikisource."""
    return "wikisource" if work_id >= 10_000_000 else "gutenberg"


def mediana(valores: pd.Series) -> float:
    return float(pd.to_numeric(valores, errors="coerce").median())


def mais_frequente(s: pd.Series):
    contagem = s.value_counts()
    return contagem.index[0] if len(contagem) else None


def prepara() -> tuple[pd.DataFrame, dict[str, float]]:
    """Excertos de teste com a previsão, o texto principal e as medidas de cada categoria."""
    if not cl.TESTE_APROVADO:
        sys.exit("O teste ainda não foi aprovado pelo grupo (TESTE_APROVADO = False): não há falhas "
                 "para analisar, e este script não serve para espreitar o teste.")
    if not PREVISOES.exists():
        sys.exit(f"Falta {PREVISOES}: correr `python classificacao.py teste` (uma única vez) primeiro.")

    df_todos = cl.carregar()
    dev = cl.desenvolvimento(df_todos)
    teste = df_todos[df_todos["split"] == "teste"].reset_index(drop=True)
    previsoes = pd.read_csv(PREVISOES, dtype={"excerpt_id": str})
    if "previsto" not in previsoes.columns:
        sys.exit(f"{PREVISOES.name} não tem a coluna «previsto»: não é o ficheiro do teste final.")

    df = teste.merge(previsoes, on="excerpt_id", how="inner", validate="1:1")
    if len(df) != len(previsoes):
        sys.exit(f"{len(previsoes)} previsões mas só {len(df)} ligaram a excertos de teste: os "
                 "excerpt_id não batem certo (o corpus mudou depois do teste?).")
    df["errado"] = df["previsto"] != df["author_key"]
    df["texto_principal"] = cl.versao_texto(df, cl.VERSAO_PRINCIPAL)

    pais = paises()
    obras_dev = dev.drop_duplicates("work_id")
    fonte_dominante = obras_dev.assign(fonte=obras_dev.work_id.map(fonte)).groupby("author_key")["fonte"].agg(mais_frequente)
    tipo_dominante = obras_dev.groupby("author_key")["kind"].agg(mais_frequente)
    df["pais_verdadeiro"] = df["author_key"].map(pais)
    df["pais_previsto"] = df["previsto"].map(pais)
    df["fonte_excerto"] = df["work_id"].map(fonte)
    df["fonte_previsto"] = df["previsto"].map(fonte_dominante)
    df["tipo_obra"] = df["kind"]
    df["tipo_previsto"] = df["previsto"].map(tipo_dominante)
    df["arcaico_por_mil"] = [c.archaic_rate(t) for t in df["text"]]
    df["zzz_por_mil"] = [1000 * len(ZZZ.findall(t)) / max(int(n), 1)
                         for t, n in zip(df["texto_principal"], df["n_words"])]
    taxa_obra = df.groupby("work_id")["errado"].mean()
    df["obra_muito_mal"] = df["work_id"].map(taxa_obra) >= 0.5

    # os cortes «acima da mediana» definem-se aqui, uma vez, sobre o teste todo
    cortes = {"arcaico": mediana(df["arcaico_por_mil"]), "zzz": mediana(df["zzz_por_mil"])}
    # medidas em TODOS os excertos, certos e errados (correção de 05-12, ver o cabeçalho)
    df["c_pais"] = df["pais_verdadeiro"] != df["pais_previsto"]
    df["c_fonte"] = df["fonte_previsto"].notna() & (df["fonte_excerto"] != df["fonte_previsto"])
    df["c_obra"] = df["obra_muito_mal"]
    df["c_comprimento"] = (df["n_words"] < CURTO) | (df["n_words"] > LONGO)
    df["c_ortografia"] = df["arcaico_por_mil"] > cortes["arcaico"]
    df["c_zzz"] = df["zzz_por_mil"] > cortes["zzz"]
    df["c_tipo"] = df["tipo_previsto"].notna() & (df["tipo_obra"] != df["tipo_previsto"])
    df = df.sort_values("excerpt_id", kind="stable").reset_index(drop=True)
    return df, cortes


def modelos_extra(df: pd.DataFrame) -> list[str]:
    """As colunas dos modelos de comparação, se o teste as escreveu."""
    return [k for k in df.columns if k.startswith("previsto ") and df[k].notna().any()]


def sorteia(grupo: pd.DataFrame, n: int = N_FALHAS) -> pd.DataFrame:
    """n excertos ao acaso, com a semente do projeto (todos, se houver menos); mostrados por excerpt_id.

    O `df` chega ordenado por excerpt_id (fim do `prepara`), por isso o sorteio é sempre o mesmo.
    """
    escolhidos = grupo.sample(n=min(n, len(grupo)), random_state=cl.SEMENTE)
    return escolhidos.sort_values("excerpt_id", kind="stable")


def escolhe(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """As falhas a analisar e os excertos certos de referência, sorteados (ver o cabeçalho)."""
    return sorteia(df[df["errado"]]), sorteia(df[~df["errado"]])


def contagens(df: pd.DataFrame, falhas: pd.DataFrame, certos: pd.DataFrame, cortes: dict[str, float]) -> list[str]:
    """Cada categoria nas falhas e nos certos sorteados, e em todos os errados e todos os certos do teste."""
    grupos = [(f"{len(falhas)} falhas", falhas), (f"{len(certos)} certos", certos),
              (f"{int(df['errado'].sum())} errados", df[df["errado"]]),
              (f"{int((~df['errado']).sum())} certos", df[~df["errado"]])]
    linhas = ["Categorias (não exclusivas): excertos com a categoria em cada grupo",
              f"  {'':<12}  {'sorteados':^29}  {'teste todo':^29}",
              f"  {'categoria':<12}" + "".join(f"  {nome:>13}" for nome, _ in grupos)]
    for coluna in COLUNAS_CATEGORIA:
        celulas = []
        for _, grupo in grupos:
            n = int(grupo[coluna].sum())
            celulas.append(f"{n} ({100 * n / max(len(grupo), 1):.0f} %)")
        linhas.append(f"  {coluna[2:]:<12}" + "".join(f"  {cel:>13}" for cel in celulas))
    linhas += [f"  mediana do teste: ortografia antiga {cortes['arcaico']:.1f} por mil, "
               f"ZZZ {cortes['zzz']:.1f} por mil (por definição, cerca de metade do teste fica acima)",
               "  país só pode acontecer num erro: num excerto certo, o autor previsto é o verdadeiro"]
    return linhas


def linha_falha(r: pd.Series) -> str:
    categorias = [k[2:] for k in COLUNAS_CATEGORIA if r[k]]
    excerto = re.sub(r"\s+", " ", r["text"]).strip()[:TRUNCAR]
    return (f"{r['excerpt_id']} | {r['work_title']} | {r['author_key']} -> {r['previsto']} | "
            f"{int(r['n_words'])} palavras | arcaico {r['arcaico_por_mil']:.1f} | ZZZ {r['zzz_por_mil']:.1f} | "
            f"categorias: {', '.join(categorias) if categorias else 'nenhuma (falha sem explicação)'}\n"
            f"    «{excerto} [...]»")


def relatorio(df: pd.DataFrame, falhas: pd.DataFrame, certos: pd.DataFrame,
              cortes: dict[str, float], extras: list[str]) -> str:
    linhas = [
        "Análise de falhas do teste final (gerado por falhas.py)",
        "Categorias fixadas a 01-12-2026 e regra de escolha a 05-12-2026, antes do teste: ver o "
        "cabeçalho do falhas.py",
        "Correção de 05-12-2026, depois do teste: as categorias passam a medir-se em todos os excertos "
        "(antes, só nos errados, e a linha de referência dava sempre 0); categorias, cortes e sorteio iguais.",
        f"Regra: {N_FALHAS} falhas do modelo principal sorteadas com a semente {cl.SEMENTE}; e "
        f"{N_FALHAS} excertos certos, sorteados da mesma maneira, como linha de referência.",
        "",
        f"Teste: {len(df)} excertos de {df['work_id'].nunique()} obras. "
        f"Errados pelo modelo principal: {int(df['errado'].sum())} "
        f"({100 * df['errado'].mean():.1f} %).",
        "",
        *contagens(df, falhas, certos, cortes),
        "",
        "Sobreposição com os modelos de comparação (das falhas escolhidas):",
    ]
    for coluna in extras:
        tambem = int(falhas[coluna].ne(falhas["author_key"]).sum())
        linhas.append(f"  {coluna:<46} também erra em {tambem} de {len(falhas)}")
    if not extras:
        linhas.append("  (o teste não escreveu modelos de comparação)")

    linhas += ["", "Obras de teste, da que falha mais para a que falha menos:"]
    por_obra = (df.groupby(["work_title", "author_key"])
                  .agg(excertos=("excerpt_id", "size"), errados=("errado", "sum"))
                  .assign(taxa=lambda t: 100 * t.errados / t.excertos)
                  .sort_values("taxa", ascending=False))
    for (obra, autor), r in por_obra.iterrows():
        linhas.append(f"  {obra[:42]:<42} {autor:<24} {int(r.errados):>3}/{int(r.excertos):<4} "
                      f"{r['taxa']:5.1f} %")

    linhas += ["", f"As falhas (excerto truncado a {TRUNCAR} caracteres; o texto completo fica fora do git):"]
    linhas += [linha_falha(r) for _, r in falhas.iterrows()]
    linhas += ["", "Escrever a análise na Secção Discussão do artigo (artigo/seccoes/discussao.tex),",
               "usando estas categorias e estes exemplos: não escolher outros mais bonitos.", ""]
    return "\n".join(linhas)


def main() -> int:
    df, cortes = prepara()
    falhas, certos = escolhe(df)
    extras = modelos_extra(df)
    texto = relatorio(df, falhas, certos, cortes, extras)
    cl.RELATORIOS.mkdir(exist_ok=True)
    SAIDA_TXT.write_text(texto, encoding="utf-8", newline="\n")
    colunas = (["excerpt_id", "work_title", "author_key", "previsto", "errado", "n_words", "arcaico_por_mil",
                "zzz_por_mil", "pais_verdadeiro", "pais_previsto", "fonte_excerto", "fonte_previsto",
                "tipo_obra", "tipo_previsto"] + COLUNAS_CATEGORIA)
    pd.concat([falhas, certos])[colunas].to_csv(SAIDA_CSV, index=False, lineterminator="\n")
    print(texto)
    print(f"\nescritos: {SAIDA_TXT.name} e {SAIDA_CSV.name} em {cl.RELATORIOS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())


