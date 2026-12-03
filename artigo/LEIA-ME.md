# Artigo (LaTeX, modelo LNCS)

- `artigo.tex`: ficheiro principal. Cada secção longa fica em `seccoes/` e entra com `\input`.
- As tabelas e figuras são lidas de `../reports/` (por exemplo, `reports/tabela_obras.tex` e
  `reports/figuras/zipf.png`). Para as atualizar, correr outra vez o script que as gera
  (`python caracterizacao.py`), nunca editá-las à mão.
- `llncs.cls` e `splncs04.bst`: classe e estilo bibliográfico da Springer para LNCS, versão 2.26
  (25-02-2025), obtidos do CTAN (<https://ctan.org/pkg/llncs>). Copyright (c) 1996-2025 Springer,
  distribuídos sob a licença CC BY 4.0.

## Verificar antes de submeter

Sem LaTeX instalado, `python artigo/verificar_tex.py` apanha o grosso dos erros de estrutura: `\input` de
ficheiros que não existem, `\ref` sem `\label`, chavetas e `$` por fechar, ambientes desemparelhados,
linhas de tabela sem `\\` e `\cite` sem entrada no `.bib`. Faz parte do `make verificar`, que corre também o
verificador das referências:

```
make verificar         # DOI na Crossref (artigo/verificar_referencias.py) + estrutura LaTeX
python artigo/verificar_referencias.py --offline   # sem rede: só chaves e citações
```

O relatório fica em `reports/verificacao_referencias.txt`. Sai com código diferente de zero se houver um
problema, por isso serve como verificação automática. **Com `--offline` sai sempre com código 1**: sem rede
nenhuma DOI fica confirmada, e o script marca as 11 como «por confirmar» de propósito, para que ninguém dê
as referências por verificadas num computador sem internet — o `make verificar` usa a corrida com rede, e é
essa que escreve o relatório. As duas entradas sem DOI (o RGPD e a Lei da IA) são fontes oficiais do
EUR-Lex: não têm DOI, e o verificador pede só que o URL responda e que alguém as confira à mão.

O `verificar_tex.py` imprime avisos (por exemplo, um `\label` que ninguém cita) sem falhar: só os «PROBLEMAS»
contam. A 01-12-2026 deu «sem problemas de estrutura» (789 linhas, 17 etiquetas, 16 referências cruzadas,
13 entradas no `.bib` e as 13 citadas); o único aviso é `\label{sec:introducao}`, que se vai citar quando a
secção dos Resultados estiver escrita.

## Secções

| Ficheiro | Estado a 01-12-2026 |
|---|---|
| `seccoes/introducao.tex` | rascunho, com o resultado principal por completar depois do teste |
| `seccoes/trabalho_relacionado.tex` | rascunho com as 13 referências do `.bib` |
| `seccoes/dados.tex` | rascunho (usa `reports/tabela_autores.tex`) |
| `seccoes/preprocessamento.tex` | rascunho, a rever pelo responsável |
| `seccoes/configuracao.tex` | rascunho, com uma pergunta em aberto ao David |
| `seccoes/discussao.tex` | **esqueleto**: as categorias de falha e a regra que escolhe as 30 falhas estão fixadas e explicadas (foram escritas antes do teste); tudo o que depende de números está marcado `A COMPLETAR (teste)` |
| `seccoes/etica.tex` | rascunho completo, a rever pelo grupo |
| Resultados, Metodologia (representações/modelos/extração), Conclusões, resumo e anexo da avaliação pelos pares | por escrever |

O anexo «Declaração de utilização de assistentes de IA» está no fim do `artigo.tex`: diz o que o assistente
fez, o que não decidiu, e os cinco casos em que errou (referências com DOI erradas, nomes a mais na
pré-anotação, uma categoria de falha que nenhum código media, datas ambíguas e duas mensagens de erro em
falta) e como deram por isso. O detalhe está em `docs/registo_uso_ia.md`, que **tem de ir no repositório
entregue** (o `.gitignore` já o não ignora): sem esse ficheiro, o anexo ficava a apontar para nada.

## Compilar

**Confirmado a 01-12-2026: neste computador não há LaTeX** — `pdflatex`, `latexmk` e `tectonic` não são
reconhecidos. O `verificar_tex.py` é só uma verificação de estrutura; **não substitui uma compilação**, e o
PDF da entrega ainda não foi visto por ninguém. Compilar no Overleaf (ponto seguinte) ou noutro computador
com TeX antes de submeter, e confirmar duas coisas que o verificador não vê: se o artigo cabe nas 25 páginas
sem referências e se as tabelas de `../reports/` entram todas.

Na pasta `artigo/`, com uma distribuição de LaTeX (por exemplo, MiKTeX em Windows ou TeX Live):

```
pdflatex artigo.tex
pdflatex artigo.tex
```

Duas vezes, para as referências cruzadas. Quando houver referências: `pdflatex`, `bibtex artigo`, `pdflatex`,
`pdflatex`. Também se pode compilar no Overleaf, carregando a pasta `artigo/` e a pasta `reports/` com a mesma
estrutura de pastas do repositório.
