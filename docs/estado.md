# Estado do trabalho (atualizado a 05-12-2026)

Entrega no Blackboard: 04-12, com tolerância até **domingo, 06-12**, num único ficheiro `TM-GRUPO04-OPCAO8`.
Apresentação na semana de 07-12: 15 min + 5 min de perguntas, todos falam; demonstração com um documento novo
escolhido pelo docente e pelo menos um caso de falha.

## Onde está cada coisa

| O quê | Onde | Estado |
|---|---|---|
| Artigo (LNCS, LaTeX) | `artigo/artigo.tex` e `artigo/seccoes/*.tex` | Todas as secções e anexos têm rascunho; teste preenchido a 05-12 no Resumo, Introdução, Resultados (`sec:teste`, 2 tabelas e a matriz de confusão), Configuração e Conclusões. Faltam a Discussão com as falhas e o custo (Carlos), a anotação e a revisão do grupo. **Ainda não foi compilado** (ver «Cuidados») |
| Diapositivos | `apresentacao/TM-GRUPO04-OPCAO8_apresentacao.pptx` (no git desde 06-12) | 20: 16 da apresentação, o agradecimento (17) e 3 de reserva para as perguntas. Revistos pelo Manuel a 06-12; sem notas de orador (tiradas a 06-12). Quem fala (~14 min 30 s): Manuel 1–4 e o caso certo da demonstração (15); David 5–9; Domingos 10–12 e a extração (13); Carlos as falhas (13), 14, o caso de falha (15), 16 e 17 |
| Folha de defesa | `docs/folha_defesa.md` | Perguntas prováveis e respostas curtas por parte; números do desenvolvimento, do teste e do custo (05-12) e da extração (06-12) |
| Guia da demonstração | `docs/demonstracao.md` | 4 exemplos fora do corpus (2 certos, 2 falhas), corridos a 01-12 com o modelo que foi aprovado (caracteres, SVM C=1, versão principal; não mudou desde então): não é preciso repeti-los, só ensaiar |
| Registo de uso de IA | `docs/registo_uso_ia.md` | Desde 05-12 junta o registo do Carlos e o cronológico do Manuel; faltam o David e o Domingos |

## Como começar

1. `git pull` e `pip install -r requirements.txt` (inclui o spaCy e o modelo `pt_core_news_sm`, o `hdbscan` e
   o `umap-learn`).
2. O corpus não está no git (`data/` fica de fora). Duas opções:
   - `python corpus.py all` (descarrega as 123 obras; o Wikisource é lento, cerca de uma hora);
   - **ou** copiar do Drive do grupo (pasta `tm`) o `excerpts.jsonl` (91 488 998 bytes) para `data/processed/` e
     o `bertimbau.npz` (279 710 720 bytes) para `data/processed/embeddings/`; confirmar com
     `python embeddings.py todas` (tudo «0 por calcular»).
3. `pytest -q` tem de dar tudo verde: a 05-12, 58 testes verdes; o `tests/test_clustering.py` só corre com o
   `hdbscan` instalado.
4. `make verificar`: `artigo/verificar_referencias.py` (DOI na Crossref e coerência entre os `\cite` e o `.bib`) e
   `artigo/verificar_tex.py` (estrutura). A 05-12, o `verificar_tex` dá «sem problemas de estrutura» (29
   etiquetas, 21 referências cruzadas). O verificador de referências **sai sempre com erro com `--offline`** (marca as DOI como «por
   confirmar»), de propósito: a versão de `reports/verificacao_referencias.txt` tem de ser a da corrida com rede.

## Feito

