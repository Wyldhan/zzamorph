#!/usr/bin/env python3
"""Tests gold_kip.tsv cells (Kirkan 2021 tables) against base+allomorph forms in forms_kip.tsv. Usage: python3 -I test_kip.py"""
import csv,os,collections
h=os.path.dirname(os.path.abspath(__file__))
rd=lambda n:list(csv.DictReader(open(os.path.join(h,n),encoding='utf-8'),delimiter='\t'))
F=collections.defaultdict(lambda:{'p':set(),'n':set(),'t':set()})
for r in rd('forms_kip.tsv'):
    k=(r['lemma'],r['mood'],r['cell'])
    F[k]['p'].add(r['affirmative']); F[k]['n'].add(r['negative'])
    if r['kind']=='temel': F[k]['t'].add(r['affirmative'])
ok=0;bad=[];alt=0
for g in rd('gold_kip.tsv'):
    k=(g['lemma'],g['mood'],g['cell']); f=F.get(k)
    if f and g['affirmative'] in f['p'] and g['negative'] in f['n']:
        ok+=1; alt+= g['affirmative'] not in f['t']
    else: bad.append((k,g['affirmative'],g['negative'],sorted(f['p']) if f else None,sorted(f['n']) if f else None))
print(f'{ok}/{ok+len(bad)} cells match (base or allomorph); {alt} of them only by allomorph')
for b in bad: print('DIFF',b)
