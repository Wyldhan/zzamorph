import csv,os,sys
here=os.path.dirname(os.path.abspath(__file__))
rd=lambda n:list(csv.DictReader(open(os.path.join(here,n),encoding='utf-8'),delimiter='\t'))
F={}
for r in rd('forms_ortac.tsv'):
    if r['kind']=='temel': F[(r['lemma'],r['cell'])]=r['form']
g=rd('gold_participle.tsv');bad=[(x['lemma'],x['cell'],x['form'],F.get((x['lemma'],x['cell']))) for x in g if F.get((x['lemma'],x['cell']))!=x['form']]
print(len(g)-len(bad),'/',len(g));[print('DIFF',b) for b in bad]
