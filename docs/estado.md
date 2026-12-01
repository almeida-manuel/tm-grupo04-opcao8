# Estado do trabalho (atualizado a 01-12-2026)

Entrega no Blackboard a **04-12** (tolerância até 06-12); apresentação na semana de 07-12.

## Como começar

1. `git pull` e `pip install -r requirements.txt` (inclui o spaCy e o modelo `pt_core_news_sm`).
2. O corpus não está no git (`data/` fica de fora). Duas opções:
   - `python corpus.py all` (descarrega as 123 obras; o Wikisource é lento, cerca de uma hora);
   - **ou** copiar o `excerpts.jsonl` partilhado no Drive do grupo para `data/processed/` (mais rápido).
3. `pytest -q` tem de dar tudo verde (50 testes).

## Feito

| Parte | Onde | Notas |
|---|---|---|
| Corpus: 123 obras, 19 autores (9 PT, 10 BR), 17 124 excertos | `corpus.py`, `corpus.yaml`, `docs/fontes_dados.md` | Gutenberg (74 obras) e Wikisource (49). 104 obras de desenvolvimento, 19 de teste (uma por autor, sorteadas). A 30-11 à noite: *O Bobo* (Herculano) e *O Sacrifício* (Távora) acrescentados ao desenvolvimento e travessões do Wikisource uniformizados (ver `docs/fontes_dados.md`) |
| Validação do início e fim das obras | `docs/validacao_obras.md` | As 103 obras novas foram validadas pelo assistente (falta a revisão das 19 de teste por alguém do grupo) |
| Caracterização (Zipf, rótulos, tabelas) | `caracterizacao.py`, `reports/` | Tabela por autor para o artigo: `reports/tabela_autores.tex` |
| Pré-processamento | `preprocessamento.py`, `reports/preprocessamento.txt` | Rascunho da secção: `artigo/seccoes/preprocessamento.tex` (a rever) |
| Kit da extração de informação | `extracao.py`, `anotacao/` | Falta a anotação à mão (ver abaixo) |
| Demonstração com um documento novo | `demonstracao.py`, `docs/demonstracao.md` | Feita a 01-12: atribui um .txt ou um livro do Gutenberg por votação dos excertos; exemplos e 2 casos de falha preparados no guia. Repetir os exemplos depois de fixar os `MODELOS_TESTE` |
| Vetores do BERT com GPU | `embeddings.py`, `docs/colab_embeddings.md` | Calculados no Colab (Tesla T4) a 30-11: 5 versões, desenvolvimento e teste, 73 430 vetores em 70 min. Depois das mudanças de 30-11 à noite, os excertos novos e os que mudaram (13 005 textos) foram calculados na CPU (ver o guia): 86 544 vetores, verificados com «0 por calcular» nas 10 linhas. Copiar do Drive (pasta `tm`) o `excerpts.jsonl` (91 488 998 bytes) para `data/processed/` e o `bertimbau.npz` (279 710 720 bytes) para `data/processed/embeddings/`, e confirmar com `python embeddings.py todas` (tudo «0 por calcular») |

## Decisões do grupo

- **18-11**: modelos avaliados por obra, nunca por excerto; teste final uma só vez, no fim, com os modelos e a regra
  do modelo principal fixados antes; nomes próprios trocados por `ZZZ`; contrações como estão; grelha de C de 0,01
  a 1000; intervalos de 95 % reamostrando obras; clustering só com o desenvolvimento.
- **30-11**: versão principal do texto = normalizada, sem nomes e **sem acentos**; regra dos pronomes
  (`vel-a` → `vê-la`); validação cruzada com `StratifiedGroupKFold(5)` por obra; BERT nas 5 versões se houver GPU
  (senão só original e principal); medir se o modelo depende da fonte (Gutenberg/Wikisource) olhando para as obras
  da fonte minoritária de cada autor, com a medida fixada antes de correr.
- **01-12**: **corpus congelado** com 123 obras, 19 autores e 17 124 excertos. Não entram mais obras nem autores
  (havia 2 candidatos brasileiros, Raul Pompeia e Monteiro Lobato, que ficam de fora). A partir daqui, nada no
  `corpus.yaml` nem no `corpus.py` muda os excertos.

## Falta

| Tarefa | Quem | Depende de |
|---|---|---|
| Anotar os 100 excertos (um ficheiro cada, ~1 h; regras em `anotacao/LEIA-ME.md`) | os quatro | nada: começar já |
| Correr a classificação (passos 2 a 7; o código já foi adaptado pelo David a 30-11, commit 2185035) e atualizar os `FINALISTAS` | David | o `excerpts.jsonl` e o `bertimbau.npz` de 30-11 à noite, do Drive (já calculados) |
| Clustering no corpus (desenvolvimento) | Domingos | nada |
| Aprovar os modelos do teste e correr o teste uma vez; 30 falhas | todos | a classificação |
| Artigo: rever os rascunhos (Introdução, Dados, Pré-processamento e, desde 01-12, Configuração experimental em `artigo/seccoes/configuracao.tex`, com uma pergunta ao David); escrever Trabalho relacionado (8+ referências verificadas), Metodologia (representações, modelos, extração), Resultados, Discussão, Ética, Conclusões, resumo e anexos | por dividir | os resultados, para as partes de resultados |
| `requirements.lock`, repositório acessível ao docente, comando único da tabela principal | Manuel | o fim |
| Demonstração na apresentação (o script e o guia estão feitos): quem a faz e ensaio | por decidir | os `MODELOS_TESTE` fixados |

## Cuidados

- **Não usar as obras de teste** em nada antes do teste final (nem para ler excertos, nem para escolher modelos).
- Até os vetores do BERT estarem calculados, não mudar no `classificacao.py` as versões do texto (`VERSOES`) nem a
  forma de tirar os nomes: os vetores estão identificados pelo texto exato.
- Os ficheiros grandes (`excerpts.jsonl`, `bertimbau.npz`) partilham-se pelo Drive, nunca pelo git. Usar sempre os
  de 30-11 à noite (17 124 excertos): os anteriores (16 922) já não servem.
- Os ficheiros de anotação (`anotacao/anotacao_*.csv`) continuam válidos: a avaliação usa o texto que está no
  próprio ficheiro, mesmo que o corpus tenha mudado depois.
- Os relatórios em `reports/corpus_inicial/` são do corpus antigo (20 obras): não os citar como resultados atuais.
