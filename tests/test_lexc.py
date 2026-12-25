#!/usr/bin/env python3
"""Syntax and tag consistency of zza_verbs.lexc / zza_nouns.lexc (Python check without hfst). Usage: python3 -I test_lexc.py"""
import re,os,collections
h=os.path.dirname(os.path.abspath(__file__))
for fn in ('zza_verbs.lexc','zza_nouns.lexc','zza_adj.lexc','zza_closed.lexc'):
    L=open(os.path.join(h,fn),encoding='utf-8').read().split('\n')
    i=L.index('Multichar_Symbols'); j=L.index('LEXICON Root')
    sym={x for x in L[i+1:j] if x}
    ent=[x for x in L[j+1:] if x]
    bad=0; used=set(); ana=collections.Counter()
    for x in ent:
        m=re.fullmatch(r'(.+?):(.+) # ;',x)
        if not m: bad+=1; continue
        a=m.group(1); t=re.findall(r'\+[^+% ]+',a.replace('% ',' ')); used.update(t); ana[a]+=1
    miss=used-sym
    print(fn,len(ent),'entries,',bad,'bad lines,',len(sym),'declared tags,',len(miss),'undeclared tags',sorted(miss)[:5],'; analyses with >1 surface:',sum(1 for v in ana.values() if v>1))