| Parte | Onde | Notas |
|---|---|---|
| Corpus: 123 obras, 19 autores (9 PT, 10 BR), 17 124 excertos | `corpus.py`, `corpus.yaml`, `docs/fontes_dados.md` | Gutenberg (74 obras) e Wikisource (49). 104 obras de desenvolvimento (13 928 excertos), 19 de teste (3 196; uma por autor, sorteadas). Congelado a 01-12 |
| Validação do início e fim das obras | `docs/validacao_obras.md` | As 20 iniciais pelo grupo; as 103 novas pelo assistente (falta a revisão das 19 de teste por alguém do grupo) |
| Caracterização (Zipf, rótulos, tabelas) | `caracterizacao.py`, `reports/` | Tabela por autor para o artigo: `reports/tabela_autores.tex` |
| Pré-processamento | `preprocessamento.py`, `reports/preprocessamento.txt` | Secção do artigo: `artigo/seccoes/preprocessamento.tex` |
| Vetores do BERTimbau | `embeddings.py`, `docs/colab_embeddings.md` | 5 versões do texto, desenvolvimento e teste (Colab com GPU a 30-11, o resto na CPU); no Drive |
| Classificação no desenvolvimento | `classificacao.py`, `reports/classificacao_passo*.txt` | David, 03-12 (commit ded8e8c): passos 1 a 4, 6 e 7 no corpus final. Melhores (SVM linear, F1-macro com IC 95 %): caracteres C=1 0,765 [0,736; 0,790], 99 de 104 obras por votação; BERTimbau C=0,01 0,753 [0,724; 0,781], 102 de 104. Passo 5 (custo) a 05-12, num portátil sem GPU: caracteres 47 s de treino e 2,1 s por 1 000 excertos; vetores do BERTimbau 883 s por 1 000 excertos na CPU |
| **Teste final** | `reports/classificacao_teste.txt`, `previsoes_teste.csv`; tabelas e figura com `python tabelas_teste.py` | **Corrido uma única vez a 05-12** (depois do commit 8aa1c96). Caracteres (principal): F1-macro 0,853 [0,838; 0,867], exatidão 0,888, 18 de 19 obras (falha *A Normalista*, Caminha → Aluísio). BERTimbau: 0,846 [0,830; 0,859], 19 de 19. Palavras funcionais: 0,422, 18 de 19. Baseline 0,004. **Não voltar a correr** |
| Agrupamento | `clustering/clustering.py`, `clustering/examples.ipynb` | Domingos, 03-12 e 04-12: 1 900 excertos de desenvolvimento (100 por autor), palavras funcionais; KMeans k=2 (silhueta 0,444; NMI 0,035, ARI 0,011 com os autores); DBSCAN e HDBSCAN: um grupo grande e um de 53 excertos. Falta interpretar os grupos |
| Extração de informação | `extracao.py`, `anotacao/`, `reports/extracao.txt` | 100 excertos anotados (06-12): ficheiros 1 a 3 à mão (Manuel, David, Domingos), ficheiro 4 pré-anotação de assistente revista pelo Carlos sem alterações. Regra do ZZZ F1 0,834 [0,805; 0,861] (P 0,928, R 0,757); spaCy 0,769 [0,737; 0,799]; concordância entre pessoas 0,930 (6 excertos). No artigo: `sec:res-extracao`, Tabela `tab:extracao` |
| Trabalho relacionado e referências | `artigo/seccoes/trabalho_relacionado.tex`, `artigo/referencias.bib` | Carlos: 13 entradas (11 com DOI confirmada na Crossref + RGPD e a Lei da IA, que não têm DOI) |
| Ética e limitações | `artigo/seccoes/etica.tex` | Carlos, rascunho de 01-12 |
| Análise de falhas | `falhas.py`, `reports/falhas_teste.{txt,csv}`, `artigo/seccoes/discussao.tex` | Categorias **fixadas a 01-12** e regra que escolhe as 30 falhas (sorteio com a semente 20261031) a **05-12**, ambas **antes do teste**. Corrido a 05-12: 358 excertos errados (11,2 %); nas 30 sorteadas, ortografia 17, `ZZZ` 9, país 7, obra 5, tipo 5, fonte 2, comprimento 0; 5 sem categoria (todas de *O Garimpeiro*). Comparação com todo o teste (corrigida a 05-12, ver «Cuidados»), errados vs certos: fonte 19 % vs 3 %, ortografia 42 % vs 51 %, `ZZZ` 41 % vs 51 %, tipo 18 % vs 16 %. Falta o texto da Discussão (Carlos) |
| Restantes secções do artigo | `artigo/seccoes/` | Rascunhos de Introdução, Dados, Pré-processamento, Métodos, Configuração experimental, Resultados (desenvolvimento) e Conclusões; título, resumo, palavras-chave e anexos no `artigo.tex` (05-12) |
| Declaração de uso de IA (anexo) | `artigo/artigo.tex` (fim), `docs/registo_uso_ia.md` | Diz o que o assistente fez, o que não decidiu, e seis erros com a verificação que os apanhou (quebras de linha do `corpus.py`, o caso do anexo; DOI inventadas; nomes a mais na pré-anotação; uma categoria de falha que nenhum script media; datas de domínio público ambíguas; duas mensagens de erro em falta) |
| Demonstração com um documento novo | `demonstracao.py`, `docs/demonstracao.md`, `make demo DOC=texto.txt` | Atribui um .txt ou um livro do Gutenberg por votação dos excertos; mostra os atributos que mais pesaram |
| Diapositivos e folha de defesa | ver «Onde está cada coisa» | 05-12 |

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
- **05-12**: as 30 falhas do teste são sorteadas (semente 20261031) em vez de serem as 30 primeiras por
  `excerpt_id`, que vinham quase todas de 1 ou 2 obras do Wikisource; o registo de uso de IA fica todo no
  repositório (`docs/registo_uso_ia.md`).
