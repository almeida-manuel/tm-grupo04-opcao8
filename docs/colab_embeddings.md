# Calcular os vetores do BERTimbau no Colab (GPU)

Em CPU, os vetores das 5 versões do texto (desenvolvimento e teste) levam muitas horas; numa GPU do Colab, minutos.
Os vetores ficam num só ficheiro, `bertimbau.npz`, identificados pelo próprio texto, por isso servem depois em
qualquer computador. A classificação lê-os e só calcula os que faltarem.

**Antes de começar:** o `corpus.yaml` e o `corpus.py` têm de estar na versão final (com a regra dos pronomes) e
o `classificacao.py` não pode mudar as versões do texto (`VERSOES`) nem a forma de tirar os nomes (`lista_nomes`,
`tirar_nomes`). Se mudarem, os textos mudam e os vetores guardados deixam de servir.

## Passos

1. No GitHub: **Code > Download ZIP** (fica `tm-grupo04-opcao8-main.zip`).
2. No Google Drive, numa pasta `tm`: pôr o ZIP e o `data/processed/excerpts.jsonl` do computador onde se correu
   o `build` (cerca de 90 MB).
3. No Colab: **Runtime > Change runtime type > GPU** (T4 chega).
4. Correr, numa célula:

```python
from google.colab import drive
drive.mount("/content/drive")
!unzip -q -o /content/drive/MyDrive/tm/tm-grupo04-opcao8-main.zip -d /content
%cd /content/tm-grupo04-opcao8-main
!pip install -q -r requirements.txt
!mkdir -p data/processed && cp /content/drive/MyDrive/tm/excerpts.jsonl data/processed/
!nvidia-smi --query-gpu=name --format=csv
!python embeddings.py todas
!cp data/processed/embeddings/bertimbau.npz /content/drive/MyDrive/tm/
```

5. Descarregar `bertimbau.npz` do Drive para `data/processed/embeddings/` no computador onde corre a
   classificação (guardar antes uma cópia do que lá estiver).

## Notas

- `embeddings.py todas` escreve uma linha por versão (excertos e quantos faltavam) e o tempo de cada uma.
- Os vetores calculados na GPU podem diferir dos da CPU nas últimas casas decimais; os resultados podem mudar na
  3.ª casa. Dizer no artigo onde foram calculados.
- O custo para o passo 5 (tempo por 1000 excertos) mede-se no próprio passo 5, em 100 excertos e sem os vetores
  guardados, no computador onde corre a classificação. Para o artigo, convém dar os dois números: CPU (passo 5) e
  GPU (os tempos que `embeddings.py todas` escreve no Colab).

## Corrida de 30-11-2026 (Manuel, Colab, GPU Tesla T4)

`python embeddings.py todas`, com o `excerpts.jsonl` de 30-11 (13 720 excertos de desenvolvimento e 3 202 de
teste, como no `report`). Cada excerto é partido em pedaços de até 200 palavras (cerca de 2,9 por excerto) e os
pedaços vão para a GPU em lotes de 64. «Por calcular» é menor do que o número de excertos quando o texto dessa
versão é igual ao de uma versão já calculada (por exemplo, um excerto sem nada para normalizar).

| Conjunto | Versão | Excertos | Por calcular | Tempo |
|---|---|---:|---:|---:|
| desenvolvimento | original | 13 720 | 13 720 | 788 s |
| desenvolvimento | normalizada | 13 720 | 9 275 | 516 s |
| desenvolvimento | sem nomes | 13 720 | 13 489 | 784 s |
| desenvolvimento | normalizada sem nomes | 13 720 | 9 022 | 519 s |
| desenvolvimento | normalizada sem nomes nem acentos (principal) | 13 720 | 13 720 | 794 s |
| teste | original | 3 202 | 3 202 | 181 s |
| teste | normalizada | 3 202 | 2 399 | 133 s |
| teste | sem nomes | 3 202 | 3 137 | 183 s |
| teste | normalizada sem nomes | 3 202 | 2 264 | 131 s |
| teste | normalizada sem nomes nem acentos (principal) | 3 202 | 3 202 | 187 s |
| **total** | | | **73 430** | **4 216 s (70 min)** |

Resultado: `Feito: 73430 vetores em data/processed/embeddings/bertimbau.npz` (cerca de 230 MB), copiado para a
pasta `tm` do Drive. O total de vetores é a soma da coluna «Por calcular», o que confirma que não faltou nenhum.

**Verificação no PC do Manuel (30-11, 16:06):** faltavam 26 excertos (23 de desenvolvimento e 3 de teste, em 5 obras
com letras em expoente, como «Mᵐᵉ»). O `excerpts.jsonl` posto no Drive era anterior à reconstrução das 14:52, que
passou essas letras a letras normais. Os vetores dos 26 textos atuais, nas versões em que mudavam, são 109 e foram
calculados na CPU (cerca de 2 min). A seguir, `python embeddings.py todas` deu «0 por calcular» nas 10 linhas
(73 539 vetores; os 109 dos textos antigos ficam no ficheiro sem uso).

