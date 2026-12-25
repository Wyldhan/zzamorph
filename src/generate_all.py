#!/usr/bin/env python3
"""Generates all forms from the verb lexicon (verbs_kari.tsv) -> forms_verbs.tsv and a report.
Rules: paradigm.tsv + D17 (bi_yok: flags'ta 'bi-') + D18 (preverb: PREVERB+[nê/bi/me]+engine) + D19 (imp_bi_dusen.tsv).
Future and fpf (do bi...) cells of preverbal verbs are NOT VERIFIED: not generated.
Usage: python3 -I generate_all.py"""
import csv, os, collections
V='aeêiîouû'
here=os.path.dirname(os.path.abspath(__file__))
rd=lambda n:list(csv.DictReader(open(os.path.join(here,n),encoding='utf-8'),delimiter='\t'))
cells=rd('paradigm.tsv'); verbs=rd('verbs_kari.tsv')
# D97: alternative stem (allomorph): alt_govde.tsv (lemma, slot, alt)
_altv=[]
for _r in (rd('alternative_stems.tsv') if os.path.exists(os.path.join(here,'alternative_stems.tsv')) else []):
    for _v in verbs:
        if _v['lemma']==_r['lemma']:
            _n=dict(_v); _n[_r['slot']]=_r['alt']; _n['_alt']=_r['source']; _altv.append(_n)
verbs=verbs+_altv; _altout=[]
impdrop={r['lemma'] for r in rd('imperative_bi_drop.tsv')}
rdo=lambda n:rd(n) if os.path.exists(os.path.join(here,n)) else []
cpre={r['lemma']:r['prefix_element'] for r in rdo('attached_compounds.tsv')}   # attached compound verbs: nê/bi/me goes after the first element
over={(r['lemma'],r['cell_id']):(r['affirmative'],r['negative']) for r in rdo('exceptions.tsv')}  # exceptions taken from the Karî table (human checked)
def build(stem,strip_e,suf,prs=False):
    if prs and stem[-1] in 'aiîouê' and suf.startswith('e'): return stem+suf[1:]
    if suf=='@e': return stem+('' if stem[-1] in V else 'e')
    if strip_e=='1' and stem.endswith(('e','ê')): stem=stem[:-1]
    elif suf and suf[0] in V and stem[-1] in V: stem+='y'
    return stem+suf
