# Relatórios

Tudo o que está aqui é gerado pelos scripts: não editar à mão (as tabelas `.tex` entram diretamente no artigo).
Estado a 30-11-2026 (noite): corpus de 123 obras, 19 autores, 17 124 excertos.

| Ficheiro | O que é | Gerado por | Estado |
|---|---|---|---|
| `obras.csv`, `autores.csv`, `primeiros_ultimos.txt` | Uma linha por obra e por autor; início e fim de cada obra depois da limpeza (para validar os marcadores) | `python corpus.py report` | atual |
| `caracterizacao.txt`, `distribuicao.csv`, `figuras/distribuicao.png`, `figuras/zipf.png` | Caracterização do corpus: excertos por autor e conjunto, desequilíbrio, lei de Zipf, cabeça e cauda | `python caracterizacao.py` | atual |
| `tabela_obras.csv`, `tabela_obras.tex` | Uma linha por obra (tipo, datas, excertos, grafia antiga): anexo ou material suplementar | `python caracterizacao.py` | atual |
| `tabela_autores.csv`, `tabela_autores.tex` | Uma linha por autor (país, obras, excertos, fontes, obra de teste): para o corpo do artigo | `python caracterizacao.py` | atual |
| `preprocessamento.txt`, `tabela_vocabulario.csv`, `tabela_vocabulario.tex` | Efeito de cada decisão do pré-processamento no vocabulário, com exemplos | `python preprocessamento.py` | atual |
| `classificacao_passo*.txt` | Os 7 passos da classificação | `python classificacao.py` | **por gerar** no corpus novo |
| `extracao.txt` | Extração de informação: os dois sistemas contra a anotação à mão | `python extracao.py avaliar` | **por gerar** (falta a anotação) |
| `classificacao_teste.txt`, `previsoes_teste.csv` | O teste final, corrido uma só vez | `python classificacao.py teste` | **por gerar** (bloqueado até o grupo aprovar) |
| `corpus_inicial/` | Resultados da classificação no corpus inicial (20 obras, 5 autores) | versões anteriores | arquivo, ver o LEIA-ME dessa pasta |
