#!/usr/bin/env python3
"""Opção 8 (atribuição de autoria) — corpus: descarga, limpeza, normalização, segmentação e relatório.

Uso:
    python corpus.py all        # tudo de seguida
    python corpus.py download   # descarrega do Gutenberg (cache em data/raw)
    python corpus.py build      # limpa, normaliza e segmenta -> data/processed/excerpts.jsonl
    python corpus.py report     # estatísticas e verificações -> reports/
"""
from __future__ import annotations

import argparse
import hashlib
import html
import re
import sys
import time
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import yaml

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

URLS = [
    "https://www.gutenberg.org/cache/epub/{id}/pg{id}.txt",
    "https://www.gutenberg.org/files/{id}/{id}-0.txt",
    "https://www.gutenberg.org/files/{id}/{id}.txt",
    # Espelho oficial do Gutenberg, para quando o gutenberg.org não responde (esteve em manutenção em novembro
    # de 2026). Dá os mesmos ficheiros: o 16425 veio igual, byte a byte, ao descarregado do gutenberg.org.
    "https://gutenberg.pglaf.org/cache/epub/{id}/pg{id}.txt",
]
HEADERS = {"User-Agent": "UMinho-IIA-TM-Grupo04 (trabalho academico; contacto via Blackboard)"}
PAUSE = 2.0  # segundos entre pedidos, para não sobrecarregar o servidor
MAX_CORTADOS = 1.0  # % de excertos que podem acabar a meio da frase (com parágrafos bem lidos: ~0,4%)

START = re.compile(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*", re.I)
END = re.compile(r"(?:\*\*\*\s*)?END OF (?:(?:THE|THIS) )?PROJECT GUTENBERG[^\n]*", re.I)  # inclui o rodapé antigo


# --------------------------------------------------------------------------- configuração
def load_config() -> dict:
    with open(ROOT / "corpus.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def iter_works(cfg: dict):
    for a in cfg["authors"]:
        for w in a["works"]:
            yield a, w


# --------------------------------------------------------------------------- descarga
def _decode(b: bytes) -> str:
    try:
        return b.decode("utf-8-sig")
    except UnicodeDecodeError:
        return b.decode("latin-1")


def download(ebook_id: int) -> Path:
    """Descarrega o texto simples de um ebook (com cache). Levanta RuntimeError se falhar."""
    dest = RAW / f"{ebook_id}.txt"
    if dest.exists() and dest.stat().st_size > 1000 and not quebras_duplicadas(dest):
        return dest
    RAW.mkdir(parents=True, exist_ok=True)
    tried = []
    for url in URLS:
        u = url.format(id=ebook_id)
        for attempt in range(3):
            try:
                r = requests.get(u, headers=HEADERS, timeout=60)
                time.sleep(PAUSE)
                if r.status_code == 200:
                    text = _decode(r.content)
                    if START.search(text):
                        dest.write_bytes(text.encode("utf-8"))  # em bytes: em modo de texto, o Windows duplica o CRLF
                        return dest
                    tried.append(f"{u} (sem marcador START)")
                    break
                tried.append(f"{u} (HTTP {r.status_code})")
                break
            except requests.RequestException as e:  # rede: tentar de novo
                tried.append(f"{u} ({type(e).__name__})")
                time.sleep(PAUSE * (attempt + 1))
    raise RuntimeError(f"ebook {ebook_id}: falhou. Tentativas: " + "; ".join(tried))


# Wikisource em português (obras acrescentadas a 29-11-2026). Texto transcrito, como o do Gutenberg, mas quase
# sempre com a ortografia já modernizada. Cada obra tem no corpus.yaml o campo `wikisource` (título da página) e
# um id = 10 000 000 + número da página, para não coincidir com os números do Gutenberg.
WIKISOURCE = "https://pt.wikisource.org/w/api.php"


def _ws_html(pagina: str) -> str | None:
    """HTML de uma página do Wikisource, pela API oficial (None se a página não existir)."""
    params = {"action": "parse", "page": pagina, "prop": "text", "formatversion": 2, "format": "json", "redirects": 1}
    for tentativa in range(6):
        r = requests.get(WIKISOURCE, params=params, headers=HEADERS, timeout=60)
        time.sleep(PAUSE)
        if r.status_code == 429:  # demasiados pedidos: esperar o que o servidor pede e tentar de novo
            time.sleep(int(r.headers.get("Retry-After", 30)) * (tentativa + 1))
            continue
        r.raise_for_status()
        d = r.json()
        return None if "error" in d else d["parse"]["text"]
    raise RuntimeError(f"Wikisource '{pagina}': o servidor continua a recusar pedidos (429)")


def _ws_paragrafos(pagina_html: str) -> list[str]:
    """O texto dos parágrafos <p>: o cabeçalho do Wikisource, as notas e os números de página ficam de fora."""
    h = re.sub(r'<sup[^>]*class="reference".*?</sup>', "", pagina_html, flags=re.S)  # chamadas de nota [1]
    h = re.sub(r"<br\s*/?>", " ", h)
    paras = []
    for p in re.findall(r"<p>(.*?)</p>", h, flags=re.S):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p))).strip()
        if t:
            paras.append(t)
    return paras