- **05-12, antes de abrir o teste**: `MODELOS_TESTE` aprovados pelo Manuel, pelo Carlos e pelo Domingos, tal como
  o David os pôs a 03-12 (commit ded8e8c): caracteres SVM C=1 (o principal, pela regra fixada: maior F1-macro no
  desenvolvimento), BERTimbau SVM C=0,01 e palavras funcionais SVM C=1. O David, que propôs a lista, só podia
  confirmar a 06-12. `TESTE_APROVADO = True` no commit seguinte; o teste corre uma única vez depois desse commit.

## Falta

Por ordem. O teste final já foi corrido (05-12); o que falta é escrita, anotação, revisão e entrega.

| # | Tarefa | Quem | Depende de |
|---|---|---|---|
| 1 | ~~Aprovar os `MODELOS_TESTE`~~ (feito a 05-12, ver «Decisões»). Os dois «CONFIRMAR (David)» (`configuracao.tex` e `resultados.tex`) foram reescritos a 06-12 só com os factos verificados nos relatórios e no código (empate em 0,646; finalista a de bigramas); a razão da escolha só o David a pode dar | David | nada |
| 2 | ~~Correr uma vez o teste, o passo 5 e `make falhas`~~ (feito a 05-12) | Manuel | -- |
| 3 | Preencher os «A COMPLETAR (teste)»: ~~Resumo, Introdução, Resultados, Configuração, Conclusões, diapositivos e folha de defesa~~ (feito a 05-12). Falta a **Discussão** (falhas, custo, perguntas em aberto) e os «A COMPLETAR (teste)» de `etica.tex` e `trabalho_relacionado.tex`; os factos estão em `reports/falhas_teste.txt`, `reports/classificacao_passo5.txt` e `docs/folha_defesa.md` (4.8 e 5) | Carlos | -- |
| 4 | ~~Repetir os exemplos de `docs/demonstracao.md`~~ (não é preciso: o modelo não mudou); ensaiar a demonstração | por decidir | -- |
| 5 | ~~Anotar os 100 excertos, avaliar e preencher `sec:res-extracao`~~ (feito a 06-12; ver «Feito»). Diapositivo 13 e folha de defesa também preenchidos (06-12) | Manuel | -- |
| 6 | Confirmar as duas convenções da pré-anotação (títulos de nobreza e direções cartográficas), que o Manuel aplicou no ficheiro 1 | grupo | ver o fim do `anotacao/LEIA-ME.md` |
| 7 | Interpretar os grupos do agrupamento (termos e excertos representativos de cada grupo); rever `sec:agrupamento` e `sec:res-agrupamento` | Domingos | nada |
| 8 | Corrigir a descrição de Koppel *et al.* (2012), que decide se dois textos são do mesmo autor (não trata de aprender o tema): `trabalho_relacionado.tex` linhas 37 e 77, `etica.tex` linha 80 | Carlos | nada |
| 9 | Rever todos os rascunhos do artigo e **cortar para 25 páginas** (sem referências e anexos). Primeira passagem a 06-12 nas secções do Manuel: ~10 100 -> ~8 970 palavras de texto corrido (Configuração 1 531 -> 912, Dados 1 513 -> 1 222, Introdução 851 -> 707, Pré-processamento 731 -> 676, Métodos 862 -> 833, sem o agrupamento); cada ficheiro diz no cabeçalho o que saiu. Compilado no Overleaf a 06-12: 27 páginas no total; o texto acaba na p. 24 (as referências começam aí), pelo que sobra ~1,5 páginas para a Discussão (7.2 a 7.5 ainda vazias): no máximo ~600 palavras. Corrigido no mesmo dia: texto fora da página na Ética (`\\texttt` com barra dupla), 5 tabelas e 2 linhas a passar da margem direita, «and» na lista de autores. As margens são as do modelo LNCS e não se mexem | todos | 3 |
| 10 | Anexos: ~~deltas, números de estudante, nomes completos~~ (feito a 06-12: deltas iguais, 0,00 para todos); ~~usos de IA do David~~ (feito a 06-12, a partir do texto dele; a linha de 03-11 do registo continua «a confirmar») (no anexo e em `docs/registo_uso_ia.md`). Feito a 06-12: quem anotou cada ficheiro; usos de IA do Domingos (Copilot, a partir de `clustering/prompt_reconstrucao_classe.txt`; falta ele confirmar a data e dizer se usou IA no script do Kaggle) | todos | nada |
| 11 | Decidir se a pasta `Projeto IIA/` (68 ficheiros do rascunho com o corpus da BNDigital: .docx, .pptx, cadernos, resultados) sai do repositório antes da entrega: não faz parte deste trabalho e pode confundir quem avalia. A 06-12 tiraram-se os caminhos pessoais (utilizador do Windows e OneDrive da empresa) dos notebooks e do `inserir_figuras.py`, e o README explica o que é a pasta: pode ficar | grupo | nada |
| 12 | Revisão das 19 obras de teste (início e fim) por alguém do grupo | por decidir | nada |
| 13 | ~~`requirements.lock`, comando único (`python reproduzir.py`, tabela do teste), endereço do repositório no artigo~~ (feito a 05-12; o lock não foi testado num ambiente limpo). Conflito de versões resolvido a 06-12: tirados do `requirements.txt` os limites `numpy<2` e `umap-learn<0.6`, porque o teste correu com numpy 2.5.3 e umap-learn 0.6.0 e não há numpy 1.x para o Python 3.14 | Domingos + Manuel | -- |
| 13b | Se o endereço do repositório mudar: mudar a macro `\repositorio` no `artigo.tex` e a constante `REPOSITORIO` do `entrega.py` | Manuel | -- |
| 14 | Compilar o artigo no Overleaf e contar as páginas; repositório acessível ao docente (está privado); commit final; `python entrega.py artigo/artigo.pdf` (escreve `../TM-GRUPO04-OPCAO8.zip`; recusa se houver alterações por gravar) e submeter no Blackboard | Manuel | 9, 10, 11 |

