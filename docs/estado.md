# Estado do trabalho (atualizado a 01-12-2026)

Entrega no Blackboard a **04-12** (tolerância até 06-12); apresentação na semana de 07-12.

## Como começar

1. `git pull` e `pip install -r requirements.txt` (inclui o spaCy e o modelo `pt_core_news_sm`).
2. O corpus não está no git (`data/` fica de fora). Duas opções:
   - `python corpus.py all` (descarrega as 123 obras; o Wikisource é lento, cerca de uma hora);
   - **ou** copiar o `excerpts.jsonl` partilhado no Drive do grupo para `data/processed/` (mais rápido).
3. `pytest -q` tem de dar tudo verde (55 testes).
4. `python artigo/verificar_tex.py` (estrutura do artigo) e `python artigo/verificar_referencias.py` (DOIs na Crossref e coerência entre os `\cite` e o `.bib`). A 01-12, depois das últimas mudanças na Discussão, na Ética e no anexo da IA: `pytest` 55 verdes; `verificar_tex` «sem problemas de estrutura» (789 linhas, só o aviso de `\label{sec:introducao}` que não é citado); `verificar_referencias` com rede dá «Problemas: 0», com 11 DOIs confirmadas de 11 e dois avisos de ano (stamatatos09 e koppel09, registados online em 2008, impressos em 2009). Nota: **com `--offline` este script sai sempre com erro** (marca as 11 DOIs como «por confirmar») — é de propósito, para ninguém dar as referências por verificadas sem rede; a versão que fica em `reports/verificacao_referencias.txt` tem de ser a da corrida com rede.

## Feito

| Parte | Onde | Notas |
|---|---|---|
| Corpus: 123 obras, 19 autores (9 PT, 10 BR), 17 124 excertos | `corpus.py`, `corpus.yaml`, `docs/fontes_dados.md` | Gutenberg (74 obras) e Wikisource (49). 104 obras de desenvolvimento, 19 de teste (uma por autor, sorteadas). A 30-11 à noite: *O Bobo* (Herculano) e *O Sacrifício* (Távora) acrescentados ao desenvolvimento e travessões do Wikisource uniformizados (ver `docs/fontes_dados.md`) |
| Validação do início e fim das obras | `docs/validacao_obras.md` | As 103 obras novas foram validadas pelo assistente (falta a revisão das 19 de teste por alguém do grupo) |
| Caracterização (Zipf, rótulos, tabelas) | `caracterizacao.py`, `reports/` | Tabela por autor para o artigo: `reports/tabela_autores.tex` |
| Pré-processamento | `preprocessamento.py`, `reports/preprocessamento.txt` | Rascunho da secção: `artigo/seccoes/preprocessamento.tex` (a rever) |
| Kit da extração de informação | `extracao.py`, `anotacao/` | Falta a anotação à mão (ver abaixo) |
<<<<<<< HEAD
=======
| Trabalho relacionado e referências | `artigo/seccoes/trabalho_relacionado.tex`, `artigo/referencias.bib` | Rascunho com 13 entradas (11 com DOI confirmada na Crossref a 01-12 + RGPD e a Lei da IA, que não têm DOI). Ver `make verificar` |
| Ética e limitações | `artigo/seccoes/etica.tex` | Rascunho a 01-12: domínio público, RGPD, risco mínimo no AI Act, enviesamentos, conteúdo sensível, usos indevidos e limitações. Falta ao grupo rever |
| Análise de falhas (preparada) | `falhas.py`, `artigo/seccoes/discussao.tex` | As categorias foram **fixadas a 01-12** e a regra que escolhe as 30 falhas (sorteio com a semente 20261031, em vez das 30 primeiras por `excerpt_id`) a **05-12**, ambas **antes do teste**; o `falhas.py` recusa correr enquanto o teste não estiver aprovado. Escreve `reports/falhas_teste.{txt,csv}` |
| Declaração de uso de IA (anexo) | `artigo/artigo.tex` (fim), `docs/registo_uso_ia.md` | Diz o que o assistente fez, o que não decidiu, e cinco erros com a verificação que os apanhou (DOI inventadas, nomes a mais na pré-anotação, uma categoria de falha que nenhum script media, datas de domínio público ambíguas, duas mensagens de erro em falta) |
| Demonstração com um documento novo | `demonstracao.py`, `docs/demonstracao.md` | Feita a 01-12: atribui um .txt ou um livro do Gutenberg por votação dos excertos; exemplos e 2 casos de falha preparados no guia. Repetir os exemplos depois de fixar os `MODELOS_TESTE` |
>>>>>>> a5dd2e1aba244d6a6c34758d4c4f6fce84f14c1b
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
<<<<<<< HEAD
| Anotar os 100 excertos (um ficheiro cada, ~1 h; regras em `anotacao/LEIA-ME.md`) | os quatro | nada: começar já |
| Adaptar e correr a classificação (passos 2 a 7) | David | o `excerpts.jsonl` e o `bertimbau.npz` de 30-11 à noite, do Drive (já calculados) |
=======
| Anotar os 100 excertos (um ficheiro cada, ~1 h; regras em `anotacao/LEIA-ME.md`) | os quatro | nada: `anotacao_4.csv` está **pré-anotado** por assistente e à espera de revisão linha a linha (não vale como anotação até ser revista); os outros três estão por anotar. Nota: `python extracao.py avaliar` **não** precisa do `excerpts.jsonl` — lê o texto que vai dentro dos próprios CSV, por isso esta parte pode ser avaliada já, sem esperar pelo corpus |
| Correr a classificação (passos 2 a 7; o código já foi adaptado pelo David a 30-11, commit 2185035) e atualizar os `FINALISTAS` | David | o `excerpts.jsonl` e o `bertimbau.npz` de 30-11 à noite, do Drive (já calculados) |
>>>>>>> a5dd2e1aba244d6a6c34758d4c4f6fce84f14c1b
| Clustering no corpus (desenvolvimento) | Domingos | nada |
| Aprovar os modelos do teste e correr o teste uma vez; 30 falhas | todos | a classificação |
| Artigo: rever os rascunhos já escritos (Introdução, Dados, Pré-processamento, Configuração experimental, Trabalho relacionado, Ética e o esqueleto da Discussão) e escrever as que faltam — Metodologia (representações, modelos, extração), Resultados, Conclusões, resumo e o anexo da avaliação pelos pares | por dividir | os resultados, para as partes de resultados |
| Rever as duas convenções da pré-anotação (títulos de nobreza e direções cartográficas), que o `anotacao/LEIA-ME.md` não decidia | Carlos + quem anota | ver o fim do `anotacao/LEIA-ME.md` |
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
- As categorias de falha (01-12) e a regra que sorteia as 30 falhas (05-12) foram fixadas **antes** do teste, em
  `falhas.py` e em `artigo/seccoes/discussao.tex`. Mudá-las depois de ver as falhas só com o commit à vista e uma
  frase no artigo a dizê-lo. O `falhas.py` recusa correr enquanto `TESTE_APROVADO = False` no `classificacao.py`,
  para que ninguém espreite as previsões do teste.