def _ws_subpaginas(pagina_html: str, pagina: str) -> list[str]:
    """Os capítulos ('<obra>/I', '<obra>/II', ...) pela ordem em que aparecem no índice da página da obra."""
    alvo, vistos = pagina.replace(" ", "_") + "/", []
    for href in re.findall(r'href="/wiki/([^"#?]+)"', pagina_html):
        t = urllib.parse.unquote(href)
        if t.startswith(alvo) and t not in vistos:
            vistos.append(t)
    return vistos


def _ws_obra(pagina: str, nivel: int = 0) -> list[str]:
    """Parágrafos da obra: os da própria página ou, se tiver capítulos, os dos capítulos (até 2 níveis)."""
    h = _ws_html(pagina) or ""
    subs = _ws_subpaginas(h, pagina) if nivel < 2 else []
    if not subs:
        return _ws_paragrafos(h)
    return [p for s in subs for p in _ws_obra(s, nivel + 1)]


def download_wikisource(work: dict, pasta: Path = RAW) -> Path:
    """Descarrega uma obra do Wikisource (com cache): a versão para impressão do texto integral, se existir e
    tiver texto; senão, capítulo a capítulo. Grava um parágrafo por linha, separados por uma linha em branco."""
    dest = pasta / f"{work['id']}.txt"
    if dest.exists() and dest.stat().st_size > 1000:
        return dest
    pagina = work["wikisource"]
    h = _ws_html("Anexo:Imprimir/" + pagina)
    paras = _ws_paragrafos(h) if h else []
    if sum(len(p.split()) for p in paras) < 5000:  # sem versão para impressão, ou vazia
        paras = _ws_obra(pagina)
    if sum(len(p.split()) for p in paras) < 5000:
        raise RuntimeError(f"Wikisource '{pagina}': texto insuficiente ({sum(len(p.split()) for p in paras)} palavras)")
    pasta.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(("\n\n".join(paras) + "\n").encode("utf-8"))
    return dest


# --------------------------------------------------------------------------- limpeza
NOTE = re.compile(r"\[(?:illustra|nota|n\.\s?do|pg|p[aá]g|page|transcri)[^\]]{0,500}\]", re.I | re.S)
PAGE_MARK = re.compile(r"\{\d{1,4}\}|\[\s*(?:p[aá]g\.?|pg|page)?\s*\d{1,4}\s*\]", re.I)
SEPARATOR = re.compile(r"^\s*(?:[*\-_=~•·.]\s*){3,}$")
ONLY_NUMBER = re.compile(r"^\s*\d{1,4}\s*$")
ROMAN = re.compile(r"^[IVXLCDM]{1,8}\.?$")
HEAD = re.compile(r"^(?:CAP[IÍ]TULO|PARTE|LIVRO|SCENA|CENA|ACTO|PR[OÓ]LOGO|EP[IÍ]LOGO|[IÍ]NDICE)\b")


