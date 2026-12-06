# Grupo 04 — Opção 8: atribuição de autoria literária (Text Mining, IIA 2026/27)

Corpus de ficção em prosa de 19 autores de língua portuguesa (séc. XIX e início do XX), com 123 obras do Projeto
Gutenberg e do Wikisource em português: 9 portugueses (Eça de Queirós, Camilo Castelo Branco, Júlio Dinis,
Alexandre Herculano, Fialho de Almeida, Alberto Pimentel, Pinheiro Chagas, Ana de Castro Osório, Teixeira de
Queirós) e 10 brasileiros (Machado de Assis, José de Alencar, Aluísio Azevedo, Joaquim Manuel de Macedo, Bernardo
Guimarães, Lima Barreto, Franklin Távora, Coelho Neto, Adolfo Caminha, Júlia Lopes de Almeida). Os textos **não** estão
no repositório: o script descarrega-os.

## Reproduzir a tabela principal do artigo

A tabela principal é a do teste final (Tabela «Teste final», `reports/tabela_teste.tex`). Com Python 3.14:

```bash
pip install -r requirements.lock   # as versões exatas do ambiente onde o teste correu
python reproduzir.py               # corpus -> teste final -> tabela; no fim diz se a tabela ficou igual
```

O `reproduzir.py` corre `python corpus.py all`, `python classificacao.py teste` e `python tabelas_teste.py`. As
sementes estão fixadas no código. Demora: cerca de 1 hora a descarregar e preparar o corpus (o Wikisource é lento)
e cerca de 4 horas a calcular os vetores do BERTimbau sem GPU (cerca de 15 minutos com GPU); o resto são minutos.
Dois cuidados:

- O Wikisource é editável: se uma página tiver sido corrigida depois de 30-11-2026, alguns excertos mudam. Para
  ver se o corpus é o mesmo, comparar o número de excertos e de palavras de cada obra com `reports/obras.csv`.
- Se o gutenberg.org não responder, o `corpus.py` usa o espelho oficial gutenberg.pglaf.org (os mesmos ficheiros).

Para o grupo: o teste final foi corrido uma única vez (05-12-2026). O `reproduzir.py` serve para um leitor externo
confirmar os números, não para escolher nada.

## Mapa do repositório

Os scripts estão na raiz, pela ordem do pipeline; cada um lê o corpus e escreve em `reports/`.

| Passo | Script | O que faz | Resultado |
|---|---|---|---|
| 1 | `corpus.py` + `corpus.yaml` | Descarrega as obras, limpa, normaliza e corta em excertos | `data/processed/excerpts.jsonl` (fora do git), `reports/obras.csv` |
| 2 | `caracterizacao.py` | Caracteriza o corpus (rótulos, Zipf, obras, autores) | `reports/caracterizacao.txt`, tabelas, figuras |
| 3 | `preprocessamento.py` | Mede o efeito de cada decisão do pré-processamento no vocabulário | `reports/preprocessamento.txt`, `tabela_vocabulario` |
| 4 | `embeddings.py` | Vetores do BERTimbau (representação alternativa) | `data/processed/embeddings/` (fora do git) |
| 5 | `classificacao.py` | Classificação por obra, ablação, custo, teste final | `reports/classificacao_*.txt` |
| 6 | `clustering/` | Agrupamento (KMeans, DBSCAN, HDBSCAN; classe `ClusterComparison` em `clustering.py`) | `clustering/examples.ipynb` |
| 7 | `extracao.py` + `anotacao/` | Extração de nomes de pessoas e lugares, avaliada em 100 excertos anotados à mão | `reports/extracao.txt` |
| 8 | `demonstracao.py` | Atribui um documento novo a um dos 19 autores (demonstração da apresentação) | no ecrã |
| 9 | `falhas.py`, `tabelas_teste.py` | Análise das falhas do teste e tabelas/figura do teste para o artigo (só leem as previsões guardadas) | `reports/falhas_teste.*`, `reports/tabela_teste*.tex` |
| -- | `reproduzir.py` | O comando único que reproduz a tabela principal (ver acima) | `reports/tabela_teste.tex` |
| -- | `entrega.py` | Monta o ZIP da entrega a partir do último commit e do PDF do artigo | `../TM-GRUPO04-OPCAO8.zip` |

