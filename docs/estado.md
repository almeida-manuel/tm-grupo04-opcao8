# Estado do trabalho (atualizado a 30-11-2026)

Entrega no Blackboard a **04-12** (tolerância até 06-12); apresentação na semana de 07-12.

## Como começar

1. `git pull` e `pip install -r requirements.txt` (inclui o spaCy e o modelo `pt_core_news_sm`).
2. O corpus não está no git (`data/` fica de fora). Duas opções:
   - `python corpus.py all` (descarrega as 121 obras; o Wikisource é lento, cerca de uma hora);
   - **ou** copiar o `excerpts.jsonl` partilhado no Drive do grupo para `data/processed/` (mais rápido).
3. `pytest -q` tem de dar tudo verde (45 testes).

## Feito

| Parte | Onde | Notas |
|---|---|---|
| Corpus: 121 obras, 19 autores (9 PT, 10 BR), 16 922 excertos | `corpus.py`, `corpus.yaml`, `docs/fontes_dados.md` | Gutenberg (74 obras) e Wikisource (47). 102 obras de desenvolvimento, 19 de teste (uma por autor, sorteadas) |
| Validação do início e fim das obras | `docs/validacao_obras.md` | As 101 obras novas foram validadas pelo assistente (falta a revisão das 19 de teste por alguém do grupo) |
| Caracterização (Zipf, rótulos, tabelas) | `caracterizacao.py`, `reports/` | Tabela por autor para o artigo: `reports/tabela_autores.tex` |
| Pré-processamento | `preprocessamento.py`, `reports/preprocessamento.txt` | Rascunho da secção: `artigo/seccoes/preprocessamento.tex` (a rever) |
| Kit da extração de informação | `extracao.py`, `anotacao/` | Falta a anotação à mão (ver abaixo) |
| Vetores do BERT com GPU | `embeddings.py`, `docs/colab_embeddings.md` | Por calcular (o Colab não tinha GPU a 30-11; Kaggle ou o PC do David) |

## Decisões do grupo

- **18-11**: modelos avaliados por obra, nunca por excerto; teste final uma só vez, no fim, com os modelos e a regra
  do modelo principal fixados antes; nomes próprios trocados por `ZZZ`; contrações como estão; grelha de C de 0,01
  a 1000; intervalos de 95 % reamostrando obras; clustering só com o desenvolvimento.
- **30-11**: versão principal do texto = normalizada, sem nomes e **sem acentos**; regra dos pronomes
  (`vel-a` → `vê-la`); validação cruzada com `StratifiedGroupKFold(5)` por obra; BERT nas 5 versões se houver GPU
  (senão só original e principal); medir se o modelo depende da fonte (Gutenberg/Wikisource) olhando para as obras
  da fonte minoritária de cada autor, com a medida fixada antes de correr.

## Falta

| Tarefa | Quem | Depende de |
|---|---|---|
| Anotar os 100 excertos (um ficheiro cada, ~1 h; regras em `anotacao/LEIA-ME.md`) | os quatro | nada: começar já |
| Vetores do BERT (`python embeddings.py todas`) | David (PC) ou Kaggle | nada |
| Adaptar e correr a classificação (passos 2 a 7) | David | os vetores, para os passos 4, 5 e 7 |
| Clustering no corpus (desenvolvimento) | Domingos | nada |
| Aprovar os modelos do teste e correr o teste uma vez; 30 falhas | todos | a classificação |
| Artigo: atualizar «Dados» (ainda descreve o corpus inicial), Introdução, Trabalho relacionado (8+ referências verificadas), Resultados, Discussão, Ética, anexos | por dividir | os resultados, para as partes de resultados |
| `requirements.lock`, repositório acessível ao docente, comando único da tabela principal | Manuel | o fim |
| Demonstração: classificar um texto novo e mostrar um caso de falha | por decidir | o modelo final |

## Cuidados

- **Não usar as obras de teste** em nada antes do teste final (nem para ler excertos, nem para escolher modelos).
- Até os vetores do BERT estarem calculados, não mudar no `classificacao.py` as versões do texto (`VERSOES`) nem a
  forma de tirar os nomes: os vetores estão identificados pelo texto exato.
- Os ficheiros grandes (`excerpts.jsonl`, `bertimbau.npz`) partilham-se pelo Drive, nunca pelo git.
- Os relatórios em `reports/corpus_inicial/` são do corpus antigo (20 obras): não os citar como resultados atuais.
