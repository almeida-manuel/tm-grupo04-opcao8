# -*- coding: utf-8 -*-
"""Despe o XML pretty-printed de partes do pptx para ficheiros UTF-8."""
import sys
import zipfile

from lxml import etree

z = zipfile.ZipFile(sys.argv[1])
for parte in sys.argv[2:]:
    raiz = etree.fromstring(z.read(parte))
    saida = '_tmp_pptx\\' + parte.replace('/', '_').replace('.xml', '') + '.xml'
    with open(saida, 'wb') as f:
        f.write(etree.tostring(raiz, pretty_print=True))
    print('escrito', saida)