def strip_gutenberg(text: str) -> str:
    """Remove cabeçalho e licença do Projeto Gutenberg."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    m = START.search(text)
    if not m:
        raise ValueError("marcador START não encontrado")
    text = text[m.end():]
    e = END.search(text)
    return text[: e.start()] if e else text


def _unique_match(pattern: str, text: str, name: str) -> re.Match:
    ms = list(re.finditer(pattern, text))
    if not ms:
        raise ValueError(f"{name} não encontrado: {pattern!r}")
    if len(ms) > 1:
        raise ValueError(f"{name} aparece {len(ms)} vezes; tornar a expressão mais específica: {pattern!r}")
    return ms[0]


def cut_markers(text: str, start_marker: str | None, end_marker: str | None) -> str:
    """Mantém só o texto entre a primeira e a última frase da obra (ambas incluídas), se o grupo as tiver definido."""
    if start_marker:
        text = text[_unique_match(start_marker, text, "start_marker").start():]
    if end_marker:
        text = text[: _unique_match(end_marker, text, "end_marker").end()]
    return text


def is_heading(p: str) -> bool:
    w = p.split()
    if not w or len(w) > 10:
        return False
    if ROMAN.match(p.strip()):
        return True
    if any(c.isalpha() for c in p) and p.upper() == p:  # tudo em maiúsculas
        return True
    return bool(HEAD.match(p)) and len(w) <= 6


def to_paragraphs(text: str) -> list[str]:
    """Remove ruído (notas, números de página, separadores, títulos) e junta as linhas de cada parágrafo."""
    text = NOTE.sub(" ", text)
    text = PAGE_MARK.sub(" ", text)
    lines = [ln for ln in text.split("\n") if not SEPARATOR.match(ln) and not ONLY_NUMBER.match(ln)]
    paras = []
    for blk in re.split(r"\n\s*\n", "\n".join(lines)):
        p = re.sub(r"\s+", " ", blk).strip()
        if p and not is_heading(p):
            paras.append(p)
    return paras


# --------------------------------------------------------------------------- normalização tipográfica
# Marcas de quem transcreveu cada edição, não do autor: itálico (_ _), negrito (* *), ligaduras ([oe]),
# travessões, apóstrofos e aspas. Uniformizam-se em todas as obras (em text e text_norm) para não
# servirem de atalho ao classificador.
TYPO_RULES = [
    (re.compile(r"[_*]"), ""),                  # _itálico_ e *negrito* -> sem marca
    (re.compile(r"\[(oe|ae)\]", re.I), r"\1"),  # h[oe]mopathia -> hoemopathia
    (re.compile(r"—"), "--"),                   # travessão
    (re.compile(r"[’‘]"), "'"),                 # apóstrofo
    (re.compile(r"[«»“”]"), '"'),               # aspas
    # 29-11-2026: as convenções de cada transcrição (o Gutenberg e o Wikisource escrevem-nas de forma diferente)
    (re.compile("­"), ""),                 # hífen invisível: pra­zer -> prazer
    (re.compile(r"<<|>>"), '"'),                # <<aspas>>
    (re.compile(r"</?[A-Za-z][^<>]{0,80}>"), ""),  # restos de HTML: <span id="chapI">
    (re.compile(r"\{\{(?:[^{}|]*\|)?|\}\}"), ""),  # restos de predefinições do Wikisource: {{d|...}}
    (re.compile(r"\^\{([^{}]*)\}"), r"\1"),     # expoente: snr.^{as} -> snr.as
    (re.compile(r"[\^{}=|]"), ""),              # expoente (exc.^a), chavetas, negrito (=texto=), barras
    (re.compile("[ᵃª]"), "a"), (re.compile("[ᵒ°º]"), "o"), (re.compile("ʳ"), "r"),  # S.ᵃ, N.º
    (re.compile(r"\[~(\w)\]"), r"\1"),          # hom[~e] -> home
    (re.compile(r"[~´`]"), ""),                 # til e acentos soltos
    (re.compile(r"(?<=\w)–(?=\w)"), "-"),       # meia-risca no lugar do hífen: Despediram–se
    (re.compile(r"–"), "--"),                   # meia-risca como travessão
    (re.compile("…"), "..."),              # reticências num só carácter
    (re.compile(r"[ \t]*\.(?:[ \t]\.)+"), "..."),  # reticências espaçadas: «ela . . .» -> «ela...»
    (re.compile(r"[ \t]+(?=[;:!?])"), ""),      # espaço antes de ; : ! ?
    (re.compile(r"--[ \t]+"), "--"),            # travessão de diálogo: «-- Que» -> «--Que» (como no Gutenberg)
    # 30-11-2026: o Wikisource escreve muitos travessões com um só hífen ou com espaços; o Gutenberg cola-os às palavras
    (re.compile(r"^[ \t]*-(?!-)[ \t]*(?=\S)"), "--"),  # fala começada por um só hífen: «- Temos» -> «--Temos»
    (re.compile(r"(?<=\S)[ \t]+(?:-[ \t]+|--)(?=\S)"), "--"),  # «homem - disse», «ourives --observou» -> «homem--disse»
    (re.compile(r"\s{2,}"), " "),               # espaços que sobrem
]
# Marcas que não podem sobrar. Os espaços de pontuação («-- x», «. . .», « ;») não entram: no excerto, os parágrafos
# juntam-se com um espaço e uma fala interrompida («--») no fim de um parágrafo seria um falso alarme. O teste cobre-os.
TYPO_MARKS = re.compile("[_*—’‘«»“”­^{}=|°ªº~´`–…ʰ-ʸˠ-ˤᴬ-ᵪᶛ-ᶿ]"
                        "|\\[(?:oe|ae)\\]|<<|>>", re.I)


def normalize_typography(text: str) -> str:
    # letras em expoente que sobrem (Mᵐᵉ, D.ᵃˢ): passam à letra normal (categoria Unicode «Lm», forma NFKC)
    text = "".join(unicodedata.normalize("NFKC", ch) if unicodedata.category(ch) == "Lm" and ch.isalpha() else ch
                   for ch in text)
    for rx, repl in TYPO_RULES:
        text = rx.sub(repl, text)
    return text.strip()


# --------------------------------------------------------------------------- normalização ortográfica
# Regras deliberadamente conservadoras e documentadas. Cobrem os fenómenos mais frequentes da
# ortografia oitocentista (apóstrofos, ph/th/rh/y, sc inicial, consoantes dobradas). NÃO cobrem tudo
# (ex.: "ingleza", acentuação de "êlle"): o relatório mede o que sobra.
_CONTR = re.compile(
    r"\b([dn])['’](?=(?:um|uma|uns|umas|este|esta|estes|estas|esse|essa|esses|essas|isto|isso"
    r"|aquel+[ae]s?|aquilo|el+[ae]s?)\b)", re.I)
_DAPOS = re.compile(r"\b(d)['’](?=\w)", re.I)
_LETTER_RULES = [
    (re.compile(p, re.I), r) for p, r in [
        (r"ph", "f"), (r"th", "t"), (r"rh", "r"), (r"y", "i"),
        (r"\bsc(?=[ei])", "c"),  # sciencia -> ciencia ; scena -> cena (só no início da palavra)
        (r"([bcdfglmnpt])\1", r"\1"),  # ll nn tt mm pp dd ff gg bb cc -> letra simples (ss e rr mantêm-se)
    ]
]
# Pronome depois do verbo (30-11-2026): a grafia antiga liga o l ao verbo (dizel-o, amal-a, vel-os), a moderna ao
# pronome, com acento na vogal (dizê-lo, amá-la, vê-los). No Gutenberg a forma antiga aparecia 1,9 vezes por mil
# palavras e no Wikisource a moderna 2,1: era uma pista da fonte. Casos raros ficam com o acento errado
# (vistel-o -> vistê-lo); sem acentos, na versão principal, não há diferença.
_ENCLITICO = re.compile(r"\b(\w*?)([aeiouáéíóúâêô])l-(os|as|o|a)\b", re.I)
_ACENTO = {"a": "á", "e": "ê", "o": "ô"}
ARCHAIC = re.compile(r"ph|th|rh|y|\bsc(?=[ei])|([bcdfglmnpt])\1|['’]", re.I)


def _case_like(src: str, repl: str) -> str:
    if len(src) > 1 and src.isupper():
        return repl.upper()
    if src[:1].isupper():
        return repl[:1].upper() + repl[1:]
    return repl


def normalize_orthography(text: str, strip_accents: bool = False) -> str:
    """Aproxima a ortografia oitocentista da moderna. Mantém maiúsculas/minúsculas."""
    text = _CONTR.sub(lambda m: m.group(1), text)  # d'uma -> duma ; n'um -> num ; d'elle -> delle
    text = _DAPOS.sub(lambda m: _case_like(m.group(1), "de "), text)  # d'amor -> de amor
    for rx, repl in _LETTER_RULES:
        text = rx.sub(lambda m, repl=repl: _case_like(m.group(0), m.expand(repl)), text)
    text = _ENCLITICO.sub(  # vel-a -> vê-la ; dizel-o -> dizê-lo ; amal-as -> amá-las ; partil-o -> parti-lo
        lambda m: m.group(1) + _case_like(m.group(2), _ACENTO.get(m.group(2).lower(), m.group(2))) + "-l" + m.group(3),
        text)
    if strip_accents:
        text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    return text


# --------------------------------------------------------------------------- segmentação
SENT = re.compile(r"(?<=[.!?…])\s+(?=[—«\"“A-ZÁÉÍÓÚÂÊÔÃÕÇ])")


def segment(paragraphs: list[str], target: int = 400, max_words: int = 500, min_words: int = 200) -> list[str]:
    """Excertos contíguos e sem sobreposição, com cerca de `target` palavras."""
    units: list[str] = []
    for p in paragraphs:
        if len(p.split()) > max_words // 2:
            units.extend(s for s in SENT.split(p) if s)
        else:
            units.append(p)
    out, chunk, n = [], [], 0
    for u in units:
        w = len(u.split())
        if chunk and n + w > max_words and n >= min_words:
            out.append(" ".join(chunk))
            chunk, n = [], 0
        chunk.append(u)
        n += w
        if n >= target:
            out.append(" ".join(chunk))
            chunk, n = [], 0
    if chunk and n >= min_words:
        out.append(" ".join(chunk))
    return out


# --------------------------------------------------------------------------- construção
# Aviso de direitos que o Wikisource repete em algumas páginas, às vezes a meio do texto (não é do autor)
WS_AVISO = re.compile(r"^Todas as obras escritas por autores \w+ falecidos")


def clean_work(raw_text: str, work: dict) -> list[str]:
    t = raw_text if work.get("wikisource") else strip_gutenberg(raw_text)  # o Wikisource não tem cabeçalho a tirar
    t = cut_markers(t, work.get("start_marker"), work.get("end_marker"))
    paras = [normalize_typography(p) for p in to_paragraphs(t)]
    return [p for p in paras if p and not (work.get("wikisource") and WS_AVISO.match(p))]


def build(cfg: dict) -> pd.DataFrame:
    s = cfg["settings"]
    rows, missing = [], []
    for a, w in iter_works(cfg):
        path = RAW / f"{w['id']}.txt"
        if not path.exists():
            missing.append(f"{w['id']} ({w['title']})")
            continue
        paras = clean_work(path.read_text(encoding="utf-8"), w)
        for i, ex in enumerate(segment(paras, s["excerpt_words"], s["max_words"], s["min_words"])):
            rows.append({
                "excerpt_id": f"{w['id']}-{i:04d}", "author_key": a["key"], "author": a["name"],
                "work_id": w["id"], "work_title": w["title"], "kind": w.get("kind", "unknown"),
                "split": "teste" if w.get("test") else "desenvolvimento",
                "n_words": len(ex.split()), "text": ex, "text_norm": normalize_orthography(ex),
            })
    if missing:
        print("AVISO: sem texto descarregado para:", ", ".join(missing), file=sys.stderr)
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_json(OUT / "excerpts.jsonl", orient="records", lines=True, force_ascii=False)
    print(f"{len(df)} excertos escritos em {OUT / 'excerpts.jsonl'}")
    return df


# --------------------------------------------------------------------------- relatório
def tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def zipf_slope(counter: Counter, top: int = 5000) -> float:
    freqs = np.array(sorted(counter.values(), reverse=True)[:top], dtype=float)
    ranks = np.arange(1, len(freqs) + 1)
    return float(np.polyfit(np.log10(ranks), np.log10(freqs), 1)[0])


def archaic_rate(text: str) -> float:
    n = len(tokens(text))
    return 1000 * len(ARCHAIC.findall(text)) / n if n else 0.0


def cortado_a_meio(excerto: str) -> bool:
    """Um excerto deve acabar em fim de frase ou de parágrafo, não em letra, vírgula ou ponto e vírgula."""
    fim = excerto.rstrip()[-1:]
    return bool(fim) and (fim.isalpha() or fim in ",;")


def quebras_duplicadas(path: Path) -> int:
    """Conta as quebras CR CR LF, que surgem quando um ebook com CRLF é gravado em modo de texto em Windows."""
    return path.read_bytes().count(b"\r\r\n")


def report(cfg: dict, df: pd.DataFrame) -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    s = cfg["settings"]
    # 1) por obra, com amostra do início e do fim para inspeção manual
    obras, amostras = [], []
    for a, w in iter_works(cfg):
        sub = df[df.work_id == w["id"]] if len(df) else df
        if sub.empty:
            obras.append({"autor": a["name"], "obra": w["title"], "id": w["id"], "excertos": 0})
            continue
        raw_all, norm_all = " ".join(sub.text), " ".join(sub.text_norm)
        toks = tokens(raw_all)
        obras.append({
            "autor": a["name"], "obra": w["title"], "id": w["id"], "kind": w.get("kind"),
            "split": sub.split.iloc[0], "excertos": len(sub), "palavras": len(toks),
            "vocabulario": len(set(toks)), "vocabulario_norm": len(set(tokens(norm_all))),
            "arcaico_por_mil_antes": round(archaic_rate(raw_all), 1),
            "arcaico_por_mil_depois": round(archaic_rate(norm_all), 1),
        })
        # amostra do texto limpo, não dos excertos: assim vê-se onde os marcadores cortam, mesmo com resto descartado
        raw = RAW / f"{w['id']}.txt"
        limpo = " ".join(clean_work(raw.read_text(encoding="utf-8"), w)).split() if raw.exists() else raw_all.split()
        fora = len(limpo) - int(sub.n_words.sum())
        amostras.append(f"=== {a['name']} — {w['title']} ({w['id']}) ===\nINÍCIO: {' '.join(limpo[:50])}\n"
                        f"FIM:    {' '.join(limpo[-50:])}\n"
                        + (f"(as últimas {fora} palavras ficam fora dos excertos: resto final com menos de "
                           f"{s['min_words']} palavras)\n" if fora > 0 else ""))
    pd.DataFrame(obras).to_csv(REPORTS / "obras.csv", index=False, lineterminator="\n")
    (REPORTS / "primeiros_ultimos.txt").write_text("\n".join(amostras), encoding="utf-8", newline="\n")

    # 2) critérios de aceitação por autor
    print("\nCritérios por autor "
          f"(>= {s['min_works_per_author']} obras e >= {s['min_words_per_author']} palavras):")
    ok_all = True
    autores = []
    for a in cfg["authors"]:
        sub = df[df.author_key == a["key"]] if len(df) else df
        n_obras = sub.work_id.nunique() if len(sub) else 0
        n_pal = int(sub.n_words.sum()) if len(sub) else 0
        ok = n_obras >= s["min_works_per_author"] and n_pal >= s["min_words_per_author"]
        ok_all &= ok
        autores.append({"autor": a["name"], "obras": n_obras, "excertos": len(sub), "palavras": n_pal, "aceite": ok})
        print(f"  {'OK ' if ok else 'FALHA'}  {a['name']:<24} obras={n_obras}  excertos={len(sub)}  palavras={n_pal}")
    pd.DataFrame(autores).to_csv(REPORTS / "autores.csv", index=False, lineterminator="\n")

    if len(df):
        # 3) corpus global: mínimo de 1000 documentos, Zipf e repetições
        print(f"\nExcertos no total: {len(df)} (mínimo exigido: 1000) -> {'OK' if len(df) >= 1000 else 'FALHA'}")
        cnt = Counter(t for x in df.text for t in tokens(x))
        print(f"Vocabulário: {len(cnt)} formas; Zipf (log-log, top 5000): inclinação = {zipf_slope(cnt):.2f} (ideal ~ -1)")
        print("Palavras mais frequentes:", ", ".join(w for w, _ in cnt.most_common(12)))
        h = df.text.map(lambda x: hashlib.md5(re.sub(r"\W", "", x.lower())[:300].encode()).hexdigest())
        dup = df.assign(h=h).groupby("h").work_id.nunique()
        print(f"Excertos repetidos entre obras diferentes: {int((dup > 1).sum())} (deve ser 0)")
        print("Divisão:", df.groupby("split").work_id.nunique().to_dict(), "obras por conjunto")
        # 4) quebras de linha: um ebook mal gravado transforma cada linha em parágrafo e corta os excertos
        cortados = int(df.text.map(cortado_a_meio).sum())
        pct = 100 * cortados / len(df)
        print(f"Excertos cortados a meio da frase: {cortados} ({pct:.1f}%; máximo aceite: {MAX_CORTADOS:.0f}%) "
              f"-> {'OK' if pct <= MAX_CORTADOS else 'FALHA'}")
        brutos = [RAW / f"{w['id']}.txt" for _, w in iter_works(cfg)]
        maus = sum(quebras_duplicadas(p) > 0 for p in brutos if p.exists())
        print(f"Ebooks com quebras de linha duplicadas: {maus} (deve ser 0) -> {'OK' if maus == 0 else 'FALHA'}")
        marcas = sum(len(TYPO_MARKS.findall(x)) for x in df.text)
        print(f"Marcas tipográficas da transcrição: {marcas} (deve ser 0) -> {'OK' if marcas == 0 else 'FALHA'}")
    print(f"\nRelatórios em {REPORTS}/ — leiam primeiros_ultimos.txt antes de avançar.")
    if not ok_all:
        print("ATENÇÃO: há autores que não cumprem os critérios.", file=sys.stderr)


# --------------------------------------------------------------------------- CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["download", "build", "report", "all"])
    step = ap.parse_args(argv).step
    cfg = load_config()
    if step in ("download", "all"):
        falhas = []
        for _, w in iter_works(cfg):
            try:
                p = download_wikisource(w) if w.get("wikisource") else download(w["id"])
                print(f"ok  {w['id']:>6}  {w['title']}  ({p.stat().st_size // 1024} KB)")
            except RuntimeError as e:
                falhas.append(str(e))
                print("ERRO", e, file=sys.stderr)
        if falhas:
            print(f"\n{len(falhas)} descarga(s) falharam; o resto segue.", file=sys.stderr)
    df = pd.DataFrame()
    if step in ("build", "all"):
        df = build(cfg)
    if step == "report":
        f = OUT / "excerpts.jsonl"
        if not f.exists():
            sys.exit("Falta data/processed/excerpts.jsonl: corram primeiro 'python corpus.py build'.")
        df = pd.read_json(f, lines=True)
    if step in ("report", "all"):
        report(cfg, df)
    return 0


if __name__ == "__main__":
    sys.exit(main())
