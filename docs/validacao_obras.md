# Validação da limpeza, obra a obra

Para cada obra:

1. Ler o `INÍCIO` e o `FIM` em `reports/primeiros_ultimos.txt`.
2. Se ainda houver capa, índice, prefácio, notas ou catálogo, definir `start_marker` / `end_marker` em `corpus.yaml`.
3. Correr `python corpus.py build` e `python corpus.py report`; todas as verificações têm de dar OK.
4. Atualizar a linha da obra nesta lista e fazer commit com mensagem clara.

Marcadores: o `start_marker` é a primeira frase da obra e o `end_marker` a última; ambos ficam dentro da obra.
Cada um tem de aparecer uma só vez no ebook. Copiar o texto de `data/raw/<id>.txt`, porque os travessões variam
entre `--` e `—`.

Ao ler o relatório:

- O `INÍCIO` e o `FIM` mostram as primeiras e as últimas 50 palavras do texto limpo, já com os marcadores
  aplicados. O `FIM` tem de acabar na última frase da obra.
- Se as últimas palavras ficarem fora dos excertos (resto final com menos de 200), o relatório indica quantas.
  É normal e não exige nada.
- Nas obras de teste, ler apenas o início e o fim.

## Desenvolvimento

As pistas vêm de uma análise automática feita a 2026-11-01, antes dos marcadores, e mostram o que foi retirado.

| Obra | Pistas no início | Pistas no fim | Estado |
|---|---|---|---|
| O Primo Bazilio | Sem pistas | Sem pistas | Validado |
| O Crime do Padre Amaro | Créditos, nota de editor, obras do autor, prefácio | Lista de erros e nota de editor | Validado |
| A Relíquia | Créditos | Colofão (`Porto: 1887--Typ.`) | Validado |
| A Illustre Casa de Ramires | Créditos, obras do autor | Nota sobre a revisão das provas | Validado |
| A Cidade e as Serras | Editores, direitos, obras do autor | Catálogo do editor | Validado |
| O Mandarim | Créditos | Colofão (`62, Cancella Velha, 62`) | Validado |
| Amor de Perdição | Créditos | `Encadernação N.° 2465` | Validado |
| A Brazileira de Prazins | Edição e índice | Nota final sobre plágio | Validado |
| O Bem e o Mal | Lista de volumes da coleção | Sem pistas | Validado |
| A Morgadinha dos Cannaviaes | Créditos e nota de editor | Sem pistas | Validado |
| Os Fidalgos da Casa Mourisca | Créditos e tipografia | Sem pistas | Validado |
| Eurico, o Presbytero | Nota de editor | Notas, lista de erros e nota de editor | Validado |
| Lendas e Narrativas II | Créditos | Índice | Validado |
| A Cidade do Vicio | Tipografia e editor | Anúncio de outros livros | Validado |
| Aves Migradoras | Créditos e editora | Índice | Validado |

