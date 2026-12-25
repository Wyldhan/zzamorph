#!/usr/bin/env python3
"""D211 ("all roots must be checked in the dictionary"): links noun roots to the GXV dictionary.
1) Bare forms that GXV only redirects to a feminine headword (dar: b. dare (m)) are not a separate masculine root; they are variants of the feminine headword (dictionary_roots_d211.tsv).
2) The short indefinite singular -êk of feminine nouns (şewe > şewêk) is added as +Variant=Yes; for inferred nouns only if GXV says feminine.
3) A GXV headword in -êk (rojêk) is linked to the feminine root (roje) and counts as standard; the masculine reading of the same spelling is removed.
generate_lexc.py calls uygula(). On an existing build: python3 sozluk_d211.py <source build> <target build>"""
import csv,os,re,sys
h=os.path.dirname(os.path.abspath(__file__))
BASLIK={'rojêk':'roje'}
def gonderme(): return {r['form']:r['entry'] for r in csv.DictReader(open(os.path.join(h,'dictionary_roots_d211.tsv'),encoding='utf-8'),delimiter='\t')}
def gxv_disil():
    D=set()
    for l in open(os.path.join(h,'gxv_headwords.txt'),encoding='utf-8-sig'):
        m=re.match(r'([^\s:(,][^:(,]*?)(?:-[IVX]+)?\s*\(([^)]*)\)\s*:',l)
        if m and 'm' in re.split(r'[,\s]+',m.group(2)): D.add(m.group(1).strip())
    return D
KISA=re.compile(r'([^+]+)\+NOUN(?:\+Derivation[^+]*|\+Source=Corpus)*\+Definite=Ind\+Number=Sing\+Case=(?:Nom|Obl)\+Gender=Fem(\+Source=Guess)?$')
def uygula(ciftler):
    """(analysis, surface) pairs -> new pairs; surface unescaped."""
    G=gonderme(); D=gxv_disil(); say={'eril_cikan':0,'varyant':0,'kisa':0,'baslik':0}; var=set(); yeni=[]; disil=set()
    for a,s in ciftler:
        l=a.split('+',1)[0]
        if (l in G and '+Gender=Masc' in a and '+NOUN' in a) or (s in BASLIK and l!=BASLIK[s]): say['eril_cikan']+=1; continue
        if (a,s) in var: continue
        var.add((a,s)); yeni.append((a,s))
        m=KISA.match(a)
        if m and s.endswith('êke') and (not m.group(2) or l in D):
            k=s[:-1]
            y=(a,k) if BASLIK.get(k)==l else (a.replace('+Source=Guess','')+'+Variant=Yes'+(m.group(2) or ''),k)
            say['baslik' if BASLIK.get(k)==l else 'kisa']+=1
            if y not in var: var.add(y); yeni.append(y)
        if '+NOUN' in a and s==l and re.search(r'\+Definite=Def\+Number=Sing\+Case=(Nom|Obl)\+Gender=Fem$',a): disil.add((l,a))
    for b,t in G.items():
        for l,a in sorted(disil):
            if l!=t: continue
            ek=[(a+'+Variant=Yes',b)]
            if t[:-1]!=b and '+Case=Nom+' in a: ek.append((a.replace('+Number=Sing+','+Number=Plur+')+'+Variant=Yes',b+'î'))   # cênik, cênikî > cînege
            for y in ek:
                if y not in var: var.add(y); yeni.append(y); say['varyant']+=1
    print('D211',say)
    return yeni
if __name__=='__main__':
    K,H=sys.argv[1:3]
    for n in ('zza_nouns','zza_nouns_std'):
        C=[]; govde=[]; bas=[]
        with open(f'{K}/{n}.lexc',encoding='utf-8',newline='') as f:
            for l in f:
                m=re.match(r'(\S[^:]*\+NOUN[^:]*):(.*) # ;\r?\n$',l)
                (govde if m else bas).append((m.group(1),m.group(2)) if m else l)
        # header lines first, entries after; non-NOUN entries are kept with the header
        with open(f'{H}/{n}.lexc.yeni','w',encoding='utf-8',newline='') as o:
            o.writelines(bas)
            for a,s in uygula(govde): o.write(f'{a}:{s} # ;\n')
        os.replace(f'{H}/{n}.lexc.yeni',f'{H}/{n}.lexc')
