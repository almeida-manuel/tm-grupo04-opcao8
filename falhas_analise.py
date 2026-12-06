"""Contagens à parte sobre o teste final, para a Secção Discussão do artigo.

    python falhas_analise.py      # só lê reports/ e corpus.yaml; não treina nada

O `falhas.py` escreve as categorias sorteadas (reports/falhas_teste.txt). Este script acrescenta as
contagens que usámos para ler essas categorias e que não estão em nenhum relatório, todas medidas no
AUTOR VERDADEIRO (as categorias do falhas.py comparam com o autor previsto):

  1  em quantas obras caem os erros do modelo principal, e quantos erros cabem nas piores obras;
  2  taxa de erro por estrato de fonte e de género, medida no autor verdadeiro, e que obras de teste
     estão fora da fonte / do género dominante do autor no desenvolvimento;
  3  o que daria um erro sorteio ao calhas na categoria «país» (linha de referência que a categoria
     não pode ter, porque num excerto certo o previsto é o verdadeiro);
  4  sobreposição com os modelos de comparação em TODOS os excertos, e o que vale pôr os dois
     modelos de acordo (concordam / discordam, e a exatidão em cada caso);
  5  taxa de erro dentro e fora da mediana da ortografia antiga e dos ZZZ, deduzida das contagens do
     reports/falhas_teste.txt (a mediana parte o teste em duas metades).

Números citados na Discussão: ver o cabeçalho de artigo/seccoes/discussao.tex.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import yaml

RELATORIOS = Path("reports")
PREVISOES = RELATORIOS / "previsoes_teste.csv"
OBRAS = RELATORIOS / "obras.csv"
FALHAS_TXT = RELATORIOS / "falhas_teste.txt"
SAIDA = RELATORIOS / "falhas_analise.txt"
FONTE_W = 10_000_000          # convenção do caracterizacao.py e do falhas.py


def fonte(work_id) -> str:
    return "wikisource" if int(work_id) >= FONTE_W else "gutenberg"


def mais_frequente(s: pd.Series):
    vc = s.value_counts()
    return vc.index[0] if len(vc) else None


def cabecalho() -> tuple[int, int, int]:
    """(excertos de teste, obras, errados) a partir do relatório do falhas.py."""
    t = FALHAS_TXT.read_text(encoding="utf-8")
    m = re.search(r"Teste: (\d+) excertos de (\d+) obras.*?: (\d+)", t, flags=re.S)
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def categorias() -> dict[str, tuple[int, int, int, int]]:
    """As quatro colunas de contagens da tabela do relatório, por categoria."""
    saida = {}
    for linha in FALHAS_TXT.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s{2}(\w+)\s+((?:\d+ \(\d+ %\)\s*){4})$", linha)
        if m:
            saida[m.group(1)] = tuple(int(n) for n in re.findall(r"(\d+) \(", m.group(2)))
    return saida


def main() -> int:
    n_teste, n_obras, n_errados = cabecalho()
    cats = categorias()
    print(f"teste: {n_teste} excertos, {n_obras} obras, {n_errados} errados "
          f"({100 * n_errados / n_teste:.1f} %)")
    for nome, (f30, c30, err, cer) in cats.items():
        base = f"  {nome:<12} 30 falhas {f30} | 30 certos {c30} | errados {err} | certos {cer}"
        if nome in ("ortografia", "zzz"):
            # a categoria é «acima da mediana»: a taxa de erro nesse estrato, e a do estrato abaixo
            acima = err / (err + cer)
            abaixo = (n_errados - err) / (n_teste - err - cer)
            base += (f" | taxa de erro acima da mediana {100 * acima:.1f} %, "
                     f"abaixo {100 * abaixo:.1f} %")
        print(base)

    cfg = yaml.safe_load(RELATORIOS.parent.joinpath("corpus.yaml").read_text(encoding="utf-8"))
    paises = {a["key"]: a.get("country", "?") for a in cfg["authors"]}
    nomes = {a["name"]: a["key"] for a in cfg["authors"]}
    obras = pd.read_csv(OBRAS, encoding="utf-8")
    obras["key"] = obras["autor"].map(nomes)
    obras["fonte"] = obras["id"].map(fonte)
    dev, tes = obras[obras["split"] != "teste"], obras[obras["split"] == "teste"]
    dom_tipo = dev.groupby("key")["kind"].agg(mais_frequente)
    dom_fonte = dev.groupby("key")["fonte"].agg(mais_frequente)
    duas_fontes = set(dev.groupby("key")["fonte"].nunique().pipe(lambda s: s[s > 1]).index)

    p = pd.read_csv(PREVISOES, dtype={"excerpt_id": str})
    p["key"] = p["autor"]          # previsoes_teste.csv já guarda a chave do autor
    p["errado"] = p["previsto"] != p["autor"]
    col_emb = [c for c in p.columns if "embeddings" in c][0]
    col_fun = [c for c in p.columns if "funcionais" in c][0]
    p = p.join(tes.set_index("obra")[["kind", "fonte"]], on="obra")
    p["fonte_fora"] = p["fonte"] != p["key"].map(dom_fonte)
    p["tipo_fora"] = p["kind"] != p["key"].map(dom_tipo)
    # 1 -- onde caem os erros
    por_obra = p.groupby(["obra", "key"])["errado"].agg(["size", "sum"])
    por_obra["taxa"] = 100 * por_obra["sum"] / por_obra["size"]
    ruins = por_obra[por_obra["taxa"] >= 20]
    print(f"\nobras com pelo menos um erro: {int((por_obra['sum'] > 0).sum())} de {n_obras}; "
          f"sem erro: {', '.join(por_obra[por_obra['sum'] == 0].index.get_level_values(0))}")
    print(f"obras com >= 20 % de excertos errados: {len(ruins)} "
          f"({int(ruins['size'].sum())} excertos, "
          f"{100 * ruins['size'].sum() / n_teste:.0f} % do teste), com {int(ruins['sum'].sum())} "
          f"dos {n_errados} erros ({100 * ruins['sum'].sum() / n_errados:.0f} %)")
    print(f"pior obra: {int(por_obra['sum'].max())} erros "
          f"({100 * por_obra['sum'].max() / n_errados:.0f} % de todos os erros)")

    # 3 -- linha de referência para a categoria «país»
    autores = list(paises)
    outro_outro_pais = {a: sum(paises[b] != paises[a] for b in autores if b != a) / (len(autores) - 1)
                        for a in autores}
    ao_acaso = p["key"].map(outro_outro_pais).mean()
    cruzados = int((p["key"].map(paises) != p["previsto"].map(paises)).sum())
    print(f"\npaís: {cruzados} erros atravessam a fronteira "
          f"({100 * cruzados / n_errados:.0f} % dos erros); um autor errado sorteio "
          f"entre os outros {len(autores) - 1} daria {100 * ao_acaso:.0f} %")

    # 2 -- estratos medidos no autor verdadeiro
    def estrato(nome, mascara, sub=None):
        d = p if sub is None else p[sub]
        mk = mascara.loc[d.index].astype(bool)
        fora, dentro = d[mk], d[~mk]
        print(f"{nome}: fora {100 * fora['errado'].mean():.1f} % ({len(fora)} excertos, "
              f"{int(fora['errado'].sum())} errados) | dentro {100 * dentro['errado'].mean():.1f} % "
              f"({len(dentro)} excertos, {int(dentro['errado'].sum())} errados)")

    print()
    estrato("fonte diferente da dominante do autor verdadeiro", p["fonte_fora"])
    estrato("  ... só nos autores com obras das duas fontes", p["fonte_fora"], p["key"].isin(duas_fontes))
    estrato("género diferente do dominante do autor verdadeiro", p["tipo_fora"])
    for k, g in tes.groupby("key"):
        for _, r in g.iterrows():
            marcas = [m for m, e in (("FONTE-FORA", r["fonte"] != dom_fonte.get(k)),
                                     ("TIPO-FORA", r["kind"] != dom_tipo.get(k))) if e]
            if marcas:
                n = int((p["obra"] == r["obra"]).sum())
                e = int(p[(p["obra"] == r["obra"])]["errado"].sum())
                print(f"  {r['obra']} ({k}, {r['fonte']}/{dom_fonte.get(k)}, "
                      f"{r['kind']}/{dom_tipo.get(k)}) {' '.join(marcas)}: {e}/{n} errados "
                      f"({100 * e / n:.0f} %)")

    # a ortografia antiga por fonte: é a cara visível da fonte no texto ORIGINAL (obras.csv)
    print()
    for fnt, g in tes.groupby("fonte"):
        print(f"obras de teste no {fnt}: {len(g)}, ortografia antiga no texto original "
              f"{g['arcaico_por_mil_antes'].mean():.1f} por mil "
              f"(de {g['arcaico_por_mil_antes'].min():.1f} a {g['arcaico_por_mil_antes'].max():.1f}), "
              f"depois da normalização {g['arcaico_por_mil_depois'].mean():.1f}")

    # 4 -- os dois modelos juntos
    emb = p[col_emb] != p["key"]
    fun = p[col_fun] != p["key"]
    err = p["errado"]
    tambem, so_emb, so_main = int((emb & err).sum()), int((emb & ~err).sum()), int((~emb & err).sum())
    n_fun = int((fun & err).sum())
    print(f"\ndos {n_errados} erros do modelo principal, o BERTimbau erra também {tambem} "
          f"({100 * tambem / n_errados:.0f} %) e o das palavras funcionais {n_fun} "
          f"({100 * n_fun / n_errados:.0f} %); o BERTimbau erra sozinho {so_emb} excertos "
          f"e o principal sozinho {so_main}")
    acordo = p["previsto"] == p[col_emb]
    n_ac, n_des = int(acordo.sum()), int((~acordo).sum())
    print(f"os dois concordam em {n_ac} excertos ({100 * n_ac / n_teste:.1f} %), certos em "
          f"{100 * (acordo & p['errado'].eq(False)).sum() / n_ac:.1f} %; discordam em {n_des} "
          f"({100 * n_des / n_teste:.1f} %), e aí o principal acerta "
          f"{100 * (~acordo & p['errado'].eq(False)).sum() / n_des:.1f} %")
    voto_p = p.groupby("obra")["previsto"].agg(mais_frequente)
    voto_e = p.groupby("obra")[col_emb].agg(mais_frequente)
    dif = voto_p[voto_p != voto_e]
    print(f"votação por obra: os dois modelos coincidem em {len(voto_p) - len(dif)} de {len(voto_p)}; "
          f"diferem em {', '.join(dif.index)}")

    # 6 -- para onde vão os erros, e de quem
    erros = p[p["errado"]]
    para = erros["previsto"].value_counts().head(6)
    print(f"\nos 358 erros vão sobretudo para: "
          + ", ".join(f"{a} {n}" for a, n in para.items())
          + f" (estes 6 recebem {100 * para.sum() / len(erros):.0f} %)")
    de = erros["key"].value_counts().head(5)
    print("de quem vêm: " + ", ".join(f"{a} {n}" for a, n in de.items()))
    poucos = dev.groupby("key").size().pipe(lambda s: s[s <= 3]).index
    print(f"erros de autores com três ou menos obras de desenvolvimento: "
          f"{int(erros['key'].isin(poucos).sum())} de {len(erros)} "
          f"({100 * erros['key'].isin(poucos).sum() / len(erros):.0f} %), "
          f"que são {len(poucos)} autores e {int(dev['key'].isin(poucos).sum())} obras de treino")
    dentro = erros[erros["key"].map(paises) == erros["previsto"].map(paises)]
    travessias = erros[erros["key"].map(paises) != erros["previsto"].map(paises)]
    print(f"erros dentro do mesmo país: {len(dentro)} ({100 * len(dentro) / len(erros):.0f} %); "
          f"travessias por país verdadeiro (código do corpus.yaml): "
          + ", ".join(f"{pais} {n}" for pais, n in travessias["key"].map(paises).value_counts().items()))
    return 0


if __name__ == "__main__":
    # O relatório fica em reports/falhas_analise.txt (como o dos outros scripts). Os `print` do `main`
    # são o relatório; guardar o que sai do stdout evita manter uma lista de linhas em paralelo.
    import contextlib
    import io

    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        codigo = main()
    SAIDA.write_text(buffer.getvalue(), encoding="utf-8", newline="\n")
    print(buffer.getvalue(), end="")
    print(f"\nescrito: {SAIDA.name} em {RELATORIOS}")
    raise SystemExit(codigo)
