import json
n=json.load(open('notebooks/01_corpus_e_caracterizacao.ipynb',encoding='utf-8'))
for c in n['cells']:
    s=''.join(c['source'])
    if c['cell_type']=='markdown':
        print('~~ MD:', s[:400].replace('\n',' / '))
    else:
        print('$$ CODE:', s[:1500])