- Antes de submeter o artigo: `make verificar` (DOI na Crossref + estrutura LaTeX). Nenhuma referência entra no
  `.bib` escrita de memória, muito menos de assistente.
- **Este computador (confirmado a 01-12) não tem LaTeX nem corpus local.** `pdflatex`, `latexmk` e `tectonic`
  não são reconhecidos, e não existe `data/processed/` (logo não há `excerpts.jsonl` nem `bertimbau.npz`). O que
  se consegue verificar aqui é `pytest -q` (55 verdes), `artigo/verificar_tex.py` e o verificador de referências.
  Compilar o PDF e correr a classificação é noutra máquina ou no Overleaf (`artigo/LEIA-ME.md`), e o corpus faz-se
  com `python corpus.py all` ou copiando do Drive (ponto 2 de «Como começar»).
- **Falta meter no git o que foi escrito a 01-12** (`git status --short`): `artigo/referencias.bib`,
  `artigo/seccoes/{discussao,etica,trabalho_relacionado}.tex`, `artigo/verificar_tex.py`,
  `artigo/verificar_referencias.py`, `docs/registo_uso_ia.md`, `falhas.py`, `tests/test_falhas.py` e
  `reports/verificacao_referencias.txt` estão por adicionar; `Makefile`, `anotacao/LEIA-ME.md`,
  `anotacao/anotacao_4.csv`, `artigo/LEIA-ME.md`, `artigo/artigo.tex`, `artigo/seccoes/introducao.tex`,
  `classificacao.py`, `docs/estado.md`, `extracao.py`, `reports/LEIA-ME.md` e `.gitignore` estão modificados. O
  `.gitignore` deixava o `docs/registo_uso_ia.md` de fora — já não deixa, porque o anexo B do artigo aponta para
  esse ficheiro e uma entrega sem ele ficava com uma promessa vazia.
