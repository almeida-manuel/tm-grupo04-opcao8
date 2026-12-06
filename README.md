# Grupo 04 — Opção 8: atribuição de autoria literária (Text Mining, IIA 2026/27)

Atribuir o excerto de uma obra nunca vista ao seu autor, e medir até que ponto a atribuição resiste à remoção dos
nomes de personagens e da ortografia da edição. Corpus: 123 obras de ficção em prosa de 19 autores de língua
portuguesa (9 portugueses e 10 brasileiros, séc. XIX e início do XX), do Projeto Gutenberg e do Wikisource, cortadas
em 17 124 excertos de cerca de 400 palavras. A divisão é **por obra**: uma obra inteira de cada autor, sorteada com
semente fixa, é o teste final. Os textos **não** estão no repositório: o `corpus.py` descarrega-os.

## Instalação numa máquina limpa

Python 3.14 (foi o usado; o `requirements.lock` foi gerado em Windows 11, sem GPU).

```bash
git clone https://github.com/almeida-manuel/tm-grupo04-opcao8.git
cd tm-grupo04-opcao8
python -m venv .venv
.venv\Scripts\activate            # Windows; em Linux/macOS: source .venv/bin/activate
pip install -r requirements.lock  # versões exatas do ambiente do teste final (torch para CPU)
```

Em Linux/macOS, ou se o `requirements.lock` não instalar, `pip install -r requirements.txt` instala as versões
mínimas. O modelo do spaCy (`pt_core_news_sm`) vem com o `requirements.txt`; o BERTimbau (cerca de 450 MB) e os
dados do NLTK descarregam-se sozinhos na primeira execução, para `data/`.

## Reproduzir a tabela principal do artigo (comando único)

```bash
python reproduzir.py
```

Corre `python corpus.py all` (descarrega e prepara o corpus, cerca de 1 hora: o Wikisource é lento),
`python classificacao.py teste` (treina os três modelos aprovados no desenvolvimento e avalia-os nas 19 obras de
teste; os vetores do BERTimbau levam cerca de 4 horas na CPU ou 15 minutos numa GPU) e `python tabelas_teste.py`.
No fim diz se `reports/tabela_teste.tex` ficou igual à do artigo. As sementes estão fixadas no código.

- O teste final foi corrido pelo grupo **uma única vez**, a 05-12-2026 (`reports/classificacao_teste.txt`). Este
  comando serve para confirmar os números, não para escolher modelos.
- O Wikisource é editável: se uma página mudou depois de 30-11-2026, alguns excertos mudam. Para confirmar que o
  corpus é o mesmo, comparar as contagens de cada obra com `reports/obras.csv`.
- Se o gutenberg.org não responder, o `corpus.py` usa o espelho oficial gutenberg.pglaf.org (os mesmos ficheiros).

## Estrutura do repositório

```
corpus.py, corpus.yaml     1. corpus: descarga, limpeza, normalização, excertos (corpus.yaml: obras e marcadores)
caracterizacao.py          2. caracterização do corpus (distribuição dos rótulos, lei de Zipf)
preprocessamento.py        3. efeito de cada decisão do pré-processamento no vocabulário
embeddings.py              4. vetores do BERTimbau (representação alternativa ao TF-IDF)
classificacao.py           5. classificação por obra, ablação, custo, explicabilidade e teste final
clustering/                6. agrupamento: clustering.py (KMeans, DBSCAN, HDBSCAN) e examples.ipynb (no corpus)
extracao.py, anotacao/     7. extração de nomes de pessoas e lugares, avaliada em 100 excertos anotados à mão
falhas.py, tabelas_teste.py   análise das falhas e tabelas do teste (só leem as previsões guardadas)
demonstracao.py            atribui um documento novo (demonstração da apresentação)
reproduzir.py              comando único da tabela principal
entrega.py                 monta o ZIP da entrega a partir do último commit e do PDF do artigo
src/download_data.py       opcional: dados já processados a partir do Kaggle (precisa de conta e credenciais)
reports/                   resultados: relatórios .txt, tabelas .csv/.tex, figuras e previsões do teste
artigo/                    artigo em LaTeX (modelo LNCS); tabelas e figuras lidas de ../reports/
apresentacao/              diapositivos da apresentação
tests/                     testes (pytest), com texto sintético e sem rede
Projeto IIA/               tentativa anterior, posta de lado, com a Biblioteca Nacional Digital (secção Dados
                           do artigo): cadernos e resultados; não faz parte do pipeline nem dos resultados
```

Em `reports/`, os resultados principais são `classificacao_teste.txt`, `tabela_teste.tex` e `previsoes_teste.csv`
(teste final), `classificacao_passo1.txt` a `passo7` (desenvolvimento), `falhas_teste.txt` e `extracao.txt`. A
pasta `reports/corpus_inicial/` guarda os resultados do primeiro corpus (20 obras de 5 autores), citados no artigo
como comparação; não são os resultados atuais.

## Correr cada passo

