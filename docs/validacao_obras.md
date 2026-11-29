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

Obras acrescentadas a 28-11-2026 (marcadores propostos pelo assistente; o que ficou de fora vem da leitura dos
parágrafos numerados do início e do fim de cada ebook):

| Obra | Retirado no início | Retirado no fim | Estado |
|---|---|---|---|
| Lagrimas Abençoadas (Camilo) | Lista da coleção, editora, prefácio do autor («Porto--em 1853») | Nota do transcritor | Por validar |
| O que fazem mulheres (Camilo) | Créditos, lista da coleção, editora | Sem pistas | Por validar |
| Estrellas Propicias (Camilo) | Nota de editor, catálogo, editora | Notas, lista de erros corrigidos | Por validar |
| A Mão e a Luva | Editora, advertências de 1907 e 1874, título do cap. I | Índice | Por validar |
| Helena | Coleção, editora, índice | Sem pistas | Por validar |
| Yayá Garcia | Índice | Sem pistas | Por validar |
| Memorias Posthumas de Braz Cubas | Obras do autor, prólogo «Ao leitor», título do cap. I | Índice | Por validar |
| Papeis Avulsos | Índice, editora, advertência e nota sobre «reproche» | Índice | Por validar |
| Historias sem Data | Créditos, obras do autor, índice, editora, errata, advertência | Sem pistas | Por validar |
| Quincas Borba | Editora, obras do autor | Sem pistas | Por validar |
| Esaú e Jacob | Créditos, índice, advertência, epígrafe, título do cap. I | Índice | Por validar |
| Memorial de Ayres | Epígrafes (cantigas), data da 1.ª entrada | Sem pistas | Por validar |
| Iracema | Editora, índice, notícia biográfica, carta «Meu amigo» | Carta ao Dr. Jaguaribe e notas | Por validar |
| A Pata da Gazella | Editora, índice | Nota do autor sobre estrangeirismos | Por validar |
| Ubirajara | Créditos, editoras | Advertência («Este livro é irmão de Iracema»), notas, catálogo | Por validar |

## Teste

Sem pistas de propósito: o texto destas obras não foi lido na análise automática.

| Obra | Estado |
|---|---|
| Os Maias | Validado |
| A Queda d'um Anjo | Validado |
| Uma Família Ingleza | Validado |
| Lendas e Narrativas I | Validado |
| Contos | Validado |
| Dom Casmurro (28-11) | Por validar |
| Cinco Minutos (28-11) | Por validar |

Obras acrescentadas a 29-11-2026 (marcadores propostos pelo assistente; ver a regra no cabeçalho do
`corpus.yaml`). Nas obras de teste, ler só o início e o fim.

