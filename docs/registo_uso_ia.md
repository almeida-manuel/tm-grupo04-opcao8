# Registo de utilização de assistentes de IA

Registo do trabalho feito com assistente de IA neste projeto. O anexo do artigo
(Anexo~B, `Declaração de utilização de assistentes de IA`) resume isto; aqui fica o detalhe,
incluindo o que foi rejeitado. Data da última atualização: 01-12-2026.

## Ferramentas

* **Claude (Anthropic), através do Claude Code** — o único assistente usado. Não foi usado nenhum
  serviço externo no pipeline: os modelos correm localmente e o BERTimbau é descarregado de um
  repositório público de pesos.

## Para que serviu

| Quando | O que fez o assistente | Quem revê |
|---|---|---|
| 06-11 a 01-12 | rascunhos de secções do artigo (`introducao.tex`, `dados.tex`, `preprocessamento.tex`, `configuracao.tex`) | cada elemento responsável pela secção, antes de entrar no artigo |
| 30-11 | marcadores de início/fim de obras novas no `corpus.yaml` | validados lendo o início e o fim de cada obra (`docs/validacao_obras.md`) |
| 30-11 a 01-12 | adaptação de código e de testes (`test_*.py`, correções no `caracterizacao.py`, no `extracao.py` e no `demonstracao.py`) | quem corre o pipeline; `pytest -q` tem de dar verde |
| 01-12 | `artigo/verificar_referencias.py` (verificação de DOI na Crossref) e `falhas.py` (análise de falhas com categorias fixadas antes do teste) | Carlos |
| 01-12 | `artigo/referencias.bib` e o rascunho de `artigo/seccoes/trabalho_relacionado.tex` | Carlos; as referências só entram com DOI confirmada na Crossref |
| 01-12 | rascunho de `artigo/seccoes/etica.tex` e esqueleto de `artigo/seccoes/discussao.tex` | Carlos |
| 01-12 | confronto da tabela de categorias da Discussão com as categorias que o `falhas.py` mede de facto; aviso de pré-anotação no `extracao.py avaliar`; mensagens de erro do `classificacao.py` e do `extracao.py` quando falta um ficheiro ou falta revisão humana | Carlos; ver «Erros do assistente» 3 a 5 |
| 01-12 | **pré-anotação** das 28 linhas de `anotacao/anotacao_4.csv` (colunas `pessoas`, `locais`, `notas`) | Carlos, linha a linha; conta como anotação manual só depois dessa revisão |

O que o assistente **não** fez: decidir método (divisão por obra, versões do texto, modelos finalistas,
métricas, categorias de falha), correr ou ler o teste final, escolher os 100 excertos da amostra, ou
decidir a aprovação dos modelos. Isso são decisões do grupo, datadas em `docs/estado.md`.

## Erros do assistente que o grupo apanhou

Estas são as correções de conteúdo e de código que o grupo apanhou e mandou corrigir, além do texto
revisto linha a linha. Não é uma lista de erros de digitação nem de correções de compilador: são casos
em que o resultado do assistente estava errado, incompleto ou em risco de passar por outra coisa.

1. **DOI inventadas (01-12-2026).** Para o trabalho relacionado, o assistente escreveu referências com
   DOI de memória. Confirmadas uma a uma na Crossref:
   * `10.1561/1500000010` foi citado como o levantamento de Juola; é outro artigo, *Federated Search*,
     de Shokouhi e Si (a DOI certa de Juola é `10.1561/1500000005`);
   * `10.1145/1141797.1141821` (Schler *et al.*, domínio e género) não existe na Crossref: a entrada
     foi eliminada e substituída;
   * os autores do artigo do BERTimbau vinham mal escritos («Souza, Rodrigo e Marques»): a Crossref
     regista Souza, Nogueira e Lotufo, e «Rodrigo» é nome próprio de Nogueira, não apelido;

   **Como se deu por isso:** `python artigo/verificar_referencias.py` pede cada DOI à Crossref e escreve
   `reports/verificacao_referencias.txt`. As entradas que ficaram no `.bib` foram escritas a partir do
   que a API devolveu.

2. **Nomes a mais na pré-anotação (01-12-2026).** O assistente tratou a princípio topónimos dentro de
   títulos de nobreza («duque de Bragança») como lugares e direções cartográficas com maiúscula
   (*Sul*, *Norte*, *Oriente*) como regiões. O `anotacao/LEIA-ME.md` não pede isso. **Como se deu por
   isso:** ao reler as regras e ao escrever as justificações na coluna `notas`. As duas convenções
   aplicadas estão descritas no fim do `anotacao/LEIA-ME.md` e pedem confirmação do grupo.

3. **Uma categoria de falha que nenhum script media (01-12-2026).** A primeira versão da tabela de
   categorias da Discussão tinha uma categoria «Modelo» — «erro também nos modelos de comparação» — que
   não é uma característica do excerto e não correspondia a nenhuma medida do `falhas.py`. Estava lá por
   comparação com outros artigos, que tratam isso como sobreposição e não como categoria. **Como se deu
   por isso:** ao rever a tabela contra o `CATEGORIAS` do `falhas.py`, antes do teste. A sobreposição passou
   a comparação à parte, e entraram as duas categorias que o `falhas.py` media e a tabela não tinha: o
   género da obra e a concentração de erros numa mesma obra («perder uma obra não é perder o autor»).

4. **Datas de domínio público escritas de forma ambígua (01-12-2026).** O rascunho da Ética dava as
   datas de morte como um intervalo terminado em 1935, sem dizer se 1935 entrava — e 1935 é justamente o
   ano de Ana de Castro Osório, o caso limite. **Como se deu por isso:** ao confirmar as datas em
   `docs/fontes_dados.md` para escrever a justificação da regra dos 70 anos. Passou a «morreram até 1935,
   inclusive», com os dois últimos nomes.

5. **Duas mensagens de erro que faltavam (01-12-2026).** O `classificacao.py` rebentava com um
   `FileNotFoundError` do pandas quando não havia `data/processed/excerpts.jsonl` (ficheiro que não está no
   git), e o `extracao.py avaliar` imprimia a exatidão como se a anotação fosse manual quando
   `anotacao_4.csv` está pré-anotado pelo assistente e ainda não foi revisto. **Como se deu por isso:** ao
   correr os scripts num computador sem o `excerpts.jsonl` e ao escrever o aviso no `anotacao/LEIA-ME.md`.
   Os dois passaram a dizer o que falta; o `avaliar` avisa agora que os números são preliminares enquanto a
   pré-anotação não for revista linha a linha.


## Regras que ficam

* Este registo **viaja no repositório entregue**: não está no `.gitignore`, porque o anexo B do artigo
  aponta para ele. Uma entrega sem este ficheiro deixava o anexo a prometer um detalhe que não existe.
* O assistente não escreve nada sobre o teste final: o `falhas.py` recusa correr enquanto
  `TESTE_APROVADO = False`, para que nem por acidente se espreitem as previsões.
* Referências, números e nomes de obras citam-se a partir de ficheiros gerados ou da fonte primária,
  nunca de memória de assistente.
* Cada ficheiro escrito com assistente diz-no na primeira linha (`.py`) ou no cabeçalho (`.tex`), e tem
  um nome de elemento responsável pela revisão.
