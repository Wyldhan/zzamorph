"""Dialect -> standard normalization: surface -> analyses in the full lexc (incl. +Dial); Var/Dial are removed and the same analysis is looked up in the standard lexc.
Usage: python3 normalize.py word [word ...]"""
import sys,os,collections,re
h=os.path.dirname(os.path.abspath(__file__))
def load(fns):
    d=collections.defaultdict(set)
    for fn in fns:
        for l in open(os.path.join(h,fn),encoding='utf-8'):
            if ' # ;' not in l or ':' not in l: continue
            a,_,s=l.rstrip('\n').partition(':'); s=s.replace(' # ;','')
            d[s.replace('%','')].add(a.replace('%',''))
    return d
FULL=['zza_verbs.lexc','zza_nouns.lexc','zza_adj.lexc','zza_closed.lexc']
full=load(FULL); std=load([f.replace('.lexc','_std.lexc') for f in FULL])
inv=collections.defaultdict(set)
for s,A in std.items():
    for a in A: inv[a].add(s)
def norm(w):
    if w in std: return ('standart',[w])
    out=set()
    for a in full.get(w,()):
        b=a.replace('+Dial','').replace('+Var','')
        # same analysis in the standard layer (with or without Var)
        for cand in (b,b+'+Var'): out|=inv.get(cand,set())
    if not out:   # closed-class fallback: if the lemma exists as a standard surface, return it
        for a in full.get(w,()):
            lem=a.split('+')[0]
            if lem in std and lem!=w: out.add(lem)
    return ('agiz->std',sorted(out)) if out else ('bilinmiyor',[])
if __name__=='__main__':
    for w in sys.argv[1:]: print(w,*norm(w))