alt=rdo('allomorph.tsv');altm={}
for r in alt: altm.setdefault(r['cell_id'],[]).append(r)
out=[];outalt=[];skipped=collections.Counter();n_verb=0
for v in verbs:
    if v['pos']!='V': skipped['pos '+v['pos']]+=1; continue
    if not v.get('_alt'): n_verb+=1
    P='' if not v['preverb'] else v['preverb']
    if P=='ya' and not v['lemma'].startswith('ya'): P='a'
    if v['lemma'] in cpre: P=cpre[v['lemma']]  # table: in ya = ayene verbs a final particle 'ya', preverb a
    biyok='bi-' in v['flags'] and v['lemma'] not in cpre
    todo=[(c,False,None) for c in cells]+[(dict(c,suffix=a['alt_suffix']),True,a['source']) for c in cells for a in altm.get(c['cell_id'],[])]
    for c,isalt,src in todo:
        if c['applies_to'] not in ('all',v['trans']): continue
        cid=c['cell_id']; pre=c['prefix'] if c['prefix']!='-' else ''
        stem=v[c['stem']]
        if v['lemma'] in cpre:   # in compound verbs the dictionary stems carry the first element (and bi- in S2): strip
            on=cpre[v['lemma']]
            if stem.startswith(on): stem=stem[len(on):]
            if c['stem']=='s2' and stem.startswith('bi') and len(stem)>2: stem=stem[2:]
        if not stem: skipped['bos govde']+=1; continue
        core=build(stem,c['strip_e'],c['suffix'],cid.startswith('prs.'))
        _yold=None   # D142: before bî an inf stem ending in vowel+y drops the y (ameyene -> amebî, dayene -> dabî); the old form is an allomorph
        if (not isalt) and c['stem']=='inf' and (c['suffix'].startswith('bî') or 'sbjprf' in cid) and len(stem)>2 and stem[-1]=='y' and stem[-2] in V:
            _yold=None if cid.startswith(('sbjprf','sbjplp','dosbj')) else core; core=build(stem[:-1],c['strip_e'],c['suffix'],False)   # D208: the old y form (ameybo) is not generated as allomorph in the new subjunctive cells
        origpre=c['prefix']
        if (biyok and cid not in ('fpf','sbjipf')) or (P and v['lemma'] in impdrop and origpre in ('bi','do bi')) : pre={'do bi':'do ','bi':''}.get(pre,pre)  # D24: bi- stays in fpf (Kirkan p.167: do biameyene)
        if origpre.startswith('do'):   # future of preverbal verbs: ANALOGY (Karî table col. 8: PREVERB+bi+inf+êne); not verified
            pos='do '+P+pre.replace('do','',1).strip()+core
        else: pos=P+(pre+core)
        if origpre.startswith('do'): neg='do '+P+'nê'+core
        elif origpre=='bi': neg=P+c['ey_neg']+core
        else: neg=P+'nê'+core
        if biyok and core.startswith('bê'):
            neg=P+(('mê'+core[2:]) if (origpre=='bi' and not cid.startswith('sbj')) else ('nê'+core[2:] if origpre.startswith('do') else 'nê'+core)) if not origpre.startswith('do') else 'do '+P+'nê'+core[2:]
        if biyok and cid.startswith('sbj') and core.startswith('bê'): neg=P+'nê'+core[2:]
        dog='verified with 2 verbs (abiçînayene, dekewtene; D32)' if (P and (origpre.startswith('do') or cid.startswith('sbj'))) else ''
        if '.tr.obj1' in cid or '.tr.obj2' in cid:
            if not cid.startswith('pst.') and cid not in ('prf.tr.obj1sg','prf.tr.obj2sgm','prf.tr.obj2sgf','plp.tr.obj1sg','plp.tr.obj2sgm','plp.tr.obj2sgf'): dog='analogy'  # D26: 1st/2nd person object verified only for pst (Malmîsanij 2015 pp.275-277 and Kirkan 2021)
        tags='+'.join(x for x in [c['tense'],c['aspect'],c['mood'],c['evid'],c['subj'],c['obj']] if x)
        pos,neg=pos.strip(),neg.strip()
        if _yold and not v.get('_alt') and (v['lemma'],cid) not in over:
            outalt.append((v['lemma'],cid,P+_yold,P+'nê'+_yold,'D142 y-drop before bî: old form (2026-12-18; corpus ameybî 32, daybî 51)'))
        if (not isalt) and (not v.get('_alt')) and cid in ('imp.ind.3sg','imp.ind.3pl') and (v['lemma'],cid) not in over and v['lemma'] not in ('bîyene','haydarbîyene','berdene'):
            _s1=v['s1']
            if v['lemma'] in cpre and _s1.startswith(cpre[v['lemma']]): _s1=_s1[len(cpre[v['lemma']]):]
            if _s1:
                _c1=build(_s1,c['strip_e'],c['suffix'],False)
                _p1=(P+pre+_c1).strip(); _n1=(P+c['ey_neg']+_c1).strip()
                if (_p1,_n1)!=(pos,neg):
                    outalt.append((v['lemma'],cid,_p1,_n1,'D198 indirect imperative, old S1 form (2026-12-21)'))
        if isalt:
            if v.get('_alt'): continue
            if (v['lemma'],cid) in over or (pos,neg)==next(((r[2],r[3]) for r in []),None): continue
            outalt.append((v['lemma'],cid,pos,neg,src)); continue  # allomorph
        if (v['lemma'],cid) in over:
            if cid=='plp.3sgm' and pos.endswith('bî') and over[(v['lemma'],cid)][0]==pos[:-2]+'îbî':   # D29: intransitive plp 3sgm standard = inf+bî; the Karî table form is an allomorph
                outalt.append((v['lemma'],cid)+over[(v['lemma'],cid)]+('Karî table (allomorph), D29',))
            else: pos,neg=over[(v['lemma'],cid)]
        if v.get('_alt'): _altout.append((v['lemma'],cid,pos,neg,v['_alt'])); continue
        out.append((v['lemma'],cid,pos,neg,tags,dog))
_main={(r[0],r[1]):(r[2],r[3]) for r in out}
for _l,_c,_p,_n,_k in _altout:
    if _main.get((_l,_c))!=(_p,_n): outalt.append((_l,_c,_p,_n,_k))
# D146: spelling variants of the Kurdî 5-8 books (Yıldırım 2012), derived by rule from standard forms (+Var+MEB).
# imp.2pl -ê>-în; sbj.pl -ê>-îy; prs -yen->-yên- (s1 -ye); ipfv/sbjipf -êne>-ênê (+ -ayêne>-aynê, after a consonant -êne>-inê);
# pst.pl (intransitive, consonant-final s3) -ê>-îy; pst.tr.objpl -î>-îy (consonant) / -ayî>-ay; plp.pl -bîyê>-bîy. Lexical ones are in alomorf_form.tsv.
_MEB='D146 MEB Kurdî 5-8 (Yıldırım 2012)'
_s1={v['lemma']:v['s1'] for v in verbs if v['pos']=='V' and not v.get('_alt')}
_s3={v['lemma']:v['s3'] for v in verbs if v['pos']=='V' and not v.get('_alt')}
def _meb(l,cid,s):
    if not s: return []
    if cid=='imp.2pl' and s.endswith('ê'):
        return [s[:-3]+'în',s[:-1]+'în'] if s.endswith('îyê') else [s[:-1]+'în']
    if cid=='sbj.pl' and s.endswith('ê'):
        return [s[:-3]+'îy'] if s.endswith('îyê') else [s[:-1]+'îy']
    if cid.startswith('prs.') and _s1.get(l,'').endswith('ye') and 'yen' in s:
        i=s.rfind('yen'); return [s[:i]+'yên'+s[i+3:]]
    if cid in ('ipfv','sbjipf') and s.endswith('êne'):
        r=[s[:-1]+'ê']
        if s.endswith('ayêne'): r.append(s[:-5]+'aynê')
        elif cid=='ipfv' and len(s)>4 and s[-4] not in V+'y': r.append(s[:-3]+'inê')
        return r
    if cid=='pst.pl' and s.endswith('ê') and _s3.get(l,'x')[-1:] not in V: return [s[:-1]+'îy']
    if cid=='pst.tr.objpl' and s.endswith('î'):
        if s.endswith('ayî'): return [s[:-1]]
        if _s3.get(l,'x')[-1:] not in V: return [s+'y']
    if cid=='plp.pl' and s.endswith('bîyê'): return [s[:-1]]
    return []
