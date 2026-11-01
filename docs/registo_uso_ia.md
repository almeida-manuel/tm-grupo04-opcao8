# Registo de utilização de assistentes de IA (alimenta o anexo obrigatório do artigo)

Preencher no próprio dia. O anexo tem de dizer que ferramentas foram usadas, para quê, e dar pelo menos um
caso concreto em que o assistente errou e como o grupo deu por isso.

| Data | Quem | Ferramenta | Para quê | Resultado | Erro detetado? Como? |
|---|---|---|---|---|---|
| 2026-10-31 | grupo | Claude | Escolha de autores e obras | Sugeriu Garrett; ao verificar no Gutenberg só há uma obra em prosa longa (e "Viagens na Minha Terra" aparece 3 vezes). Substituído por Fialho de Almeida | Sim: verificação das páginas de autor no Gutenberg |
| 2026-10-31 | grupo | Claude | Script de descarga e limpeza (`corpus.py`) | Testado só com texto sintético; falta validar nos ebooks reais | (preencher após a primeira execução) |
| 2026-11-01 | grupo | Claude Code | Resumo do estado do projeto; criação do repositório git e do remoto privado no GitHub; preparação do projeto (`.gitignore`, `.gitattributes`, README, `CLAUDE.md`) | Sem alterações ao corpus; no código, os relatórios passam a ser escritos em LF em todos os sistemas. Clone limpo reproduz `reports/`; obras de teste confirmadas com a semente do sorteio | Sim: o primeiro resumo do estado não referiu o prazo de 02-11 porque o enunciado não tinha sido lido; detetado ao lê-lo antes de criar o remoto |