| Passo | Comando | Escreve |
|---|---|---|
| Corpus | `python corpus.py all` (ou `download`, `build`, `report`) | `data/processed/excerpts.jsonl`, `reports/obras.csv`, `primeiros_ultimos.txt` |
| Caracterização | `python caracterizacao.py` | `reports/caracterizacao.txt`, tabelas, `figuras/` |
| Pré-processamento | `python preprocessamento.py` | `reports/preprocessamento.txt`, `tabela_vocabulario.*` |
| Embeddings | `python embeddings.py todas` (melhor com GPU) | `data/processed/embeddings/` |
| Classificação | `python classificacao.py` (ou só alguns passos: `python classificacao.py 4 5`) | `reports/classificacao_passo*.txt` |
| Agrupamento | abrir `clustering/examples.ipynb` e correr as células | no caderno |
| Extração | `python extracao.py avaliar` | `reports/extracao.txt` |
| Falhas e tabelas do teste | `python falhas.py`, `python falhas_analise.py` e `python tabelas_teste.py` | `reports/falhas_teste.*`, `falhas_analise.txt`, `tabela_teste*.tex`, matriz de confusão |
| Testes | `pytest -q` | -- |

Todos os passos depois do corpus precisam de `data/processed/excerpts.jsonl`. O `python corpus.py report` tem de
dar OK em todas as verificações. Com `make` há atalhos para cada passo (ver o `Makefile`).

## Demonstração: um documento novo

```bash
python demonstracao.py texto.txt              # o documento num ficheiro de texto (UTF-8)
python demonstracao.py --gutenberg 29740      # ou o número de um livro do Gutenberg (descarrega-o)
python demonstracao.py texto.txt --modelo 3   # outro dos modelos do teste (1 = o principal)
```

O documento passa pelo mesmo caminho que o corpus (limpeza, excertos, ortografia normalizada, nomes trocados por
`ZZZ`, sem acentos). Cada excerto vota num autor e o documento fica com o mais votado. O modelo é treinado só com o
desenvolvimento (cerca de 1 min da primeira vez; depois fica em `data/processed/`). Exemplos fora do corpus:

| Documento | Gutenberg | Autor real | Resultado |
|---|---|---|---|
| *A Neta do Arcediago* | 29740 | Camilo | Camilo, 122 de 129 excertos (95 %) |
| *Voltareis, ó Christo?* | 25844 | Camilo | Camilo, 12 de 12 (100 %) |
| *O Arrependimento* | 23346 | Camilo | **falha**: Franklin Távora, 4 de 9 (44 %); texto curto e votação dividida |
| *Os Pobres* | 20841 | Raul Brandão (fora dos 19) | **falha**: Eça, 43 de 104 (41 %); o modelo escolhe sempre um dos 19 |

## Anotação da extração de informação

`anotacao/anotacao_1.csv` a `anotacao_4.csv` (separador `;`, UTF-8): 100 excertos de desenvolvimento (5 de cada autor
e mais 5), sorteados por `python extracao.py amostra`. Os ficheiros 1 a 3 foram anotados à mão; o 4 foi pré-anotado
por um assistente de IA e revisto por um elemento do grupo (`PRE_ANOTADOS` no `extracao.py`: conta à parte na
concordância). Três excertos de cada ficheiro foram anotados também noutro, para medir a concordância. Regras:

- **pessoas**: personagens e pessoas reais com nome próprio, apelido ou alcunha usada como nome, só o nome, sem
  títulos («D. Luiza» → `Luiza`). Não contam *Deus*, *Nosso Senhor*, cargos sem nome nem gentílicos.
- **locais**: cidades, países, regiões, rios, serras, ruas e praças com nome próprio («rua do Ouvidor» → `Ouvidor`).
  Não contam instituições, empresas, títulos de livros ou jornais nem lugares sem nome próprio.
- Cada nome uma vez por excerto, como está no texto; `-` quando não há nenhum. Um topónimo que é a única forma de
  nomear uma pessoa («o abade de Priscos») vai para pessoas.

A avaliação conta palavra a palavra («João da Ega» vale `João` e `Ega`) e compara a regra que troca os nomes por
`ZZZ` com o reconhecimento de entidades do spaCy.

## Artigo

O artigo está em `artigo/` (LaTeX, classe LNCS da Springer, versão 2.26, do CTAN, licença CC BY 4.0). Para
compilar (por exemplo no Overleaf): carregar as pastas `artigo/` e `reports/` e compilar `artigo/artigo.tex` com
pdfLaTeX e BibTeX. As tabelas e figuras são lidas de `reports/`: atualizam-se correndo outra vez os scripts, nunca
à mão. `python artigo/verificar_referencias.py` confirma cada DOI na Crossref e `python artigo/verificar_tex.py`
verifica a estrutura do LaTeX sem o compilar.

## Entrega

`python entrega.py caminho/para/artigo.pdf` escreve `../TM-GRUPO04-OPCAO8.zip`, fora do repositório: o PDF do
artigo, todos os ficheiros que estão no git no último commit e um `ENTREGA.txt` com o commit. Os dados (`data/`)
ficam de fora. Recusa montar o ZIP se houver alterações por gravar no git.
