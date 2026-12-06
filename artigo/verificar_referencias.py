"""Verifica as referências do artigo antes de o artigo ser submetido.

Faz três coisas:
  1. confirma cada DOI do referencias.bib na API da Crossref (existência, título e ano);
  2. procura entradas do .bib que ninguém cita e citações sem entrada no .bib;
  3. escreve o resultado em reports/verificacao_referencias.txt.

Uso:
    python artigo/verificar_referencias.py             # com rede (confirma as DOI)
    python artigo/verificar_referencias.py --offline    # sem rede: só estrutura e chaves

Sai com código diferente de zero quando há um problema, para poder ser verificação
automática (`make verificar`). Porque é que este script existe: o assistente de IA que ajudou a
escrever os rascunhos propôs DOI escritas de memória e algumas não correspondiam aos artigos
(anexo do artigo sobre o uso de assistentes de IA). Nenhuma referência entra no .bib sem passar por aqui.
"""
from __future__ import annotations

import difflib
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BIB = RAIZ / "artigo" / "referencias.bib"
TEXTOS = [RAIZ / "artigo" / "artigo.tex", *sorted((RAIZ / "artigo" / "seccoes").glob("*.tex"))]
RELATORIO = RAIZ / "reports" / "verificacao_referencias.txt"
USER_AGENT = "IIA-G4-verificar-referencias/1.0 (trabalho de curso, Universidade do Minho)"
CAMPOS = ("title", "author", "year", "doi", "url")
CITAR = re.compile(r"\\(?:cite|citep|citet|citeauthor|citeyear|parencite|autocite)\w*\*?"
                   r"(?:\[[^\]]*\])*\{([^}]*)\}")


def limpa_tex(texto: str) -> str:
    """Tira os comentários LaTeX (de um % não escapado até ao fim da linha)."""
    linhas = [re.split(r"(?<!\\)%", l)[0] for l in texto.splitlines()]
    return "\n".join(linhas).replace("\\%", "%")


def ler_bib(texto: str) -> list[dict]:
    """As entradas do .bib como [{chave, tipo, campo: valor}]. Parser de nível de chaveta."""
    entradas, i = [], 0
    while True:
        i = texto.find("@", i)
        if i < 0:
            return entradas
        abre = texto.find("{", i)
        if abre < 0:
            return entradas
        nivel, j = 1, abre + 1
        while j < len(texto) and nivel:
            if texto[j] == "{":
                nivel += 1
            elif texto[j] == "}":
                nivel -= 1
            j += 1
        corpo = texto[abre + 1:j - 1]
        tipo = texto[i + 1:abre].strip().lower()
        chave, _, resto = corpo.partition(",")
        entrada = {"tipo": tipo, "chave": chave.strip(), "linha": texto[:i].count("\n") + 1}
        for campo in CAMPOS:
            m = re.search(campo + r"\s*=\s*(.+?),?\s*$", resto, re.IGNORECASE | re.MULTILINE)
            valor = m.group(1).strip().strip(",").strip() if m else ""
            entrada[campo] = re.sub(r"\s+", " ", valor.strip("{}").strip("\"'"))
        entradas.append(entrada)
        i = j


def citadas() -> dict[str, list[int]]:
    """Chaves citadas nos .tex -> as linhas em que aparecem."""
    achadas: dict[str, list[int]] = {}
    for ficheiro in TEXTOS:
        if not ficheiro.exists():
            continue
        for n, linha in enumerate(limpa_tex(ficheiro.read_text(encoding="utf-8")).splitlines(), 1):
            for grupo in CITAR.findall(linha):
                for chave in grupo.split(","):
                    achadas.setdefault(chave.strip(), []).append(n)
    return achadas


def sem_latex(texto: str) -> str:
    """Texto comparável: minúsculas, sem comandos LaTeX, sem acentos, sem pontuação."""
    t = re.sub(r"\\[a-zA-Z]+\{([^{}]*)\}", r"\1", texto)
    t = re.sub(r"\\[a-zA-Z]+", " ", t)
    t = t.replace("{", "").replace("}", "").replace("\\", "")
    t = unicodedata.normalize("NFD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", t.lower())


