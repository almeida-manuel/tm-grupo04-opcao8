# Contexto do projeto (ler antes de agir)

Trabalho de grupo (Grupo 04) de Text Mining na UC Introdução à Inteligência Artificial, Mestrado em IA, Universidade do Minho, 2026/27. **Opção 8: atribuição de autoria literária** sobre ficção em prosa de cinco autores portugueses oitocentistas (Eça de Queirós, Camilo Castelo Branco, Júlio Dinis, Alexandre Herculano, Fialho de Almeida), do Projeto Gutenberg.

Entregas: artigo LNCS (Springer) em português, até 25 páginas sem referências, em LaTeX; repositório que reproduz a tabela principal com um único comando, com versões e sementes fixadas, com o endereço indicado no artigo; anexos (avaliação pelos pares e declaração de uso de IA). Até 02-11-2026: preferências no Blackboard e registo junto do docente, em meia página, da opção, corpus, licença e pergunta. Entrega no Blackboard a 04-12-2026 (tolerância até 06-12), num único ficheiro `TM-GRUPO04-OPCAO8`; apresentação na semana de 07-12 com demonstração num documento novo e um caso de falha.

Pergunta de investigação: que características estilométricas permitem atribuir o excerto de uma obra nunca vista ao autor correto, e até que ponto a atribuição resiste à remoção de pistas de conteúdo (nomes de personagens) e da ortografia da edição?

## Requisitos obrigatórios do enunciado
Caracterizar o corpus (incluindo lei de Zipf); pré-processamento para português com decisões justificadas; TF-IDF e pelo menos uma representação alternativa (embeddings/BERT); baseline + pelo menos 2 classificadores, validação cruzada no desenvolvimento, F1-macro, F1 por classe e matriz de confusão no teste, com incerteza; clustering ou tópicos com número de grupos justificado; extração de informação avaliada em pelo menos 100 documentos anotados à mão; análise de pelo menos 30 falhas por categorias; custo computacional; resultados com ablação; pelo menos 8 referências científicas comentadas; ética e legal (RGPD, enviesamentos, Regulamento (UE) 2024/1689).

## Regras de trabalho
- Escrever e comentar em **português de Portugal**.
- O corpus é dividido **por obra**, nunca por excerto. As obras com `test: true` em `corpus.yaml` são o teste final: **não as usar em desenvolvimento, nem para escolher hiperparâmetros ou modelos**.
- A ortografia da edição pode servir de atalho ao classificador: comparar sempre `text` e `text_norm`.
- Em estilometria não remover stopwords por defeito (as palavras funcionais são o sinal); justificar com o efeito no vocabulário.
- Não incluir dados em bruto nem modelos grandes no repositório (`data/` está no `.gitignore`); o script é que os obtém.
- Fixar sementes e versões. Antes da entrega: `pip freeze > requirements.lock`.
- Não inventar referências nem resultados. Referências do artigo têm de ser verificadas.
- Alterações a `corpus.yaml` (marcadores, obras) ficam no git com mensagem clara.
- Materiais de apoio em `docs/materiais/` (fora do repositório, pelo `.gitignore`). Consultar o enunciado em caso de dúvida sobre requisitos, prazos ou formato, e os slides para alinhar as decisões com a matéria dada. Ler só as páginas necessárias.

## Comandos
- `python corpus.py all` — descarrega, limpa, normaliza, segmenta e gera relatórios (`make corpus`).
- `pytest -q` — testes (texto sintético, sem rede).
- Ler `reports/primeiros_ultimos.txt` depois de cada `build` para validar início e fim de cada obra.
- Correr `python corpus.py report` depois de cada `build`: todas as verificações têm de dar OK.

## Estado
- Repositório: https://github.com/almeida-manuel/tm-grupo04-opcao8 (privado; tem de ficar acessível a um leitor externo antes da entrega).
- Feito: `corpus.py`, `corpus.yaml`, testes, README. Corpus construído nos 20 ebooks reais: 4082 excertos (2866 de desenvolvimento, 1216 de teste) e os cinco autores cumprem os critérios. Verificado a 01-11-2026: em Windows e Linux, uma cópia sem dados gera os mesmos ficheiros, byte a byte, e as obras de teste coincidem com o sorteio da semente indicada em `corpus.yaml`.
- Em curso: validação da limpeza obra a obra, com o estado em `docs/validacao_obras.md`. Só *O Primo Bazilio* tem marcadores; capas, créditos e índices das outras obras ainda estão no corpus, por isso os números vão mudar.
- Por decidir: se *Aves Migradoras* é ficção. Sem ela, o Fialho fica com 2 obras e falha o mínimo de 3; nesse caso, avisar o docente.
- Por fazer: pré-processamento; representações; classificadores; clustering; extração de informação e anotação; análise de falhas; artigo; apresentação.

## Registo de utilização de IA (obrigatório)
Todo o trabalho feito com assistentes de IA e todos os erros do assistente detetados devem ser registados em `docs/registo_uso_ia.md` no próprio dia. O artigo exige um caso concreto em que o assistente errou e como o grupo deu por isso.
