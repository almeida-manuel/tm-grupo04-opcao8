.PHONY: corpus caracterizacao preprocessamento classificacao test

corpus:
	python corpus.py all

caracterizacao:
	python caracterizacao.py

preprocessamento:
	python preprocessamento.py

classificacao:
	python classificacao.py

test:
	pytest -q