def crossref(doi: str, tempo: int = 30) -> dict:
    """O registo da Crossref para uma DOI, ou exceção (404 quando a DOI não existe)."""
    pedido = urllib.request.Request(f"https://api.crossref.org/works/{doi}",
                                    headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(pedido, timeout=tempo) as resposta:
        return json.load(resposta)["message"]


def compara(entrada: dict, dados: dict) -> list[str]:
    """O que a Crossref diz contra o que está escrito no .bib (título e ano)."""
    avisos = []
    titulo = (dados.get("title") or [""])[0]
    semelhanca = difflib.SequenceMatcher(None, sem_latex(entrada["title"]), sem_latex(titulo)).ratio()
    if semelhanca < 0.80:
        avisos.append(f"TÍTULO diferente na Crossref (semelhança {semelhanca:.2f}): «{titulo}»")
    ano_api = ((dados.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    m = re.search(r"\d{4}", entrada["year"])
    ano = int(m.group()) if m else None
    if ano and ano_api and abs(ano - ano_api) > 1:
        avisos.append(f"ANO diferente: no .bib {ano}, na Crossref {ano_api}")
    elif ano and ano_api and ano != ano_api:
        avisos.append(f"ano do .bib {ano}, da Crossref {ano_api} (registrado online antes do impresso)")
    return avisos


def url_viva(url: str, tempo: int = 30) -> str:
    """Código HTTP do URL de uma entrada sem DOI (as fontes oficiais não têm DOI)."""
    pedido = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(pedido, timeout=tempo) as resposta:
            return str(resposta.status)
    except urllib.error.HTTPError as exc:
        return f"HTTP {exc.code}"
    except Exception:  # sem rede, DNS ou certificado
        return "sem ligação"


def main() -> int:
    offline = "--offline" in sys.argv
    if not BIB.exists():
        print(f"Falta {BIB}", file=sys.stderr)
        return 1
    entradas = ler_bib(BIB.read_text(encoding="utf-8"))
    chaves = [e["chave"] for e in entradas]
    repetidas = sorted({c for c in chaves if chaves.count(c) > 1})
    uso = citadas()
    nunca_citadas = [c for c in chaves if c not in uso]
    sem_entrada = sorted(c for c in uso if c not in chaves)

    linhas = [f"Verificação de referências (artigo/verificar_referencias.py) em {date.today().isoformat()}",
              "MODO --offline: nenhuma DOI foi confirmada. Não dar as referências por verificadas."
              if offline else "Cada DOI foi pedida à API da Crossref e conferida com o que está no .bib",
              f"{len(entradas)} entradas em {BIB.name}; tex lidos: "
              f"{', '.join(f.name for f in TEXTOS if f.exists())}", ""]
    erros, avisos, confirmadas, por_confirmar = [], [], [], []

    for e in entradas:
        inicio = f"  {e['chave']:<16} {e['doi'] or '(sem DOI)'}"
        if not e["doi"]:
            estado = "sem DOI"
            if not offline and e["url"]:
                codigo = url_viva(e["url"])
                estado += f", URL respondeu {codigo}"
                if not codigo.startswith("2"):
                    avisos.append(f"{e['chave']}: URL respondeu {codigo} ({e['url']})")
            elif not e["url"]:
                avisos.append(f"{e['chave']}: sem DOI e sem URL, não há como confirmar")
            linhas.append(inicio + f" -> {estado}; fonte oficial, conferir à mão")
            continue
        if offline:
            por_confirmar.append(e["chave"])
            linhas.append(inicio + " -> por confirmar (--offline)")
            continue
        try:
            dados = crossref(e["doi"])
        except urllib.error.HTTPError as exc:
            erros.append(f"{e['chave']}: DOI {e['doi']} devolve HTTP {exc.code} na Crossref")
            linhas.append(inicio + f" -> DOI NÃO ENCONTRADA (HTTP {exc.code})")
            continue
        except Exception as exc:
            por_confirmar.append(e["chave"])
            linhas.append(inicio + f" -> sem rede ({type(exc).__name__})")
            continue
        problemas = compara(e, dados)
        for p in problemas:
            (erros if p.startswith(("ANO", "TÍTULO")) else avisos).append(f"{e['chave']}: {p}")
        confirmadas.append(e["chave"])
        linhas.append(inicio + " -> " + ("; ".join(problemas) if problemas else "OK"))

    linhas += ["",
               f"DOI confirmadas na Crossref: {len(confirmadas)} de {sum(1 for e in entradas if e['doi'])}",
               f"Citações nos .tex: {sum(len(v) for v in uso.values())} ocorrências de {len(uso)} chaves",
               f"Citações sem entrada no .bib: {', '.join(sem_entrada) if sem_entrada else '-'}",
               f"Entradas do .bib nunca citadas: {', '.join(nunca_citadas) if nunca_citadas else '-'}",
               f"Chaves repetidas no .bib: {', '.join(repetidas) if repetidas else '-'}",
               f"DOI por confirmar (sem rede): {', '.join(por_confirmar) if por_confirmar else '-'}", ""]

    erros += [f"citada no texto, sem entrada no .bib: {c}" for c in sem_entrada]
    erros += [f"chave repetida no .bib: {c}" for c in repetidas]
    erros += [f"DOI por confirmar, a verificação está incompleta: {c}" for c in por_confirmar]
    linhas.append(f"Problemas: {len(erros)}")
    linhas += [f"  ! {e}" for e in erros] or ["  (nenhum)"]
    if nunca_citadas:
        avisos.append("entradas nunca citadas: ou falta o \\cite no texto, são para uma secção por "
                      "escrever, ou sobram no .bib")
    if avisos:
        linhas += ["", "Avisos (não falham a verificação):"] + [f"  ? {a}" for a in avisos]

    texto = "\n".join(linhas) + "\n"
    RELATORIO.parent.mkdir(exist_ok=True)
    RELATORIO.write_text(texto, encoding="utf-8", newline="\n")
    print(texto)
    print(f"escrito em {RELATORIO}")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())