**Depois das mudanças de 30-11 à noite (CPU do PC do Manuel, 17:00–21:25):** com *O Bobo* e *O Sacrifício* e os
travessões uniformizados, o corpus passou a 17 124 excertos (13 928 de desenvolvimento e 3 196 de teste) e mudaram os
cortes em 15 obras. Os textos novos ou mudados foram calculados na CPU:

| Conjunto | Versão | Excertos | Por calcular | Tempo |
|---|---|---:|---:|---:|
| desenvolvimento | original | 13 928 | 2 944 | 7 266 s |
| desenvolvimento | normalizada | 13 928 | 819 | 655 s |
| desenvolvimento | sem nomes | 13 928 | 2 972 | 2 491 s |
| desenvolvimento | normalizada sem nomes | 13 928 | 834 | 702 s |
| desenvolvimento | normalizada sem nomes nem acentos (principal) | 13 928 | 3 041 | 2 599 s |
| teste | original | 3 196 | 686 | 542 s |
| teste | normalizada | 3 196 | 206 | 169 s |
| teste | sem nomes | 3 196 | 679 | 559 s |
| teste | normalizada sem nomes | 3 196 | 138 | 118 s |
| teste | normalizada sem nomes nem acentos (principal) | 3 196 | 686 | 586 s |
| **total** | | | **13 005** | **15 687 s (4 h 21 min)** |

Resultado: `Feito: 86544 vetores` (= 73 539 + 13 005). A seguir, `python embeddings.py todas` deu «0 por calcular» nas
10 linhas. Os vetores dos textos que deixaram de existir ficam no ficheiro sem uso. Os tempos não servem para o
artigo: a primeira linha levou 2,5 s por excerto e as outras cerca de 0,8 s, e o computador foi transportado durante
esse cálculo (numa CPU, a velocidade muda com a bateria e com o resto do uso); o custo mede-se no passo 5 da
classificação.

**No Drive têm de ficar o `excerpts.jsonl` de 30-11 às 17:00 (91 488 998 bytes, 17 124 excertos) e o `bertimbau.npz`
de 30-11 às 21:25 (279 710 720 bytes, 86 544 vetores).** Os anteriores (14:52 e 16:09) já não servem. Antes de
correr a classificação, cada pessoa confirma com `python embeddings.py todas` que tudo dá «0 por calcular».

Na T4 são cerca de **57 s por 1000 excertos** (788 s para os 13 720 da versão original). Em CPU, o passo 5 do corpus
inicial mediu 774 s por 1000 excertos, cerca de 13 vezes mais, mas noutro computador e com outro corpus: para
o artigo, usar o passo 5 corrido de novo no corpus atual.

Avisos que aparecem e não são erros: `DeprecationWarning` do `sentence_transformers.models` (o caminho do import vai
mudar numa versão futura), `HF_TOKEN` (só afeta a velocidade da descarga do modelo) e `UNEXPECTED` nas chaves
`cls.predictions.*` e `cls.seq_relationship.*` (são as cabeças de treino do BERT, que não entram nos vetores).

## Se o Colab não tiver GPU livre: Kaggle

O Kaggle também dá GPU de graça (cerca de 30 horas por semana). Precisa de conta com o telemóvel confirmado, para
poder ligar a GPU e a Internet.

1. kaggle.com > **Create > New Notebook**.
2. À direita, em **Settings**: **Accelerator > GPU T4 x2** e **Internet > On**.
3. **Add Input > Upload**: criar um dataset privado (por exemplo `tm-grupo04`) com o ZIP do repositório e o
   `excerpts.jsonl`. O Kaggle descomprime o ZIP sozinho; a célula abaixo encontra os ficheiros onde estiverem.
4. Correr numa célula:

```python
import glob, os, shutil
repo = os.path.dirname(glob.glob("/kaggle/input/**/embeddings.py", recursive=True)[0])
shutil.copytree(repo, "/kaggle/working/repo", dirs_exist_ok=True)
%cd /kaggle/working/repo
!pip install -q -r requirements.txt
os.makedirs("data/processed", exist_ok=True)
shutil.copy(glob.glob("/kaggle/input/**/excerpts.jsonl", recursive=True)[0], "data/processed/")
!nvidia-smi --query-gpu=name --format=csv
!python embeddings.py todas
shutil.copy("data/processed/embeddings/bertimbau.npz", "/kaggle/working/")
```

5. Descarregar `bertimbau.npz` do painel **Output** (à direita, `/kaggle/working`).

## Plano B, sem GPU: só o mínimo, em CPU

`python embeddings.py minimo` calcula as versões original e principal (normalizada sem nomes nem acentos) no
desenvolvimento e a principal no teste: cerca de 30 600 excertos, 6 a 7 horas numa CPU. É o mínimo aprovado pelo
grupo a 30-11 (BERT só em 2 versões no passo 4). Correr de noite, com o computador ligado à corrente e sem
suspender.
