.PHONY: corpus test

corpus:
	python corpus.py all

test:
	pytest -q
