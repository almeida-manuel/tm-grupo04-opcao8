# Artigo (LaTeX, modelo LNCS)

- `artigo.tex`: ficheiro principal. Cada secção longa fica em `seccoes/` e entra com `\input`.
- As tabelas e figuras são lidas de `../reports/` (por exemplo, `reports/tabela_obras.tex` e
  `reports/figuras/zipf.png`). Para as atualizar, correr outra vez o script que as gera
  (`python caracterizacao.py`), nunca editá-las à mão.
- `llncs.cls` e `splncs04.bst`: classe e estilo bibliográfico da Springer para LNCS, versão 2.26
  (25-02-2025), obtidos do CTAN (<https://ctan.org/pkg/llncs>). Copyright (c) 1996-2025 Springer,
  distribuídos sob a licença CC BY 4.0.

## Compilar

Na pasta `artigo/`, com uma distribuição de LaTeX (por exemplo, MiKTeX em Windows ou TeX Live):

```
pdflatex artigo.tex
pdflatex artigo.tex
```

Duas vezes, para as referências cruzadas. Quando houver referências: `pdflatex`, `bibtex artigo`, `pdflatex`,
`pdflatex`. Também se pode compilar no Overleaf, carregando a pasta `artigo/` e a pasta `reports/` com a mesma
estrutura de pastas do repositório.
