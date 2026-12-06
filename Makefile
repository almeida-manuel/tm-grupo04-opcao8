.PHONY: tudo reproduzir corpus caracterizacao preprocessamento embeddings classificacao extracao verificar falhas tabelas demo entrega test

# o pipeline todo, por ordem (os vetores do BERT, se faltarem, calculam-se dentro da classificação)
tudo: corpus caracterizacao preprocessamento classificacao

# o comando único que reproduz a tabela principal do artigo (sem make: python reproduzir.py)
reproduzir:
	python reproduzir.py

corpus:
	python corpus.py all

caracterizacao:
	python caracterizacao.py

preprocessamento:
	python preprocessamento.py

# com GPU: os vetores das 5 versões do texto de uma vez (cerca de 70 min numa GPU T4 do Colab)
embeddings:
	python embeddings.py todas

classificacao:
	python classificacao.py

# depois da anotação à mão em anotacao/
extracao:
	python extracao.py avaliar

# referências: confirma cada DOI na Crossref e a coerência entre os \cite e o referencias.bib
# (escreve reports/verificacao_referencias.txt; --offline faz só a estrutura, sem rede)
verificar:
	python artigo/verificar_referencias.py
	python artigo/verificar_tex.py

# as 30 falhas do teste final, nas categorias fixadas antes do teste (precisa do teste corrido)
falhas:
	python falhas.py

# tabelas e matriz de confusão do teste para o artigo, a partir de reports/previsoes_teste.csv (não treina nada)
tabelas:
	python tabelas_teste.py

# um documento novo: make demo DOC=texto.txt
demo:
	python demonstracao.py $(DOC)

# o ZIP da entrega: make entrega PDF=caminho/para/artigo.pdf (escreve ../TM-GRUPO04-OPCAO8.zip)
entrega:
	python entrega.py $(PDF)

test:
	pytest -q