Outras pastas: `tests/` (testes, `pytest -q`), `artigo/` (LaTeX, modelo LNCS), `docs/` (fontes dos dados, validação
das obras, guia do Colab, folha de estudo da classificação, registo do uso de IA), `reports/LEIA-ME.md` (o que é
cada relatório e se está atual), `apresentacao/` (diapositivos da apresentação, com notas do orador). Com `make`: `make tudo` corre os passos 1, 2, 3 e 5 por ordem.

A pasta `Projeto IIA/` guarda uma tentativa anterior, posta de lado, de juntar obras da Biblioteca Nacional
Digital (cadernos e resultados; ver a secção «Dados» do artigo). Não faz parte do pipeline nem dos resultados.

## Correr (Colab ou computador)

Repositório: <https://github.com/almeida-manuel/tm-grupo04-opcao8>.

```python
# Colab, numa célula. Se o repositório for privado, em vez do clone: descarregar o zip do GitHub,
# carregá-lo para o ambiente, !unzip -q tm-grupo04-opcao8-main.zip e %cd tm-grupo04-opcao8-main
!git clone https://github.com/almeida-manuel/tm-grupo04-opcao8.git
%cd tm-grupo04-opcao8
!pip install -q -r requirements.txt
!python corpus.py all
```

Num terminal: `pip install -r requirements.txt && python corpus.py all` (ou `make corpus`).
Passos separados: `python corpus.py download | build | report`.

Para substituir os dados locais pelo dataset pré-processado do Kaggle, no Git Bash, a partir da raiz do repositório:

```bash
rm -rf data
cd src && python download_data.py
```

O script descarrega `domingosdeeularia/processed`, do Kaggle, para `data/`. Para configurar o acesso:

1. Criar uma conta em <https://www.kaggle.com/> e iniciar sessão.
2. No perfil, abrir **Settings** > **API** e selecionar **Create New Token** para descarregar `kaggle.json`.
3. Guardar o ficheiro fora do repositório, em `C:\Users\<utilizador>\.kaggle\kaggle.json` no Windows (ou
   `~/.kaggle/kaggle.json` em Linux/macOS).

Não partilhar nem adicionar `kaggle.json` ao repositório: contém credenciais pessoais.

O que acontece:

1. `download` — descarrega as 123 obras para `data/raw/` (cache; pausa de 2 s entre pedidos). Se o gutenberg.org
   não responder, usa o espelho oficial gutenberg.pglaf.org, que dá os mesmos ficheiros. As obras do Wikisource
   (campo `wikisource` no `corpus.yaml`) vêm pela API oficial, capítulo a capítulo, só com os parágrafos do texto. Um ebook em cache
   com quebras de linha duplicadas volta a ser descarregado.
2. `build` — remove cabeçalho/licença do Gutenberg, notas, números de página e títulos; junta as linhas dos
   parágrafos; uniformiza a tipografia da transcrição (itálicos, travessões, apóstrofos e aspas); normaliza a
   ortografia (`text_norm`); segmenta em excertos de ~400 palavras, sem sobreposição.
   Escreve `data/processed/excerpts.jsonl` (colunas: `excerpt_id, author_key, author, work_id, work_title,
   kind, split, n_words, text, text_norm`).
3. `report` — escreve `reports/obras.csv`, `reports/autores.csv` e `reports/primeiros_ultimos.txt`, e imprime
   os critérios de aceitação por autor, o total de excertos (mínimo 1000), a inclinação de Zipf, as repetições,
   os excertos cortados a meio da frase (máximo 1%), os ebooks com quebras de linha duplicadas e as marcas
   tipográficas da transcrição que sobrem (as duas últimas devem ser 0).

## Caracterização do corpus

`python caracterizacao.py` (ou `make caracterizacao`), depois de `build`. Escreve:

- `reports/distribuicao.csv` e `reports/figuras/distribuicao.png` — obras, excertos e palavras por autor e conjunto
  (distribuição dos rótulos e desequilíbrio);
- `reports/figuras/zipf.png` — frequência pela posição no ranking, em escala log-log, com a reta ideal 1/r;
- `reports/caracterizacao.txt` — resumo: comprimento dos excertos, desequilíbrio, declive de Zipf em `text` e
  `text_norm` (global e por autor), formas mais frequentes, cabeça (fatia dos tokens nas formas mais frequentes) e
  cauda (hapax), período das edições e grafia antiga por obra;
- `reports/tabela_obras.csv` e `reports/tabela_obras.tex` — uma linha por obra: tipo, 1.ª publicação, ano da edição
  transcrita, excertos e formas da grafia antiga por mil palavras. O `.tex` entra diretamente no artigo.
