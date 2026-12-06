# Relatórios

Tudo o que está aqui é gerado pelos scripts: não editar à mão (as tabelas `.tex` entram diretamente no artigo).
Estado a 05-12-2026: corpus de 123 obras, 19 autores, 17 124 excertos. O teste final foi corrido uma única vez a 05-12-2026, depois do commit que aprovou os modelos (8aa1c96); não se volta a correr.

| Ficheiro | O que é | Gerado por | Estado |
|---|---|---|---|
| `obras.csv`, `autores.csv`, `primeiros_ultimos.txt` | Uma linha por obra e por autor; início e fim de cada obra depois da limpeza (para validar os marcadores) | `python corpus.py report` | atual |
| `caracterizacao.txt`, `distribuicao.csv`, `figuras/distribuicao.png`, `figuras/zipf.png` | Caracterização do corpus: excertos por autor e conjunto, desequilíbrio, lei de Zipf, cabeça e cauda | `python caracterizacao.py` | atual |
| `tabela_obras.csv`, `tabela_obras.tex` | Uma linha por obra (tipo, datas, excertos, grafia antiga): anexo ou material suplementar | `python caracterizacao.py` | atual |
| `tabela_autores.csv`, `tabela_autores.tex` | Uma linha por autor (país, obras, excertos, fontes, obra de teste): para o corpo do artigo | `python caracterizacao.py` | atual |
| `preprocessamento.txt`, `tabela_vocabulario.csv`, `tabela_vocabulario.tex` | Efeito de cada decisão do pré-processamento no vocabulário, com exemplos | `python preprocessamento.py` | atual |
| `classificacao_passo1.txt` a `classificacao_passo7_embeddings.txt` | Os 7 passos da classificação, só no desenvolvimento | `python classificacao.py` (um passo: `python classificacao.py 5`) | atual (passos 1 a 4, 6 e 7 a 04-12-2026; passo 5, o custo, a 05-12-2026 num portátil sem GPU, sozinho) |
| `extracao.txt` | Extração de informação: os dois sistemas contra a anotação | `python extracao.py avaliar` | atual (06-12): 100 excertos anotados; o `anotacao_4.csv` é a pré-anotação de assistente revista pelo Carlos, e a concordância separa os pares com ele (ver `anotacao/LEIA-ME.md`) |
| `classificacao_teste.txt`, `previsoes_teste.csv` | O teste final, corrido uma só vez: métricas com IC, F1 por autor, matrizes de confusão, país; uma linha por excerto de teste com as previsões dos 3 modelos | `python classificacao.py teste` | atual (05-12-2026); **não voltar a correr** |
| `tabela_teste.tex`, `tabela_teste_autores.tex`, `figuras/matriz_confusao_teste.png` | Tabelas e figura do teste para o artigo, calculadas a partir de `previsoes_teste.csv` (não treinam nada) | `python tabelas_teste.py` | atual |
| `falhas_teste.txt`, `falhas_teste.csv` | As 30 falhas do teste final e os 30 certos de referência, nas categorias fixadas antes do teste, comparados com todos os errados e todos os certos | `python falhas.py` | atual (05-12-2026, com a correção da linha de referência: ver o cabeçalho do `falhas.py`) |
| `verificacao_referencias.txt` | Cada DOI do `artigo/referencias.bib` confirmada na Crossref e a coerência entre os `\cite` do texto e o `.bib` | `python artigo/verificar_referencias.py` | atual (11 DOI confirmadas a 01-12-2026; as 2 fontes legais não têm DOI, são URLs do EUR-Lex) |
| `corpus_inicial/` | Resultados da classificação no corpus inicial (20 obras, 5 autores) | versões anteriores | arquivo, ver o LEIA-ME dessa pasta |
