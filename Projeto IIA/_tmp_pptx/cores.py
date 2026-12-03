# -*- coding: utf-8 -*-
"""Despe cores, tipos de letra e estilo do cartao do slide indicado."""
import collections
import re
import sys
import zipfile

z = zipfile.ZipFile(sys.argv[1])
d = z.read(sys.argv[2]).decode()
print('srgbClr:', collections.Counter(re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', d)))
print('schemeClr:', sorted(set(re.findall(r'schemeClr val="(\w+)"', d))))
print('typeface:', sorted(set(re.findall(r'typeface="([^"]+)"', d))))
print('sz:', sorted(set(re.findall(r'sz="(\d+)"', d)), key=int))
print('alpha:', sorted(set(re.findall(r'alpha val="(\d+)"', d))))
m = re.search(r'<p:sp>.*?Fluxo de pr.*?</p:sp>', d, re.S)
if m:
    bloco = m.group()
    sp = re.search(r'<p:spPr>.*?</p:spPr>', bloco, re.S)
    print('--- spPr do cartao ---')
    print(sp.group()[:1200] if sp else 'ausente')