- `reports/tabela_autores.csv` e `reports/tabela_autores.tex` — uma linha por autor: país, obras e excertos por
  conjunto, fontes (Gutenberg/Wikisource) e obra de teste. É a tabela para o corpo do artigo; a das obras é longa.

As contagens usam os dois conjuntos; o que olha para as palavras (Zipf, cabeça e cauda) usa só o desenvolvimento.
As datas vêm dos campos `published`, `edition` e `edition_year` do `corpus.yaml` (informativos: o `corpus.py` não os
usa). As fontes e as dúvidas por confirmar estão em `docs/fontes_dados.md`.

## Pré-processamento

`python preprocessamento.py` (ou `make preprocessamento`), depois de `build`. Não muda o corpus nem os modelos:
mede, só no desenvolvimento, o que cada decisão faz ao vocabulário (tokenização, minúsculas, acentos, normalização
ortográfica, stopwords, stemming) e dá exemplos. Escreve:

- `reports/preprocessamento.txt` — vocabulário por passo, origem do token `d`, contrações e hífenes, junções feitas
  pelos acentos e pela normalização, stopwords que a grafia antiga esconde, palavras funcionais e pontuação por autor;
- `reports/tabela_vocabulario.csv` e `reports/tabela_vocabulario.tex` — formas e tokens de cada passo em `text` e
  `text_norm`; o `.tex` entra no artigo.

A lista de stopwords do português e o stemmer RSLP são os do NLTK. Na primeira execução, os dados do NLTK são
descarregados para `data/nltk_data/`.

## Classificação

`python classificacao.py` (ou `make classificacao`), depois de `build`; `python classificacao.py 4 5` corre só os
passos indicados. Usa só os excertos de desenvolvimento, com validação por obra: cada volta deixa uma obra inteira de
fora e prevê-a. Escreve `reports/classificacao_passo<n>.txt`:

1. baseline e regressão logística no texto original (o efeito da divisão aleatória e dos pesos por autor);
2. e 3. regressão logística, SVM linear e Naive Bayes com TF-IDF de palavras, de palavras e bigramas, de n-gramas de
   caracteres e só de palavras funcionais, cada um com o seu hiperparâmetro escolhido na validação por obra;
4. ablação: os finalistas com cada versão do texto (original, normalizada, sem nomes, sem acentos);
5. custo computacional; 6. atributos com mais peso em cada autor; 7. embeddings do BERTimbau.

Os passos 2 a 7 usam a versão principal do texto: ortografia normalizada e nomes próprios trocados por `ZZZ`. Os
resultados têm um intervalo de 95 % calculado reamostrando obras (bootstrap por obra).

Os embeddings (`embeddings.py`) usam o BERTimbau (`neuralmind/bert-base-portuguese-cased`), descarregado na primeira
execução (cerca de 450 MB). Os vetores ficam em `data/processed/embeddings/` e são calculados na primeira vez que o
passo 7 precisa deles (demora: ver o passo 5); `python embeddings.py` calcula-os à parte e mede o tempo.
Com GPU (Colab), `python embeddings.py todas` calcula de uma vez as 5 versões do texto: ver `docs/colab_embeddings.md`.

O teste final, `python classificacao.py teste`, só corre depois de o grupo fixar os modelos em `MODELOS_TESTE` e pôr
`TESTE_APROVADO = True` no `classificacao.py`. Corre-se uma única vez: foi corrido a 05-12-2026
(`reports/classificacao_teste.txt`). A partir das previsões guardadas, `python falhas.py` escreve a análise das
30 falhas e `python tabelas_teste.py` (`make tabelas`) as tabelas e a matriz de confusão do teste para o artigo,
sem treinar nada.

## Extração de informação

`python extracao.py amostra` sorteia 100 excertos de desenvolvimento (5 de cada autor e mais 5) e escreve
`anotacao/anotacao_1.csv` a `anotacao_4.csv`, um ficheiro por anotador, para anotar à mão os nomes de pessoas e de
lugares (regras em `anotacao/LEIA-ME.md`; 3 excertos de cada ficheiro são anotados por duas pessoas, para a
concordância). Depois da anotação, `python extracao.py avaliar` compara dois sistemas com ela e escreve
`reports/extracao.txt` (precisão, revocação e F1, com intervalos de 95 %): a regra que troca os nomes por `ZZZ`
na classificação e o reconhecimento de entidades do spaCy (`pt_core_news_sm`, instalado pelo `requirements.txt`).
A anotação está feita (06-12-2026): três ficheiros à mão e um pré-anotado por assistente de IA e revisto por um
elemento do grupo; a concordância entre anotadores é dada também só para os pares entre pessoas. O estado de cada
ficheiro está em `anotacao/LEIA-ME.md`.