_n146=collections.Counter()
for l,cid,p,n,t,d in list(out):
    ps,ns=_meb(l,cid,p),_meb(l,cid,n)
    for k in range(max(len(ps),len(ns))):
        a=ps[k] if k<len(ps) else ''; b=ns[k] if k<len(ns) else ''
        if a==p: a=''
        if b==n: b=''
        if a or b: outalt.append((l,cid,a,b,_MEB)); _n146[cid.split('.')[0] if cid.startswith('prs.') else cid]+=1
print('D146 MEB variant rows:',dict(_n146))
# D147: MEB patterns not caught by D146 (+Var+MEB)
_MEB2='D147 MEB Kurdî 5-8 (Yıldırım 2012)'
def _meb2(l,cid,s):
    if not s: return []
    if cid=='sbj.pl' and s.endswith('ê'):   # subjunctive plural -în (ma bikîn, domanî vîyarnîn)
        return [s[:-3]+'în'] if s.endswith('îyê') else [s[:-1]+'în']
    if cid=='sbjipf' and s.endswith('êne') and len(s)>4 and s[-4] not in V+'y': return [s[:-3]+'inê']   # bikerdinê
    if cid=='pst.pl' and s.endswith('yê') and _s3.get(l,'x')[-1:] in V: return [s[:-1]]   # amey, şîy
    if cid=='prs.pl' and s.endswith('îyenê'): return [s[:-5]+'înê']   # xebitînê
    if cid=='imp.2sg' and s.endswith('îye'): return [s[:-2]]   # biciwîye -> biciwî
    return []
_n147=collections.Counter()
for l,cid,p,n,t,d in list(out):
    ps,ns=_meb2(l,cid,p),_meb2(l,cid,n)
    for k in range(max(len(ps),len(ns))):
        a=ps[k] if k<len(ps) else ''; b=ns[k] if k<len(ns) else ''
        if a==p: a=''
        if b==n: b=''
        if a or b: outalt.append((l,cid,a,b,_MEB2)); _n147[cid]+=1
print('D147 MEB variant rows:',dict(_n147))
if os.path.exists(os.path.join(here,'allomorph_forms.tsv')):
    for _r in rd('allomorph_forms.tsv'): outalt.append((_r['lemma'],_r['cell_id'],_r['affirmative'],_r['negative'],_r['source']))
with open(os.path.join(here,'forms_verbs.tsv'),'w',encoding='utf-8') as f:
    f.write('lemma\tcell_id\taffirmative\tnegative\ttag\tverification\n')
    for r in out: f.write('\t'.join(r)+'\n')
kips=rdo('mood_layer.tsv')
def inkip(cid,spec): return any(cid==t or (t.endswith('.') and cid.startswith(t)) for t in spec.split())
with open(os.path.join(here,'forms_kip.tsv'),'w',encoding='utf-8') as f:
    f.write('lemma\tmood\tcell\tkind\taffirmative\tnegative\tverification\n')
    nk=0
    for k in kips:
        for src,tur in ((out,'temel'),(outalt,'alomorf')):
            for r in src:
                if not inkip(r[1],k['cell_prefix']): continue
                dg=r[5] if tur=='temel' else ''
                # D187: an empty negative/affirmative allomorph cell is not written as a bare particle ('eke ') in the mood layer
                f.write('\t'.join([r[0],k['mood'],r[1],tur,(k['particle']+' '+r[2]) if r[2] else '',(k['particle']+' '+r[3]) if r[3] else '',dg])+'\n'); nk+=1
    print('mood layer rows:',nk)
with open(os.path.join(here,'forms_alomorf.tsv'),'w',encoding='utf-8') as f:
    f.write('lemma\tcell_id\taffirmative_allomorph\tnegative_allomorph\tsource\n')
    for r in outalt: f.write('\t'.join(r)+'\n')
surf=collections.defaultdict(set)
for l,c,p,n,t,d in out: surf[p].add((l,c)); surf[n].add((l,c))
amb=[s for s,x in surf.items() if len({y[0] for y in x})>1]
amb_cell=[s for s,x in surf.items() if len(x)>1]
print(f'{n_verb} verbs, {len(out)} cells, {len(surf)} distinct surface forms')
print(f'forms shared by verbs: {len(amb)}; same form in several cells: {len(amb_cell)}')
print('skipped:',dict(skipped))
print('sample shared forms:',amb[:12])