## Cuidados

- **Não usar as obras de teste** em nada antes do teste final (nem para ler excertos, nem para escolher modelos).
- Não mudar no `classificacao.py` as versões do texto (`VERSOES`) nem a forma de tirar os nomes: os vetores do
  BERT estão identificados pelo texto exato e todos os resultados do desenvolvimento foram obtidos assim.
- Os ficheiros grandes (`excerpts.jsonl`, `bertimbau.npz`) partilham-se pelo Drive, nunca pelo git. Usar sempre os
  de 30-11 à noite (17 124 excertos): os anteriores (16 922) já não servem.
- Os ficheiros de anotação (`anotacao/anotacao_*.csv`) continuam válidos: a avaliação usa o texto que está no
  próprio ficheiro. Abrir e gravar com separador `;` e codificação UTF-8, com o mesmo nome
  (`anotacao/LEIA-ME.md`, passos 1 e 5).
- Os relatórios em `reports/corpus_inicial/` são do corpus antigo (20 obras): não os citar como resultados atuais.
- As categorias de falha (01-12) e a regra que sorteia as 30 falhas (05-12) foram fixadas **antes** do teste, em
  `falhas.py` e em `artigo/seccoes/discussao.tex`. Mudá-las depois de ver as falhas só com o commit à vista e uma
  frase no artigo a dizê-lo.
- **Linha de referência das falhas (corrigida a 05-12, depois do teste, em commit à parte):** no `falhas.py`,
  as categorias eram `errado & ...`, por isso os 30 excertos certos de referência davam sempre 0. Agora medem-se
  em todos os excertos e o relatório compara as 30 falhas com os 30 certos e com todos os errados e todos os
  certos do teste. Categorias, cortes e sorteio iguais (as mesmas 30 falhas, com as mesmas categorias). Está dito
  numa frase da Discussão (`discussao.tex`, a rever pelo Carlos). Não mexer mais nas categorias.
- O teste foi corrido. **Nunca mais correr `python classificacao.py teste`**: os relatórios do teste ficam como
  estão. `python falhas.py` e `python tabelas_teste.py` só leem as previsões guardadas e podem correr-se outra vez.
- Antes de submeter o artigo: `make verificar` com rede. Nenhuma referência entra no `.bib` escrita de memória,
  muito menos de assistente.
- **O artigo ainda não foi compilado.** Nem o computador do Manuel nem o usado a 01-12 têm LaTeX (`pdflatex`,
  `latexmk` e `tectonic` não são reconhecidos): compilar no Overleaf, carregando a pasta `artigo/` e a pasta
  `reports/` com a mesma estrutura, porque as tabelas e as figuras são lidas de `../reports/` (`artigo/LEIA-ME.md`).
