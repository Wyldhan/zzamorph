#!/usr/bin/env python3
"""Tests gold_object.tsv cells (1st/2nd person object, sourced) against forms_verbs.tsv. Usage: python3 -I test_nesne.py"""
import csv,os,sys
h=os.path.dirname(os.path.abspath(__file__))
rd=lambda n:list(csv.DictReader(open(os.path.join(h,n),encoding='utf-8'),delimiter='\t'))
G=sys.argv[1] if len(sys.argv)>1 else 'gold_object.tsv'
F={(r['lemma'],r['cell_id']):(r['affirmative'],r['negative']) for r in rd('forms_verbs.tsv')}
ok=0
for g in rd(G):
    f=F.get((g['lemma'],g['cell']))
    if f==(g['affirmative'],g['negative']): ok+=1
    else: print('DIFF',g['lemma'],g['cell'],'gold',g['affirmative'],g['negative'],'engine',f)
print(f'{ok}/{len(rd(G))} match')
