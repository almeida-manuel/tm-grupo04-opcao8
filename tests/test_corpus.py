import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import corpus as c  # noqa: E402

SAMPLE = """The Project Gutenberg eBook of Exemplo

This eBook is for the use of anyone anywhere.

*** START OF THE PROJECT GUTENBERG EBOOK EXEMPLO ***

EXEMPLO

CAPITULO I

Era uma vez um physico mysterioso, que vivia n'um monte e passava os
dias a olhar d'uma janella. [Illustration: capa do livro]

* * *

12

— Onde está a Thereza? — perguntou elle.

Parte do dinheiro foi gasto em Villa Real.

*** END OF THE PROJECT GUTENBERG EBOOK EXEMPLO ***

Licença do Projecto Gutenberg: texto que não pode ir para o corpus.
"""


def test_strip_gutenberg_remove_cabecalho_e_licenca():
    t = c.strip_gutenberg(SAMPLE)
    assert "Project Gutenberg" not in t and "Licença" not in t
    assert "Era uma vez" in t


def test_paragrafos_removem_ruido_e_juntam_linhas():
    ps = c.to_paragraphs(c.strip_gutenberg(SAMPLE))
    junto = " ".join(ps)
    assert "CAPITULO" not in junto and "EXEMPLO" not in junto
    assert "Illustration" not in junto and "* * *" not in junto
    assert not any(p.strip() == "12" for p in ps)
    assert "passava os dias" in junto  # linha quebrada reunida
    assert "Parte do dinheiro foi gasto" in junto  # frase que começa por "Parte" não é título


def test_is_heading():
    assert c.is_heading("CAPITULO I")
    assert c.is_heading("XII.")
    assert not c.is_heading("— Sim, respondeu ela.")
    assert not c.is_heading("Parte do dinheiro foi gasto em Villa Real.")


def test_normalizacao():
    n = c.normalize_orthography
    assert n("n'um monte") == "num monte"
    assert n("d'uma janella") == "duma janela"
    assert n("D'elle") == "Dele"
    assert n("d'amor") == "de amor"
    assert n("physico mysterioso") == "fisico misterioso"
    assert n("Thereza") == "Tereza"
    assert n("Villa Real") == "Vila Real"
    assert n("Cannaviaes") == "Canaviaes"
    assert n("PHILIPPE") == "FILIPE"
    assert n("acção passa") == "acção passa"  # fora do âmbito das regras: não se altera
    assert n("ação") == "ação"
    assert c.normalize_orthography("ação", strip_accents=True) == "acao"


def test_normalizacao_nao_toca_em_ss_rr():
    assert c.normalize_orthography("passar terra") == "passar terra"


def test_segmentacao_tamanhos_e_sem_perda():
    paras = [" ".join(["palavra"] * 60) + "." for _ in range(50)]  # 3000 palavras
    ex = c.segment(paras, target=400, max_words=500, min_words=200)
    assert all(200 <= len(e.split()) <= 500 for e in ex)
    assert sum(len(e.split()) for e in ex) <= 3000
    assert sum(len(e.split()) for e in ex) >= 3000 - 200  # só se descarta o resto final curto


def test_segmentacao_paragrafo_gigante_parte_por_frases():
    giant = " ".join(["Isto é uma frase com algumas palavras para contar."] * 200)  # ~2000 palavras
    ex = c.segment([giant], 400, 500, 200)
    assert len(ex) >= 4 and all(len(e.split()) <= 500 for e in ex)


def test_cut_markers():
    assert c.cut_markers("capa\nCAPITULO I\ntexto\nNOTAS\nrodapé", r"CAPITULO I", r"NOTAS") == "CAPITULO I\ntexto\n"


def test_zipf_slope_de_distribuicao_zipfiana():
    cnt = c.Counter({f"w{r}": int(10000 / r) for r in range(1, 2001)})
    assert -1.1 < c.zipf_slope(cnt) < -0.9


def test_config_sem_ids_repetidos_e_um_teste_por_autor():
    cfg = c.load_config()
    ids = [w["id"] for _, w in c.iter_works(cfg)]
    assert len(ids) == len(set(ids))
    for a in cfg["authors"]:
        assert sum(bool(w.get("test")) for w in a["works"]) == 1, a["name"]
