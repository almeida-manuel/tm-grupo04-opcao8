r"""Verificação rápida do artigo sem LaTeX: etiquetas, ficheiros \input e chavetas.

Usar quando não há compilador LaTeX à mão:
    python artigo/verificar_tex.py
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
problemas = []
todo = ""
for f in [RAIZ / "artigo.tex", *sorted((RAIZ / "seccoes").glob("*.tex"))]:
    todo += f.read_text(encoding="utf-8") + "\n"

# ficheiros \input e \include que existem
for nome in re.findall(r"\\(?:input|include)\{([^}]*)\}", todo):
    alvo = RAIZ / (nome if nome.endswith(".tex") else nome + ".tex")
    if not alvo.exists():
        problemas.append(f"\\input{{{nome}}}: não existe ({alvo})")

labels = set(re.findall(r"\\label\{([^}]*)\}", todo))
refs = set(re.findall(r"\\(?:ref|autoref|pageref|eqref)\{([^}]*)\}", todo))
for r in sorted(refs - labels):
    problemas.append(f"\\ref{{{r}}}: não há \\label{{{r}}}")
for l in sorted(labels - refs):
    print(f"aviso: \\label{{{l}}} nunca é citado")

# chavetas e parênteses (fora de comentários)
limpo = "\n".join(re.split(r"(?<!\\)%", l)[0] for l in todo.splitlines())
for abre, fecha in (("{", "}"), ("$", "$")):
    if abre == "$":
        n = limpo.count("$")
        if n % 2:
            problemas.append(f"{n} sinais $ (ímpar): matemática por fechar")
    elif limpo.count(abre) != limpo.count(fecha):
        problemas.append(f"{limpo.count(abre)} «{abre}» contra {limpo.count(fecha)} «{fecha}»")

# ambientes emparelhados
for ambiente in set(re.findall(r"\\begin\{(\w+\*?)\}", limpo)):
    n_b, n_e = len(re.findall(r"\\begin\{" + ambiente + r"\}", limpo)), len(re.findall(r"\\end\{" + ambiente + r"\}", limpo))
    if n_b != n_e:
        problemas.append(f"ambiente {ambiente}: {n_b} begin contra {n_e} end")

# tabela: cada linha tem de terminar em \\ (na string python são duas barras).
# Uma linha do fonte pode partir-se em várias: junta-se tudo e olha só para o que há entre `\\`.
for m in re.finditer(r"\\begin\{tabular\}(?:\{[^}]*\})?(.*?)\\end\{tabular\}", limpo, re.DOTALL):
    corpo = m.group(1)
    for nome in ("toprule", "midrule", "bottomrule", "hline", "centering"):
        corpo = corpo.replace("\\" + nome, " ")
    partes = corpo.split(r"\\")
    resto = partes[-1].strip()
    if resto:
        problemas.append("linha de tabela sem \\\\ no fim: ..." + re.sub(r"\s+", " ", resto)[:70])
    if len(partes) < 3:
        problemas.append("tabular sem linhas separadas por \\\\: " + re.sub(r"\s+", " ", corpo)[:60])

citadas = set()
for grupo in re.findall(r"\\cite\w*\*?(?:\[[^\]]*\])*\{([^}]*)\}", limpo):
    citadas |= {c.strip() for c in grupo.split(",")}
bib = (RAIZ / "referencias.bib").read_text(encoding="utf-8")
chaves = set(re.findall(r"@\w+\{([^,]+),", bib))
print(f"{len(chaves)} entradas no .bib, {len(citadas)} chaves citadas")
for c in sorted(citadas - chaves):
    problemas.append(f"\\cite{{{c}}}: sem entrada no referencias.bib")

print(f"\n{len(labels)} etiquetas, {len(refs)} referências cruzadas, "
      f"{len(limpo.splitlines())} linhas de LaTeX")
if problemas:
    print("PROBLEMAS:")
    for p in problemas:
        print("  !", p)
else:
    print("sem problemas de estrutura")
sys.exit(1 if problemas else 0)