| Autor | Obra | Fonte | Conjunto | Estado |
|---|---|---|---|---|
| Eça de Queirós | Contos | Gutenberg | desenvolvimento | Por validar |
| Eça de Queirós | Prosas Barbaras | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | Novellas do Minho | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | A Gratidão | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | O Regicida | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | Carlota Angela | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | O Olho de Vidro | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | Amor de Salvação | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | Agulha em Palheiro | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | O Carrasco de Victor Hugo José Alves | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | Fanny | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | Estrellas Funestas | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | O Romance d'um Homem Rico | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | O Esqueleto | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | O Sangue | Gutenberg | desenvolvimento | Por validar |
| Camilo Castelo Branco | Os Brilhantes do Brasileiro | Wikisource | desenvolvimento | Por validar |
| Júlio Dinis | As Pupilas do Senhor Reitor | Wikisource | desenvolvimento | Por validar |
| Machado de Assis | Ressurreição | Wikisource | desenvolvimento | Por validar |
| José de Alencar | Senhora | Wikisource | desenvolvimento | Por validar |
| José de Alencar | Lucíola | Wikisource | desenvolvimento | Por validar |
| José de Alencar | Diva | Wikisource | desenvolvimento | Por validar |
| José de Alencar | Sonhos d'Ouro | Wikisource | desenvolvimento | Por validar |
| José de Alencar | O Gaúcho | Wikisource | desenvolvimento | Por validar |
| José de Alencar | O Sertanejo | Wikisource | desenvolvimento | Por validar |
| José de Alencar | Til | Wikisource | desenvolvimento | Por validar |
| José de Alencar | O Tronco do Ipê | Wikisource | desenvolvimento | Por validar |
| José de Alencar | Encarnação | Wikisource | desenvolvimento | Por validar |
| José de Alencar | A Viuvinha | Wikisource | desenvolvimento | Por validar |
| José de Alencar | Guerra dos Mascates | Wikisource | desenvolvimento | Por validar |
| José de Alencar | O Guarani | Wikisource | desenvolvimento | Por validar |
| Alberto Pimentel | A Guerrilha de Frei Simão | Gutenberg | teste | Por validar |
| Alberto Pimentel | A Ultima Ceia do Doutor Fausto | Gutenberg | desenvolvimento | Por validar |
| Alberto Pimentel | Historias de Reis e Principes | Gutenberg | desenvolvimento | Por validar |
| Alberto Pimentel | Idyllios á Beira d'Agua | Gutenberg | desenvolvimento | Por validar |
| Alberto Pimentel | Noites de Cintra | Gutenberg | desenvolvimento | Por validar |
| Alberto Pimentel | O Annel Mysterioso | Gutenberg | desenvolvimento | Por validar |
| Pinheiro Chagas | A Flor Secca | Gutenberg | desenvolvimento | Por validar |
| Pinheiro Chagas | A Lenda da Meia-Noite | Gutenberg | teste | Por validar |
| Pinheiro Chagas | Astucias de Namorada, e Um Melodrama em Santo Thyrso | Gutenberg | desenvolvimento | Por validar |
| Ana de Castro Osório | Ambições | Gutenberg | desenvolvimento | Por validar |
| Ana de Castro Osório | Infelizes | Gutenberg | desenvolvimento | Por validar |
| Ana de Castro Osório | Quatro Novelas | Gutenberg | teste | Por validar |
| Teixeira de Queirós | A Nossa Gente | Gutenberg | desenvolvimento | Por validar |
| Teixeira de Queirós | Comedia do Campo III | Gutenberg | teste | Por validar |
| Teixeira de Queirós | Novos Contos | Gutenberg | desenvolvimento | Por validar |
| Júlia Lopes de Almeida | A Fallencia | Gutenberg | teste | Por validar |
| Júlia Lopes de Almeida | A Intrusa | Gutenberg | desenvolvimento | Por validar |
| Júlia Lopes de Almeida | A Viúva Simões | Wikisource | desenvolvimento | Por validar |
| Aluísio Azevedo | A Condessa Vésper | Wikisource | teste | Por validar |
| Aluísio Azevedo | A Mortalha de Alzira | Wikisource | desenvolvimento | Por validar |
| Aluísio Azevedo | Casa de Pensão | Wikisource | desenvolvimento | Por validar |
| Aluísio Azevedo | Filomena Borges | Wikisource | desenvolvimento | Por validar |
| Aluísio Azevedo | Girândola de Amores | Wikisource | desenvolvimento | Por validar |
| Aluísio Azevedo | Livro de uma Sogra | Wikisource | desenvolvimento | Por validar |
| Aluísio Azevedo | O Cortiço | Gutenberg | desenvolvimento | Por validar |
| Aluísio Azevedo | O Coruja | Wikisource | desenvolvimento | Por validar |
| Aluísio Azevedo | O Homem | Wikisource | desenvolvimento | Por validar |
| Aluísio Azevedo | O Mulato | Wikisource | desenvolvimento | Por validar |
| Aluísio Azevedo | Uma Lágrima de Mulher | Wikisource | desenvolvimento | Por validar |
| Joaquim Manuel de Macedo | A Luneta Mágica | Wikisource | desenvolvimento | Por validar |
| Joaquim Manuel de Macedo | A Moreninha | Wikisource | desenvolvimento | Por validar |
| Joaquim Manuel de Macedo | As Mulheres de Mantilha | Wikisource | desenvolvimento | Por validar |
| Joaquim Manuel de Macedo | As Vítimas-Algozes | Wikisource | teste | Por validar |
| Joaquim Manuel de Macedo | O Moço Loiro | Wikisource | desenvolvimento | Por validar |
| Joaquim Manuel de Macedo | Os Dois Amores | Wikisource | desenvolvimento | Por validar |
| Bernardo Guimarães | A Escrava Isaura | Gutenberg | desenvolvimento | Por validar |
| Bernardo Guimarães | O Ermitão de Muquém | Wikisource | desenvolvimento | Por validar |
| Bernardo Guimarães | O Garimpeiro | Wikisource | teste | Por validar |
| Bernardo Guimarães | O Seminarista | Wikisource | desenvolvimento | Por validar |
| Lima Barreto | Clara dos Anjos | Wikisource | desenvolvimento | Por validar |
| Lima Barreto | Numa e a Ninfa | Wikisource | teste | Por validar |
| Lima Barreto | Recordações do Escrivão Isaías Caminha | Wikisource | desenvolvimento | Por validar |
| Lima Barreto | Triste Fim de Polycarpo Quaresma | Gutenberg | desenvolvimento | Por validar |
| Lima Barreto | Vida e Morte de M. J. Gonzaga de Sá | Wikisource | desenvolvimento | Por validar |
| Franklin Távora | Lourenço | Wikisource | teste | Por validar |
| Franklin Távora | O Cabeleira | Wikisource | desenvolvimento | Por validar |
| Franklin Távora | O Matuto | Wikisource | desenvolvimento | Por validar |
| Coelho Neto | A Capital Federal | Gutenberg | teste | Por validar |
| Coelho Neto | Esfinge | Wikisource | desenvolvimento | Por validar |
| Coelho Neto | Mysterio do Natal | Gutenberg | desenvolvimento | Por validar |
| Coelho Neto | Turbilhão | Wikisource | desenvolvimento | Por validar |
| Adolfo Caminha | A Normalista | Wikisource | teste | Por validar |
| Adolfo Caminha | Bom Crioulo | Wikisource | desenvolvimento | Por validar |
| Adolfo Caminha | Tentação | Wikisource | desenvolvimento | Por validar |

## Outras verificações (2026-11-03)

- Tipografia da transcrição uniformizada em todas as obras: itálicos, negritos, ligaduras, travessões, apóstrofos
  e aspas. O `report` confirma que não sobra nenhuma destas marcas.
- Normalização ortográfica revista, com duas regras novas: `cc` passa a `c` e `sc` no início da palavra, antes de
  `e` ou `i`, passa a `c`. Grafias arcaicas nas obras de desenvolvimento: 55,8 por mil antes e 1,3 depois.
- *Aves Migradoras* e *A Cidade do Vicio* são coletâneas de contos (`kind: collection`).