## Demonstração: um documento novo

```bash
python demonstracao.py texto.txt              # o documento num ficheiro de texto
python demonstracao.py --gutenberg 29740      # ou o número de um livro do Gutenberg (descarrega-o)
python demonstracao.py texto.txt --modelo 3   # outro modelo da lista MODELOS_TESTE (1 = o principal)
```

O documento passa pelo mesmo caminho que as obras do corpus: limpeza, excertos de cerca de 400 palavras, ortografia
normalizada, nomes trocados por `ZZZ` e sem acentos. Cada excerto é atribuído a um autor e o documento fica com o
mais votado. Mostra a votação, os nomes trocados, os atributos que mais pesaram e o autor de cada excerto. O modelo
é treinado só com o desenvolvimento (cerca de 1 min da primeira vez) e fica guardado em `data/processed/`. Avisa se o
texto estiver no desenvolvimento e recusa as obras de teste até ao teste final. Guia e exemplos para a apresentação:
`docs/demonstracao.md`.

## Artigo

O artigo (LaTeX, modelo LNCS da Springer) está em `artigo/`: ver `artigo/LEIA-ME.md` para compilar. As tabelas e
figuras são lidas de `reports/`, por isso basta correr outra vez os scripts para as atualizar.

## Verificações depois de construir o corpus

1. Ler `reports/primeiros_ultimos.txt`: se o início de uma obra ainda tiver capa, índice, prefácio ou notas,
   definir `start_marker` / `end_marker` em `corpus.yaml` (expressões regulares com a primeira e a última frase da
   obra, ambas incluídas) e voltar a correr `build`.
   O procedimento e o estado de cada obra estão em `docs/validacao_obras.md`.
2. Confirmar que cada autor passa nos critérios (3 obras e ~60 mil palavras).
3. Confirmar na coluna `kind` o género de cada obra. *Aves Migradoras* e *A Cidade do Vicio* são coletâneas de
   contos (`kind: collection`).
4. **Não usar as obras com `test: true`** em desenvolvimento: são o teste final, avaliado uma única vez a
   05-12-2026. Qualquer exploração faz-se em `desenvolvimento`.
5. Validar a normalização: comparar `arcaico_por_mil_antes` e `arcaico_por_mil_depois`, e ler alguns excertos
   (`text` vs `text_norm`). As regras são conservadoras e não cobrem tudo (ver `corpus.py`).

## Decisões de desenho já assumidas (ver o artigo)

- Documento = excerto; a separação treino/teste é por obra, nunca por excerto.
- Teste: uma obra inteira por autor, sorteada com semente fixa antes de qualquer modelo.
- A ortografia da edição pode servir de atalho ao classificador: comparar sempre `text` e `text_norm`.

## Reprodução e versões

`requirements.lock` tem as versões exatas do ambiente onde correram o teste final e a medição do custo (Python
3.14.0, Windows 11, sem GPU), tiradas com `pip freeze` a 05-12-2026; `requirements.txt` tem só os mínimos. O comando
único está em «Reproduzir a tabela principal do artigo», acima.

O `corpus.py` foi verificado a 2026-11-01, no corpus inicial (20 ebooks), em Windows (Python 3.14) e Linux (Python
3.12): numa cópia sem dados, `python corpus.py all` gerou os mesmos ficheiros, byte a byte. O Gutenberg pode
atualizar os ebooks: se `reports/` mudar depois de uma nova descarga, ver o que mudou com `git diff reports/`.

## Entrega

`python entrega.py caminho/para/artigo.pdf` (ou `make entrega PDF=...`) escreve `../TM-GRUPO04-OPCAO8.zip`, fora do
repositório: o PDF do artigo, todos os ficheiros que estão no git no último commit (código, `artigo/` com as fontes
LaTeX, `reports/`, `docs/`, testes) e um `ENTREGA.txt` com o commit. Os dados (`data/`) ficam de fora. Recusa
montar o ZIP se houver alterações por gravar no git.

## Testes

`pytest -q` (limpeza, normalização, segmentação, configuração, medidas da caracterização e do pré-processamento,
versões do texto e intervalos da classificação, extração e demonstração; usam texto sintético, não precisam de
rede).

## Materiais de apoio

Os slides e o enunciado ficam em `docs/materiais/`, fora do repositório: cada elemento do grupo guarda lá a sua cópia.