**Validação das obras de 28-11 e 29-11 (30-11-2026).** Feita pelo assistente (Claude Code), a pedido do Manuel,
porque o grupo não teve tempo; o grupo pode rever. Método: (1) leitura do INÍCIO e do FIM de cada obra em
`reports/primeiros_ultimos.txt` (nas de teste, só isso); (2) procura automática, a meio dos textos, de créditos,
notas de transcrição e de editores, erratas, catálogos, teatro, índices, avisos do Wikisource e parágrafos noutra
língua (nas de teste, só as contagens e o termo encontrado, sem ler o texto). Resultado: 12 marcadores corrigidos
(notas abaixo); nada de teatro, índices ou avisos do Wikisource a meio; os preços, «transcripto» e «onde se lê»
encontrados são da narrativa. Ficam, por não se poderem cortar a meio, citações noutra língua que fazem parte do
texto publicado (cartas antigas em francês em *Historias de Reis e Principes*, uma carta em francês em *Infelizes*,
Buffon em *Noites de Cintra*, versos de Shakespeare em *Sonhos d'Ouro*, frases francesas no Camilo e no Machado).

Obras acrescentadas a 28-11-2026 (marcadores propostos pelo assistente; o que ficou de fora vem da leitura dos
parágrafos numerados do início e do fim de cada ebook):

| Obra | Retirado no início | Retirado no fim | Estado |
|---|---|---|---|
| Lagrimas Abençoadas (Camilo) | Lista da coleção, editora, prefácio do autor («Porto--em 1853») | Nota do transcritor | Validado pelo assistente a 30-11 |
| O que fazem mulheres (Camilo) | Créditos, lista da coleção, editora | Sem pistas | Validado pelo assistente a 30-11 |
| Estrellas Propicias (Camilo) | Nota de editor, catálogo, editora | Notas, lista de erros corrigidos | Validado pelo assistente a 30-11 |
| A Mão e a Luva | Editora, advertências de 1907 e 1874, título do cap. I | Índice | Validado pelo assistente a 30-11 |
| Helena | Coleção, editora, índice | Sem pistas | Validado pelo assistente a 30-11 |
| Yayá Garcia | Índice | Sem pistas | Validado pelo assistente a 30-11 |
| Memorias Posthumas de Braz Cubas | Obras do autor, prólogo «Ao leitor», título do cap. I | Índice | Validado pelo assistente a 30-11 |
| Papeis Avulsos | Índice, editora, advertência e nota sobre «reproche» | Índice | Validado pelo assistente a 30-11 |
| Historias sem Data | Créditos, obras do autor, índice, editora, errata, advertência | Sem pistas | Validado pelo assistente a 30-11 |
| Quincas Borba | Editora, obras do autor | Sem pistas | Validado pelo assistente a 30-11 |
| Esaú e Jacob | Créditos, índice, advertência, epígrafe, título do cap. I | Índice | Validado pelo assistente a 30-11 |
| Memorial de Ayres | Epígrafes (cantigas), data da 1.ª entrada | Sem pistas | Validado pelo assistente a 30-11 |
| Iracema | Editora, índice, notícia biográfica, carta «Meu amigo» | Carta ao Dr. Jaguaribe e notas | Validado pelo assistente a 30-11 |
| A Pata da Gazella | Editora, índice | Nota do autor sobre estrangeirismos | Validado pelo assistente a 30-11 |
| Ubirajara | Créditos, editoras | Advertência («Este livro é irmão de Iracema»), notas, catálogo | Validado pelo assistente a 30-11 |

## Teste

Sem pistas de propósito: o texto destas obras não foi lido na análise automática.

| Obra | Estado |
|---|---|
| Os Maias | Validado |
| A Queda d'um Anjo | Validado |
| Uma Família Ingleza | Validado |
| Lendas e Narrativas I | Validado |
| Contos | Validado |
| Dom Casmurro (28-11) | Validado pelo assistente a 30-11 |
| Cinco Minutos (28-11) | Validado pelo assistente a 30-11 |

Obras acrescentadas a 29-11-2026 (marcadores propostos pelo assistente; ver a regra no cabeçalho do
`corpus.yaml`). Nas obras de teste, ler só o início e o fim.

| Autor | Obra | Fonte | Conjunto | Estado |
|---|---|---|---|---|
| Eça de Queirós | Contos | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 (faltava a última fala: corrigido) |
| Eça de Queirós | Prosas Barbaras | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | Novellas do Minho | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 (começava na epígrafe de Manoel de Figueiredo e acabava nas notas: corrigido) |
| Camilo Castelo Branco | A Gratidão | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | O Regicida | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | Carlota Angela | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | O Olho de Vidro | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 (acabava nas notas bibliográficas: corrigido) |
| Camilo Castelo Branco | Amor de Salvação | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | Agulha em Palheiro | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | O Carrasco de Victor Hugo José Alves | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | Fanny | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | Estrellas Funestas | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | O Romance d'um Homem Rico | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | O Esqueleto | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | O Sangue | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Camilo Castelo Branco | Os Brilhantes do Brasileiro | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Júlio Dinis | As Pupilas do Senhor Reitor | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Machado de Assis | Ressurreição | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | Senhora | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | Lucíola | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | Diva | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | Sonhos d'Ouro | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | O Gaúcho | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | O Sertanejo | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | Til | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | O Tronco do Ipê | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | Encarnação | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 (faltava a última fala: corrigido) |
| José de Alencar | A Viuvinha | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | Guerra dos Mascates | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| José de Alencar | O Guarani | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Alberto Pimentel | A Guerrilha de Frei Simão | Gutenberg | teste | Validado pelo assistente a 30-11 (acabava nas notas de rodapé: corrigido) |
| Alberto Pimentel | A Ultima Ceia do Doutor Fausto | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 (começava na dedicatória e na epígrafe de Goethe (em alemão): corrigido) |
| Alberto Pimentel | Historias de Reis e Principes | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Alberto Pimentel | Idyllios á Beira d'Agua | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 (acabava nas notas: corrigido) |
| Alberto Pimentel | Noites de Cintra | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Alberto Pimentel | O Annel Mysterioso | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 (acabava numa certidão de óbito transcrita: corrigido) |
| Pinheiro Chagas | A Flor Secca | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Pinheiro Chagas | A Lenda da Meia-Noite | Gutenberg | teste | Validado pelo assistente a 30-11 |
| Pinheiro Chagas | Astucias de Namorada, e Um Melodrama em Santo Thyrso | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Ana de Castro Osório | Ambições | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Ana de Castro Osório | Infelizes | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Ana de Castro Osório | Quatro Novelas | Gutenberg | teste | Validado pelo assistente a 30-11 |
| Teixeira de Queirós | A Nossa Gente | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Teixeira de Queirós | Comedia do Campo III | Gutenberg | teste | Validado pelo assistente a 30-11 |
| Teixeira de Queirós | Novos Contos | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Júlia Lopes de Almeida | A Fallencia | Gutenberg | teste | Validado pelo assistente a 30-11 (faltava a última fala: corrigido) |
| Júlia Lopes de Almeida | A Intrusa | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 (faltava a última fala: corrigido) |
| Júlia Lopes de Almeida | A Viúva Simões | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | A Condessa Vésper | Wikisource | teste | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | A Mortalha de Alzira | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | Casa de Pensão | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | Filomena Borges | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | Girândola de Amores | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | Livro de uma Sogra | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | O Cortiço | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | O Coruja | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | O Homem | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | O Mulato | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Aluísio Azevedo | Uma Lágrima de Mulher | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Joaquim Manuel de Macedo | A Luneta Mágica | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Joaquim Manuel de Macedo | A Moreninha | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 (faltavam as duas últimas falas: corrigido) |
| Joaquim Manuel de Macedo | As Mulheres de Mantilha | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Joaquim Manuel de Macedo | As Vítimas-Algozes | Wikisource | teste | Validado pelo assistente a 30-11 |
| Joaquim Manuel de Macedo | O Moço Loiro | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Joaquim Manuel de Macedo | Os Dois Amores | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Bernardo Guimarães | A Escrava Isaura | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Bernardo Guimarães | O Ermitão de Muquém | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Bernardo Guimarães | O Garimpeiro | Wikisource | teste | Validado pelo assistente a 30-11 |
| Bernardo Guimarães | O Seminarista | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Lima Barreto | Clara dos Anjos | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Lima Barreto | Numa e a Ninfa | Wikisource | teste | Validado pelo assistente a 30-11 |
| Lima Barreto | Recordações do Escrivão Isaías Caminha | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 (faltava a última fala: corrigido) |
| Lima Barreto | Triste Fim de Polycarpo Quaresma | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Lima Barreto | Vida e Morte de M. J. Gonzaga de Sá | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Franklin Távora | Lourenço | Wikisource | teste | Validado pelo assistente a 30-11 |
| Franklin Távora | O Cabeleira | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Franklin Távora | O Matuto | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Coelho Neto | A Capital Federal | Gutenberg | teste | Validado pelo assistente a 30-11 |
| Coelho Neto | Esfinge | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Coelho Neto | Mysterio do Natal | Gutenberg | desenvolvimento | Validado pelo assistente a 30-11 |
| Coelho Neto | Turbilhão | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Adolfo Caminha | A Normalista | Wikisource | teste | Validado pelo assistente a 30-11 |
| Adolfo Caminha | Bom Crioulo | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |
| Adolfo Caminha | Tentação | Wikisource | desenvolvimento | Validado pelo assistente a 30-11 |

## Obras acrescentadas a 30-11-2026

Validadas pelo assistente: leitura do início e do fim no Wikisource e no `reports/primeiros_ultimos.txt`, e procura
a meio de notas, avisos, títulos e texto de outras pessoas (nada encontrado).

| Autor | Obra | Fonte | Conjunto | Estado |
|---|---|---|---|---|
| Alexandre Herculano | O Bobo | Wikisource | desenvolvimento | Validado pelo assistente a 30-11. Sem a advertência assinada «Os Editores» (início) e sem o apêndice: um fragmento inacabado que os editores puseram no fim do volume e que acaba em «(...)». Termina na última frase do capítulo XV |
| Franklin Távora | O Sacrifício | Wikisource | desenvolvimento | Validado pelo assistente a 30-11. Do primeiro parágrafo à citação final do *Eurico* («...há na terra o esquecimento!»), que faz parte do texto |

## Outras verificações (2026-11-03)

- Tipografia da transcrição uniformizada em todas as obras: itálicos, negritos, ligaduras, travessões, apóstrofos
  e aspas. O `report` confirma que não sobra nenhuma destas marcas.
- Normalização ortográfica revista, com duas regras novas: `cc` passa a `c` e `sc` no início da palavra, antes de
  `e` ou `i`, passa a `c`. Grafias arcaicas nas obras de desenvolvimento: 55,8 por mil antes e 1,3 depois.
- *Aves Migradoras* e *A Cidade do Vicio* são coletâneas de contos (`kind: collection`).
