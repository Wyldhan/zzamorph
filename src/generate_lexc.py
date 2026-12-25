#!/usr/bin/env python3
"""HFST/lexc export (D34): full-form lexicon. Input: forms_verbs.tsv, forms_alomorf.tsv, forms_kip.tsv, kopula.tsv, nouns.tsv + noun_paradigm.tsv.
Output: zza_verbs.lexc, zza_nouns.lexc, zza_tags.txt. Analysis side: lemma+V+Tag... ; surface side: word form (spaces escaped with %).
Usage: python3 -I generate_lexc.py ; compile (on a machine with hfst installed): hfst-lexc zza_verbs.lexc -o zza_verbs.hfst ; hfst-invert ..."""
import csv,os,collections,re,sys
_C={'source': 'source', 'not': 'note', 'olumlu': 'affirmative', 'olumsuz': 'negative', 'etiket': 'tag', 'olumlu_alomorf': 'affirmative_allomorph', 'olumsuz_alomorf': 'negative_allomorph', 'kisi': 'person', 'grup1': 'group1', 'grup2': 'group2', 'asil': 'cardinal', 'sira_eril': 'ordinal_masc', 'sira_disil': 'ordinal_fem', 'korpus': 'corpus_note', 'sade': 'direct', 'oblik': 'oblique', 'eril': 'masculine', 'disil': 'feminine', 'cogul': 'plural'}  # internal key -> column name
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '.')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from etiket_donustur import ud, UNKNOWN as _UNK173
try: from sozluk_d211 import uygula as _sozluk211   # D211; not in the site package
except ImportError: _sozluk211=None
h=os.path.dirname(os.path.abspath(__file__))
rd=lambda n:list(csv.DictReader(open(os.path.join(h,n),encoding='utf-8'),delimiter='\t'))
V='aeêiîouû'
# D210: derivatives whose base (or its -e form) is not in the dictionary after removing the suffix count as roots; no derivation feature
_kok210={r_['lemma'] for r_ in rd('counted_as_root_d210.tsv')} if os.path.exists(os.path.join(h,'counted_as_root_d210.tsv')) else set()
def _kokle210(a2): return re.sub(r'\+Derivation(\[\d\])?=[^+]+','',a2) if a2.split('+',1)[0] in _kok210 else a2
def esc(s):
    for a in ('%','!','<','>','{','}',';',':','#','"'): s=s.replace(a,'%'+a)
    return s.replace(' ','% ')
# cell -> feature
tags={}
for c in rd('paradigm.tsv'):
    t=[c['tense'],c['aspect'],c['mood'],c['evid'],c['subj']]
    if c['obj']: t.append('O.'+c['obj'])
    tags[c['cell_id']]=(['Do'] if c['cell_id'].startswith('dosbj') else [])+[x for x in t if x]   # D208: do + subjunctive (do şîbo, do şîbîyayêne)
lem_trans={v['lemma']:v['trans'] for v in rd('verbs_kari.tsv')}
PERS={'1sg':'1Sg','2sgm':'2SgM','2sgf':'2SgF','3sgm':'3SgM','3sgf':'3SgF','pl':'Pl'}
KIPTAG={'şertî':'Cnd','waştişî':'Opt','ganîyîye':'Nec'}
ent=collections.OrderedDict(); allsym=set()
def add(lem,cid,surf,neg,var,kip=None,pos='V',extra=()):
    if not surf: return
    t=['+'+pos]+['+'+x for x in tags.get(cid,[cid])]
    if kip: t.append('+'+KIPTAG[kip])
    if neg: t.append('+Neg')
    if var: t.append('+Var')
    t+=['+'+x for x in extra]
    allsym.update(t)
    ent[(lem+''.join(t),surf)]=1
for r in rd('forms_verbs.tsv'):
    add(r['lemma'],r['cell_id'],r['affirmative'],False,False); add(r['lemma'],r['cell_id'],r['negative'],True,False)
for r in rd('forms_alomorf.tsv'):
    _x=('MEB',) if r['source'].startswith(('D146','D147')) else ()   # D146/D147: spelling variants of the Kurdî 5-8 school books, +Var+MEB
    add(r['lemma'],r['cell_id'],r['affirmative_allomorph'],False,True,None,'V',_x); add(r['lemma'],r['cell_id'],r['negative_allomorph'],True,True,None,'V',_x)
# D134: 1pl -îme dialect variant (bikîme, kenîme, kerdîme); fiil_1cogul_ime.tsv
if os.path.exists(os.path.join(h,'verbs_1pl_ime.tsv')):
    for r in rd('verbs_1pl_ime.tsv'):
        add(r['lemma'],r['cell'],r['affirmative'],False,True,None,'V',('Ime',)); add(r['lemma'],r['cell'],r['negative'],True,True,None,'V',('Ime',))
# D111: pluperfect allomorph -bi (kerdbi, amebi, estbi; about 900 tokens in the corpus)
for r in rd('forms_verbs.tsv'):
    if r['cell_id'].startswith('plp'):
        for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
            _f=r[_C.get(_k,_k)]
            if _f.endswith('bî'): add(r['lemma'],r['cell_id'],_f[:-2]+'bi',_neg,True)
# D147: MEB allomorph rows in the mood layer get the +MEB feature
_mebset=set()
for r in rd('forms_alomorf.tsv'):
    if r['source'].startswith(('D146','D147')):
        for _k in ('olumlu_alomorf','olumsuz_alomorf'):
            if r[_C.get(_k,_k)]: _mebset.add((r['lemma'],r['cell_id'],r[_C.get(_k,_k)]))
for r in rd('forms_kip.tsv'):
    var=r['kind']=='alomorf'
    for _k,_neg in (('olumlu',False),('olumsuz',True)):
        _x=('MEB',) if var and (r['lemma'],r['cell'],r[_C.get(_k,_k)].split(' ')[-1]) in _mebset else ()
        add(r['lemma'],r['cell'],r[_C.get(_k,_k)],_neg,var,r['mood'],'V',_x)
for r in rd('copula.tsv'):
    cell=r['cell'].split('.')[0]
    cid=r['cell']; var=r['kind']=='alomorf'
    ex=['Cop'] if r['lemma']=='kopula' else ['Ext']
    if cell=='pstcond':
        tags[cid]=['Pst','Cnd',PERS[cid.split('.')[1]]]

    elif cid not in tags:
        tags[cid]={'prs':['Prs','Ind'],'pst':['Pst','Ind'],'prf':['Prs','Prf','Ind'],'sbj':['Prs','Sbj']}[cell]+[PERS[cid.split('.')[1]]]
    _x=('MEB',) if r['source'].startswith('D147') else ()
    add(r['lemma'],cid,r['affirmative'],False,var,None,'Cop',_x); add(r['lemma'],cid,r['negative'],True,var,None,'Cop',_x)
# D215 ("-ox forms the active participle, -oxe its feminine"; rules Malmîsanij 10.3, forms_ortac.tsv): the active participle is linked to the verb lemma.
# The D190 noun reading of -ox derivatives stays; this verb reading is added beside it.
for _g,_t in (('M',['M']),('F',['F']),('Pl',['Pl'])): tags['ortac.etken.'+_g]=['Ptcp','Act']+_t
_n215=0
for r in (rd('forms_ortac.tsv') if os.path.exists(os.path.join(h,'forms_ortac.tsv')) else []):
    if r['cell'].startswith('ortac.etken.') and '?' not in r['form']:
        add(r['lemma'],r['cell'],r['form'],False,r['kind']!='temel'); _n215+=1
print('D215 active participle:',_n215)
# D108: aspectless present in -û (person-number neutral, dialectal): prs.3sgm affirmative ...no -> ...nû (kenû, benû, şinû, vonû)
_u=[]
for _r in rd('forms_verbs.tsv'):
    if _r['cell_id']=='prs.3sgm': _u.append((_r['lemma'],_r['affirmative']))
for _r in rd('forms_alomorf.tsv'):
    if _r['cell_id']=='prs.3sgm': _u.append((_r['lemma'],_r['affirmative_allomorph']))
for _lem,_f in _u:
    if _f and _f.endswith('no'):
        for _p in ('1sg','3sgm'):   # author: -û is not used for the feminine; not a plural (ê = they)
            _t=['+V','+Prs','+Ind','+'+PERS[_p],'+Var','+Dial']; allsym.update(_t); ent[(_lem+''.join(_t),_f[:-1]+'û')]=1
# D112: only two infinitive types: -ene (fem.) and -iş/-îş (masc.); -ên/-în/-ine/-enî ... imperfect -êne allomorphs
_lems=set(r['lemma'] for r in rd('verbs_kari.tsv'))
for _l in _lems:
    if not _l.endswith('ene'): continue
    _b=_l[:-3]
    _t=['+V','+Inf','+F']; allsym.update(_t); ent[(_l+''.join(_t),_l)]=1
    for _suf in ('iş','îş'):
        _t=['+V','+Inf','+M']; allsym.update(_t); ent[(_l+''.join(_t),_b+_suf)]=1
for r in rd('forms_verbs.tsv'):
    if r['cell_id']=='ipfv':
        for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
            _f=r[_C.get(_k,_k)]
            if _f.endswith('êne'):
                _st=_f[:-3]
                for _suf in ('ên','în','ene','îne','ine','enî','ênî','înî','inî'):
                    add(r['lemma'],'ipfv',_st+_suf,_neg,True)
    if r['cell_id']=='pst.3sgf':
        for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
            _f=r[_C.get(_k,_k)]
            if _f.endswith('ye'): add(r['lemma'],'pst.3sgf',_f[:-1],_neg,True)   # vejîyaye -> vejîyay
# D113: -îme = verb person suffix of the pronoun ma (1pl) (allomorph): in prs/sbj/fut/pst/prf .pl -ê -> -îme (kenê->kenîme, kewtê->kewtîme); -me after a stem in -îy (şîyê->şîme)
for r in rd('forms_verbs.tsv'):
    if r['cell_id'] in ('prs.pl','sbj.pl','fut.pl','pst.pl','prf.pl'):
        for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
            _f=r[_C.get(_k,_k)]
            if _f.endswith('ê'):
                _b=_f[:-1]
                add(r['lemma'],r['cell_id'],_b+'îme',_neg,True)
                if _b.endswith('îy'): add(r['lemma'],r['cell_id'],_b[:-1]+'me',_neg,True)
# D126: standard = the reference dictionary (GXV); headwords redirected with "b. X" (variant/dialect) are not standard.
# Lemmas absent from the dictionary (derived voice, Hunspell, inferred) are not dropped (they stay marked +Tahmin); only known dialect/variant headwords and +Dial are dropped.
_REF=set()
_gp=os.path.join(h,'gxv_headwords.txt')
if os.path.exists(_gp):
    import re as _re
    _std_h=set(); _ref_h=set()
    for _l in open(_gp,encoding='utf-8'):
        if _l.startswith('\t') or ':' not in _l: continue
        _hd,_gl=_l.split(':',1)
        for _p in _re.split(r'[,/]',_hd.split('(')[0]):
            _p=_re.sub(r'-[IVX]+$','',_p.strip().lower())
            if not _p: continue
            (_ref_h if _gl.strip().startswith('b. ') else _std_h).add(_p)
    _REF=_ref_h-_std_h
def _std_ok(e):
    a,sf=e
    if '+Dial' in a or '+diyalekt' in a or '+Taniksiz' in a: return False   # D208: unattested conjugations do not enter spelling checking
    lem=a.split('+')[0].replace('%','').lower()
    if lem in _REF: return False
    if '+Var' in a and a.split('+',1)[1][:3] not in ('N+D','N+I','V+P','V+I') and sf.replace('%','').lower() in _REF: return False
    return True
# D171: corrections applied to all lexc entries before writing; changed ones listed in silinen_d171.tsv
_V171={'Var','Dial','MEB','Kirkan','Dersim','Modan','Qulp','Siverek','Buderan','Piran','Tahmin','Kundo300','Hun','Korpus','korpus','Cewlig','Ort','Kaynasik','Zayif','Ime','Kilise','Sankus','Taniksiz','CermikSiverek','Vakur','Basuri','Merkez','DersimWest','DersimEast','Hezo','Hezan'}
_LOG171=[]
_son207=[]
open(os.path.join(h,'removed_d171.tsv'),'w',encoding='utf-8').write('file\toperation\tanalysis\tsurface_form\tnew\n')
def _fix171(x):
    for o,n in (('\u2019',''),('\u00ac',''),('\u03b3','y'),('i\u0307','i'),('\u00e2','a'),('v\u00eedanj\u00f6r','v\u00eedanjor')): x=x.replace(o,n)
    return x
def _d171(fn,entries,syms):
    L=[]
    def log(op,a,sf,new=''): _LOG171.append((fn,op,a,sf,new))
    for a,sf in entries:
        a2=_fix171(a); s2=_fix171(sf)
        if '+PROPN' not in a2: a2=a2.replace('\u0131','i'); s2=s2.replace('\u0131','i')   # 3: axıri, hıni
        if (a2,s2)!=(a,sf): log('harf',a,sf,s2)
        if any(ch in s2 for ch in '\u00fc\u00f6\u011f\u0131'): log('sil_turkce',a,sf); continue   # 3: no Turkish names or words may remain
        if '\u2026' in s2: log('sil_ucnokta',a,sf); continue
        if '(' in s2:
            n_=re.sub(r'\s*\([^)]*\)','',s2).strip(); a2=re.sub(r'_?\([^)]*\)','',a2); log('ayrac',a,sf,n_); s2=n_
            if not n_: continue
        if ',' in s2:
            tg=a2[a2.index('+'):] if '+' in a2 else ''
            for part in [' '.join(x.split()) for x in s2.split(',') if x.strip()]: L.append((part.replace(' ','_')+tg,part))
            log('virgul_bol',a,sf,s2); continue
        L.append((a2,s2))
    # 1: masculine infinitive -iş (after a consonant) / -yîş (after a vowel); the other is +Var
    for i,(a,sf) in enumerate(L):
        if '+Inf+M' in a and '+Var' not in a and (sf.endswith('iş') or sf.endswith('îş')):
            ok=sf.endswith('yîş') if sf[:-2].endswith('y') else sf.endswith('iş')
            if not ok: L[i]=(a+'+Var',sf); syms.add('+Var'); log('mastar_var',a,sf)
    # 6: Kırkan's 2sg imperative is standard (hewade, pirode, piroke, rafîne, weçîne)
    for i,(a,sf) in enumerate(L):
        for lm in ('hewadayene','pirodayene','pirokerdene','ravistene','weçinîtene'):
            if a==lm+'+V+Prs+Imp+2Sg+Var+Kirkan': L[i]=(lm+'+V+Prs+Imp+2Sg',sf); log('kirkan_std',a,sf)
    # 5: one scheme for pronouns (kisi_zamiri: lemma+PRON+kisi+person+group); oblik>obl, donuslu>reflexive
    M=[]
    for a,sf in L:
        if '+PRON+kişi+' in a: log('sil_zamir_semasi',a,sf); continue
        a2=a.replace('+oblik','+obl').replace('+donuslu','+dönüşlü')
        if a2!=a: syms.update({'+obl','+dönüşlü'}); log('etiket',a,sf,a2)
        M.append((a2,sf))
    L=M
    # 4: X copies: if the lemma has a real part of speech, drop X; if the surface is not recognized otherwise, move it to the single real class
    pos={}; surf={}
    for a,sf in L:
        p_=a.split('+')
        if len(p_)>1 and p_[1]!='X': pos.setdefault(p_[0],set()).add(p_[1]); surf.setdefault(p_[0],set()).add(sf)
    M=[]
    for a,sf in L:
        p_=a.split('+')
        if len(p_)>1 and p_[1]=='X' and p_[0] in pos:
            if sf in surf[p_[0]]: log('sil_X',a,sf); continue
            for P_ in sorted(pos[p_[0]]):   # if the surface is recognized only with X, move it to the lemma's real class(es)
                n_='+'.join([p_[0],P_]+p_[2:]); log('X_tur',a,sf,n_); M.append((n_,sf))
            continue
        M.append((a,sf))
    L=M
    # 2: drop the variant copy of a standard form in the same cell
    std=set()
    for a,sf in L:
        t=a.split('+')
        if not any(x in _V171 for x in t[1:]): std.add((a,sf))
    M=[]; seen=set()
    for a,sf in L:
        t=a.split('+'); b='+'.join([t[0]]+[x for x in t[1:] if x not in _V171])
        if b!=a and (b,sf) in std: log('sil_var_kopya',a,sf); continue
        if (a,sf) in seen: continue
        seen.add((a,sf)); M.append((a,sf))
    with open(os.path.join(h,'removed_d171.tsv'),'a',encoding='utf-8') as f:
        for x in _LOG171: f.write('\t'.join(x)+'\n')
    _LOG171.clear()
    return M
def lexc(fn,entries,syms,name):
    if '_std' not in fn: entries=_d171(fn,entries,syms)
    if fn=='zza_closed.lexc': entries=entries+[e for e in _son207 if e not in set(entries)]   # D207: added after the X-moving rule (D171-4), so existing entries do not change
    # D125: standard layer: separate files without +Dial entries (zza_*_std.lexc)
    if '_std' not in fn:
        lexc(fn.replace('.lexc','_std.lexc'),[e for e in entries if _std_ok(e)],syms,name+' [STANDARD]')
    # D173: analyses are converted to UD features when written (etiket_donustur.py; query with old tags: ud())
    _ue=[]; _us=set(); _seen=set()
    for (a,s) in entries:
        a2=_kokle210(ud(a))
        if (a2,s) in _seen: continue
        _seen.add((a2,s)); _ue.append((a2,s)); _us.update('+'+x for x in a2.split('+')[1:])
    if fn in ('zza_nouns.lexc','zza_nouns_std.lexc') and _sozluk211 and os.path.exists(os.path.join(h,'dictionary_roots_d211.tsv')): _ue=_sozluk211(_ue); _us={'+'+x for a2,_ in _ue for x in a2.split('+')[1:]}   # D211: roots are linked to the GXV dictionary
    with open(os.path.join(h,fn),'w',encoding='utf-8') as f:
        f.write('! '+name+' (D34, generated automatically: generate_lexc.py; tags: D173 UD)\nMultichar_Symbols\n')
        for s in sorted(_us): f.write(s+'\n')
        f.write('\nLEXICON Root\n')
        for (a,s) in _ue: f.write(f'{esc(a)}:{esc(s)} # ;\n')
# D147: MEB infinitive ezafe -ena (wendena, pawitena) for all -ene verbs; attached compound infinitives (qiseykerdene)
for _l in _lems:
    if _l.endswith('ene'):
        _t=['+V','+Inf','+F','+Ez','+Var','+MEB']; allsym.update(_t); ent[(_l+''.join(_t),_l[:-1]+'a')]=1
_t=['+V','+Inf','+F','+Ez','+Var','+MEB']; ent[('şimitene'+''.join(_t),'şimitenê')]=1
for _l,_sf in (('rakewtene','rakewten'),('vîyartene','vîyarten'),('werdene','werden'),('vindetene','vindeten'),('pîştene','pîşten'),('amade_bîyene','amadebîyen')):   # MEB short infinitive -en
    _t=['+V','+Inf','+F','+Var','+MEB']; allsym.update(_t); ent[(_l+''.join(_t),_sf)]=1
for _w in ('qiseykerdene goşdarîkerdene awankerdene kaykerdene muayenekerdene weyîkerdene pîrozkerdene neqlkerdene '
           'kertikkerdene huşkkerdene hazirkerdene deyîrîkerdene pakkerdene naskerdene sergirewtene amadebîyene girêdayene').split():
    for _aux in ('kerdene','girewtene','bîyene','dayene'):
        if _w.endswith(_aux) and len(_w)>len(_aux):
            _lem=(_w[:-len(_aux)]+' '+_aux).replace(' ','_'); break
    else: continue
    for _sf,_t in ((_w,['+V','+Inf','+F','+Var','+MEB']),(_w[:-1]+'a',['+V','+Inf','+F','+Ez','+Var','+MEB'])):
        allsym.update(_t); ent[(_lem+''.join(_t),_sf)]=1
# D124: allomorphs ni- ~ nî- of the negative prefix nê- (nibeno, nizano, nîşeno); +Var+Dial (Vate corpus test: ni- about 1900, nî- about 400 tokens)
allsym.update(['+Var','+Dial'])
for (_a,_s) in list(ent.keys()):
    if '+Neg' in _a and _s.startswith('nê') and not _a.endswith('+Var+Dial') and '+MEB' not in _a:   # D214: ni-/nî- combined with MEB spelling has no source and is not generated
        for _p in ('ni','nî'):
            ent[(_a+('' if '+Var' in _a else '+Var')+'+Dial',_p+_s[2:])]=1
        if _s.startswith('nêa'):   # D129: nê+ameyêne -> nîyamêne (verbs starting with a-: nî+y+a...)
            ent[(_a+('' if '+Var' in _a else '+Var')+'+Dial','nîy'+_s[2:])]=1
# D149 (checked list, "take as dialect"): dialect layer +Var+Dial+<Dialect>; forms converted to the Vate alphabet
def _dl(lem,cid,surf,neg,ag):
    add(lem,cid,surf,neg,True,None,'V',('Dial',)+((ag,) if ag and ag!='-' else ()))
_ndl=collections.Counter()
if os.path.exists(os.path.join(h,'dial_d149.tsv')):
    for r in rd('dial_d149.tsv'):
        _dl(r['lemma'],r['cell'],r['affirmative'],False,r['dialect']); _dl(r['lemma'],r['cell'],r['negative'],True,r['dialect']); _ndl['sözlüksel']+=1
pass   # D193: attached estbîme removed; the copula never fuses with est/çin
_s3={v['lemma']:v['s3'] for v in rd('verbs_kari.tsv')}
for r in rd('forms_verbs.tsv'):
    l,c=r['lemma'],r['cell_id']
    for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
        f=r[_C.get(_k,_k)]
        if not f: continue
        if c=='prs.pl' and f.endswith('ê'):
            _dl(l,c,f[:-1]+'im',_neg,'CermikSiverek'); _ndl['prs.pl -im (Paul s.84)']+=1     # kenim; D213: the form belongs to Paul's own region (Çermik-Siverek), not Büderan (Büderan attestations are in dial_d213.tsv)
            _dl(l,c,f[:-1]+'î',_neg,'Modan'); _ndl['prs.pl -î (Yıldız s.265 Ç7)']+=1  # kenî
        if c=='prs.1sg' and f.endswith('a'):
            _dl(l,c,f[:-1]+'ûne',_neg,'Dersim'); _dl(l,c,f+'ne',_neg,'Dersim'); _ndl['prs.1sg -ûne/-ane (Selcan s.468)']+=2
            _dl(l,c,f+'n',_neg,'Siverek'); _ndl['1sg -an (Todd s.58)']+=1
        if c=='pst.1sg' and f.endswith('a'):
            _dl(l,c,f+'n',_neg,'Siverek'); _ndl['1sg -an (Todd s.58)']+=1
        if c=='sbj.1sg' and f.endswith('î'):
            _dl(l,c,f[:-1]+'an',_neg,'Siverek'); _ndl['1sg -an (Todd s.58)']+=1
            _dl(l,c,f[:-1]+'a',_neg,'CermikSiverek'); _ndl['sbj.1sg -a (Paul s.85)']+=1
        if c=='pst.pl' and f.endswith('ê') and _s3.get(l,'x')[-1:] not in V:
            _dl(l,c,f[:-1]+'î',_neg,'Dersim'); _dl(l,c,f[:-1]+'î',_neg,'Siverek'); _ndl['pst.pl -î (Paul s.88, Selcan s.492, Todd s.61)']+=2
        if c=='ipfv' and f.endswith('êne'):
            _dl(l,c,f[:-2],_neg,'CermikSiverek'); _ndl['ipfv -ê (Paul s.89)']+=1
    if c=='sbj.3sgm':
        for _ag in ('Dersim','CermikSiverek','Siverek'): _dl(l,'sbj.3sgf',r['affirmative'],False,_ag); _dl(l,'sbj.3sgf',r['negative'],True,_ag)   # D213: regions of the three sources
        _ndl['sbj.3sgf = -o (Selcan s.467, Paul s.85, Todd s.64)']+=1
print('D149 verbs:',dict(_ndl))
# D151: Modan loss of -en- (present = subjunctive stem + person suffix; Yıldız 2023 pp.265-273, Table 48 p.276; Malmîsanij 2015 pp.218-219) and Dêrsim 1pl -îme (Selcan 1998 pp.467, 492), +Var+Dial+<Dialect>
_vk={v['lemma']:v for v in rd('verbs_kari.tsv')}
_n151=collections.Counter()
for r in rd('forms_verbs.tsv'):
    l,c=r['lemma'],r['cell_id']; v=_vk.get(l)
    if v and c.startswith('prs.') and v['s2'] and v['s1'] and v['s1'][0]==v['s2'][0]:
        pv=v.get('preverb','') or ''
        for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
            f=r[_C.get(_k,_k)]
            if len(f)>3 and f[-3:-1]=='en' and f[-1] in 'aîoê':
                sf=pv+('nê' if _neg else '')+v['s2']+f[-1]
                if sf!=f: _dl(l,c,sf,_neg,'Modan'); _n151['Modan loss of -en-']+=1
    if c in ('prs.pl','sbj.pl','fut.pl','pst.pl','prf.pl'):
        for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
            f=r[_C.get(_k,_k)]
            if f.endswith('ê'): _dl(l,c,f[:-1]+'îme',_neg,'Dersim'); _n151['Dêrsim 1pl -îme']+=1
_dl('vindetene','prs.1sg','vindera',False,'Modan')   # Yıldız 2023 Table 48 p.276 (stem vinder-)
add('ameyene','imp.2sg','mê',True,False)   # D151: mê, the negative of bê, is standard (not +Var); mêre also stays standard
# D153 ("bê and bêre are both standard"): 2sg imperative bê of ameyene is standard; the +Var row of alomorf_form.tsv (corpus bê 16011) was moved here
add('ameyene','imp.2sg','bê',False,False)
# D154: Modan copula variants (Yıldız 2023): 53 "Ez dimlî yane" (1sg variant), 54 "Ma dimlî wî/yî" (dialect copula)
for _c,_sf in (('1Sg','yane'),('Pl','yî'),('Pl','wî')):
    _t=['+Cop','+Prs','+Ind','+'+_c,'+Var','+Dial','+Modan']; allsym.update(_t); ent[('kopula'+''.join(_t),_sf)]=1
# D155: Kırkan 2020 imperatives are +Var+Kirkan (kirkan_d155.tsv); 2sg imperative of ronayene is standard birone (robine removed)
if os.path.exists(os.path.join(h,'kirkan_d155.tsv')):
    for r in rd('kirkan_d155.tsv'): add(r['lemma'],r['cell'],r['form'],r['negative']=='evet',True,None,'V',('Kirkan',))
ent.pop(('ronayene+V+Prs+Imp+2Sg','robine'),None); add('ronayene','imp.2sg','birone',False,False)
# D152: compound verbs (bilesik_fiil.tsv, 82); the noun part is tagged as a separate word, the light verb gets its own analysis
# lemma_lightverb+V+Cmp+Nom (noun without ezafe) and +V+Cmp+Nom+Ez+{M,F,Pl} (noun with ezafe: qaytê mi bike, venga ci da)
_ncmp=0
if os.path.exists(os.path.join(h,'compound_verbs.tsv')):
    for r in rd('compound_verbs.tsv'):
        _t=['+V','+Cmp','+Nom']; allsym.update(_t); ent[(r['lemma']+''.join(_t),r['noun_part'])]=1; _ncmp+=1
        for _x in filter(None,r['ezafe_forms'].split(',')):
            _sf,_g=_x.split(':'); _t=['+V','+Cmp','+Nom','+Ez','+'+_g]; allsym.update(_t); ent[(r['lemma']+''.join(_t),_sf)]=1; _ncmp+=1
print('D152 compound verb entries:',_ncmp)
print('D151:',dict(_n151))
# D156b: all standard robin- forms of ronayene are biron-; in roniştene the standard imperative (+Imp) robin- > biron-. +Var entries (MEB, Ime...) unchanged.
_rb=0
for (_a,_s) in list(ent.keys()):
    if '+Var' in _a or not _s.startswith('robin'): continue
    if _a.startswith('ronayene+V+') or (_a.startswith('roniştene+V+') and '+Imp+' in _a):
        del ent[(_a,_s)]; ent[(_a,'biron'+_s[5:])]=1; _rb+=1
print('D156b robin>biron:',_rb)
# D158 ("split by corpus ratio"): prefixed verbs form two classes (preverb_sinif.tsv, corpus ratios in preverb_dogrulama_2026-12/).
# lexicalized and mixed-preposed: bi-/nê-/me- precede the whole verb (biverde, nêverda) = standard; the old inside form (verbide) is +Var. mixed-inside: engine form standard, preposed form +Var. separable and unclear: unchanged.
if os.path.exists(os.path.join(h,'preverb_sinif.tsv')):
    _vk={v['lemma']:v for v in rd('verbs_kari.tsv')}; _n158=collections.Counter()
    for r_ in rd('preverb_sinif.tsv'):
        if r_['standard_order'] not in ('önüne','araya') or r_['class_name']=='ayrılabilir': continue
        l=r_['lemma']; pv=r_['preverb_part']; v=_vk.get(l)
        if not v: continue
        stems=[x for x in (v['s1'],v['s2'],v['s3']) if x]
        def _rev(tok):
            if not tok.startswith(pv): return None
            rest=tok[len(pv):]
            for X in ('bi','nê','me'):
                if rest.startswith(X) and not any(rest.startswith(st[:3]) for st in stems if len(st)>=3) and any(rest[len(X):].startswith(st[:2]) for st in stems):
                    return X+pv+rest[len(X):]
            return None
        for (_a,_s) in list(ent.keys()):
            if not _a.startswith(l+'+V+') or '+Var' in _a: continue
            toks=_s.split(' '); new=[_rev(t) or t for t in toks]
            if new==toks: continue
            ns=' '.join(new)
            if r_['standard_order']=='önüne':
                del ent[(_a,_s)]; ent[(_a,ns)]=1; ent[(_a+'+Var',_s)]=1; _n158['preposed standard']+=1
            else:
                ent[(_a+'+Var',ns)]=1; _n158['preposed +Var']+=1
    print('D158 preverb class:',dict(_n158))
# D162 ("bib- standard, biber- variant"): the subjunctive of bîyene (and future, conditional, optative, necessitative built on it) is standard with stem bib-:
# biberî>bibî, bibera>biba, bibero>bibo, biberê>bibê; negative nêberî>nêbî etc. The old biber- form is +Var. Imperative (+Imp) unchanged.
_M162={'biberî':'bibî','bibera':'biba','bibero':'bibo','biberê':'bibê','nêberî':'nêbî','nêbera':'nêba','nêbero':'nêbo','nêberê':'nêbê'}
_n162=0
for (_a,_s) in list(ent.keys()):
    if not _a.startswith('bîyene+V+') or '+Var' in _a or '+Imp' in _a: continue
    _t=_s.split(' '); _nt=[_M162.get(x,x) for x in _t]
    if _nt==_t: continue
    del ent[(_a,_s)]; ent[(_a,' '.join(_nt))]=1; ent[(_a+'+Var',_s)]=1; _n162+=1
# D162b: imperative of bîyene 2sg bibe / mebe, 2pl bibê / mebê standard; bibere, biberê, mebere, meberê (forms of berdene) are +Var under bîyene.
_I162={'bibere':'bibe','biberê':'bibê','mebere':'mebe','meberê':'mebê'}
for (_a,_s) in list(ent.keys()):
    if not _a.startswith('bîyene+V+Prs+Imp+2') or '+Var' in _a or _s not in _I162: continue
    del ent[(_a,_s)]; ent[(_a,_I162[_s])]=1; ent[(_a+'+Var',_s)]=1; _n162+=1
print('D162 bîyene bib-:',_n162)
# D163: forms with stems biber-/nêber-/meber- (subjunctive and imperative of berdene) removed from bîyene entirely; they stay under berdene. Removed: silinen_d163.tsv.
_d163=[(_a,_s) for (_a,_s) in ent if _a.startswith('bîyene+V+') and any(x.startswith(('biber','nêber','meber')) for x in _s.split(' '))]
with open(os.path.join(h,'removed_d163.tsv'),'w',encoding='utf-8',newline='\n') as _f:
    _f.write('analysis\tsurface\n')
    for _k in sorted(_d163): _f.write(_k[0]+'\t'+_k[1]+'\n'); del ent[_k]
print('D163 bîyene biber- silinen:',len(_d163))
# D164 ("wa o bero, wa ê berê"): 3rd-person imperative of berdene without bi-: 3sg bero, 3pl berê; negative with me- (mebero, meberê; corpus "wa mebero"). bîyene-shaped bibo/bibê/mebo/mebê and -îme forms removed from berdene.
_r164=[k for k in ent if k[0].startswith(('berdene+V+Prs+Imp+3Sg','berdene+V+Prs+Imp+3Pl'))]
for _k in _r164: del ent[_k]
for _c,_p,_n in (('3Sg','bero','mebero'),('3Pl','berê','meberê')):
    ent[('berdene+V+Prs+Imp+'+_c,_p)]=1; ent[('berdene+V+Prs+Imp+'+_c+'+Neg',_n)]=1
print('D164 berdene emir 3:',len(_r164),'silindi, 4 eklendi:',sorted(_r164))
# D166: raverde/raverdê, thought to be fused, are the imperative of raverdayene without bi-, +Var
if os.path.exists(os.path.join(h,'fused_moved_d166.tsv')):
    for r_ in rd('fused_moved_d166.tsv'):
        if r_['upos']=='VERB':
            _t=['+V']+['+'+x for x in r_['tag'].split('+')]; allsym.update(_t); ent[(r_['lemma']+''.join(_t),r_['word'])]=1
# D168: short subjunctive stem bik- (bikî, bika, biko, bikê) of kerdene is +Var; standard biker- stays (corpus bikî 4649, bika 5087, biko 2818, bikê 1298)
_k168={'bikerî':'bikî','bikera':'bika','bikero':'biko','bikerê':'bikê'}
_n168=0
for (_a,_s) in list(ent.keys()):
    if _a.startswith('kerdene+V+Prs+Sbj+') and _s in _k168:
        ent[(_a if '+Var' in _a else _a+'+Var',_k168[_s])]=1; _n168+=1
print('D168 kerdene short stem +Var:',_n168)
# D170 (consistency): surfaces arising from an empty negative allomorph ("eke ", "") are discarded
_r170=[k for k in ent if not k[1].strip() or k[1]!=k[1].strip()]
for _k in _r170: del ent[_k]
print('D170 empty surfaces removed:',len(_r170))
# D172: past plural of vîyartene is standard vîyartê (MEB vîyartîy stays +Var)
ent[('vîyartene+V+Pst+Ind+Pl','vîyartê')]=1; ent[('vîyartene+V+Pst+Ind+Pl+Neg','nêvîyartê')]=1
# D186: in all present-stem subjunctive moods 1sg takes both -î and -a; 1pl takes both -ê and -îme in all present-stem constructions:
# (1) 1sg subjunctive (Prs+Sbj+1Sg, Fut+Ind+1Sg; conditional/optative/necessitative mood layer included): -a standard beside -î (bikerî / bikera, wa nêkera, do bikera).
# (2) 1pl present-stem constructions (Prs+Ind+Pl, Prs+Sbj+Pl, Fut+Ind+Pl; mood layer included): -îme standard beside -ê (kenê / kenîme, wa bikerîme, eke kenîme); -me after -îy (D113).
# If the source entry is standard the new form is standard; forms derived from +Var entries stay +Var. Not applied to +Dial entries. +Var/+Ime/+Dial copies of the same surface drop in D171.
_re186=re.compile(r'^[^+]+\+V\+(Prs\+Sbj\+1Sg|Fut\+Ind\+1Sg|Prs\+Ind\+Pl|Prs\+Sbj\+Pl|Fut\+Ind\+Pl|Pst\+Ind\+Pl|Prs\+Prf\+Ind\+Pl|Pst\+Prf\+Ind\+(?:Nfh\+)?Pl)(\+(Cnd|Opt|Nec))?(\+Neg)?(\+.*)?$')
_n186=collections.Counter(); _new186=[]
for (_a,_s) in list(ent.keys()):
    _m=_re186.match(_a)
    if not _m or '+Dial' in _a or '+Imp' in _a: continue
    _tk=_s.split(' '); _w=_tk[-1]; _cands=[]
    if _m.group(1).endswith('1Sg'):
        if _w.endswith('î'): _cands=[_w[:-1]+'a']
    elif _w.endswith('ê'):
        _b=_w[:-1]; _cands=[_b+'îme']+([(_b[:-1]+'me',True)] if _b.endswith('îy') else [])   # D193: after -îy the standard is -îyîme; -me (abibirîme) is +Var
    for _c in _cands:
        _fv=False
        if isinstance(_c,tuple): _c,_fv=_c   # D193: (form, forced variant)
        _ns=' '.join(_tk[:-1]+[_c])
        _std=('+Var' not in _a) and not _fv
        _a2=_a
        if _std:
            for _x in ('+Var','+Ime'): _a2=_a2.replace(_x,'')
        elif _fv and '+Var' not in _a2: _a2=_a2+'+Var'; allsym.add('+Var')
        if (_a2,_ns) not in ent:
            ent[(_a2,_ns)]=1; _new186.append((_a2,_ns)); _n186[('1sg -a' if _m.group(1).endswith('1Sg') else '1pl -îme')+(' standart' if _std else ' +Var')]+=1
with open(os.path.join(h,'forms_d186.tsv'),'w',encoding='utf-8',newline='\n') as _f:
    _f.write('analysis\tsurface\n')
    for _k in _new186: _f.write(_k[0]+'\t'+_k[1]+'\n')
print('D186 1sg -a / 1pl -îme:',dict(_n186))
# D186b: scope is 1sg subjunctive (-a, including 1sg future do bikera) and plural of indicative+subjunctive (-îme); every subject cell with -ê in 1pl (prs, sbj, fut, pst, prf) also takes -îme. Copula 1pl -îme/-me (kopula.tsv prs.pl allomorph) becomes standard;
# in ergative verbs (transitive past/perfect) with object ma (1pl) the verb takes -îme: kerdî > kerdîme, kerdê > kerdîme (+O.1Pl).
_nk=0   # D189: copula 'me' is not standard (the copula does not fuse), stays +Var
for (_a,_s) in list(ent.keys()):
    if _a.startswith('kopula+Cop+Prs+Ind+Pl') and '+Var' in _a and _s in ('îme','nîme') and '+Dial' not in _a:
        del ent[(_a,_s)]; ent[(_a.replace('+Var','',1),_s)]=1; _nk+=1
_no=0
_OC=('pst.tr.objpl','prf.tr.objpl','plp.tr.objpl','nfp.tr.objpl','sbjprf.tr.objpl','dosbjprf.tr.objpl')
def _ma186(_f):
    return _f[:-1]+'îme' if _f and _f[-1] in 'îê' else None
# D191: two separate standard sets for object ma, never mixed: (1) î/ê set: kerdî, kerdê, kerdîbî (same surface as 3pl object); (2) îme/bîme set: kerdîme, kerdbîme. In plp/nfp the îme form carries no 3pl object suffix (yî): no kerdîbîme, but kerdbîme (objm form + me).
_FV={(r_['lemma'],r_['cell_id']):r_ for r_ in rd('forms_verbs.tsv')}
_FK={(r_['lemma'],r_['cell'],r_['mood']):r_ for r_ in rd('forms_kip.tsv') if r_['kind']=='temel'}
def _taban191(_cell,_get):
    # plp/nfp: the îme form is built from the objm base (kerdbî > kerdbîme); pst/prf: from the objpl form (kerdî > kerdîme)
    return _get(_cell.replace('.objpl','.objm')) if _cell.startswith(('plp','nfp')) else _get(_cell)
for r in rd('forms_verbs.tsv'):
    if r['cell_id'] in _OC:
        _t0=['+'+x for x in tags[r['cell_id']][:-1]]+['+O.1Pl']
        for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
            _t=['+V']+_t0+(['+Neg'] if _neg else [])
            if r[_C.get(_k,_k)] and r[_C.get(_k,_k)][-1] in 'îê':   # (1) î/ê set: same surface as 3pl
                allsym.update(_t); ent[(r['lemma']+''.join(_t),r[_C.get(_k,_k)])]=1; _no+=1
            _bf=_taban191(r['cell_id'],lambda c_: _FV.get((r['lemma'],c_),{}).get(_C.get(_k,_k)))
            _n=_ma186(_bf) if _bf else None
            if _n:
                allsym.update(_t); ent[(r['lemma']+''.join(_t),_n)]=1; _no+=1
                if r['cell_id'] in ('pst.tr.objpl','prf.tr.objpl') and _n.endswith('îyîme'):   # D199: dîyîme standard, dîme +Var
                    _tv=_t+['+Var']; allsym.update(_tv); ent[(r['lemma']+''.join(_tv),_n[:-5]+'îme')]=1; _no+=1
for r in rd('forms_kip.tsv'):
    if r['cell'] in _OC and r['kind']=='temel':
        _t0=['+'+x for x in tags[r['cell']][:-1]]+['+O.1Pl','+'+KIPTAG[r['mood']]]
        for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
            _t=['+V']+_t0+(['+Neg'] if _neg else [])
            _tk=r[_C.get(_k,_k)].split(' ')
            if _tk[-1] and _tk[-1][-1] in 'îê':
                allsym.update(_t); ent[(r['lemma']+''.join(_t),r[_C.get(_k,_k)])]=1; _no+=1
            _bf=_taban191(r['cell'],lambda c_: _FK.get((r['lemma'],c_,r['mood']),{}).get(_C.get(_k,_k)))
            if _bf:
                _bk=_bf.split(' '); _n=_ma186(_bk[-1])
                if _n:
                    allsym.update(_t); ent[(r['lemma']+''.join(_t),' '.join(_bk[:-1]+[_n]))]=1; _no+=1
                    if r['cell'] in ('pst.tr.objpl','prf.tr.objpl') and _n.endswith('îyîme'):   # D199: eke dîme +Var
                        _tv=_t+['+Var']; allsym.update(_tv); ent[(r['lemma']+''.join(_tv),' '.join(_bk[:-1]+[_n[:-5]+'îme']))]=1; _no+=1
print('D186b kopula -îme standart:',_nk,'ma nesne -îme:',_no)
# D193 ("şima conjugation is missing"): person distinction in the plural of present, future, subjunctive (subject directly).
# ma (1pl): -ê, -îme, -me after -îy; şima (2pl): -ê, -î; ê (3pl): -ê, -î. Person analyses are added; the person-neutral Pl analysis is kept.
# Past and perfect are not in this block: in transitive past the subject is oblique and the verb agrees with the object (Person[obj]); intransitives decided separately.
_D193_CELLS=('prs.pl','sbj.pl','fut.pl','pst.pl','prf.pl','plp.pl','nfp.pl','sbjprf.pl','dosbjprf.pl')   # D195: ma/şima/ê distinction also in the intransitive past (ameyê Person=1/2/3; ma -îme)
_D193_PERS=('1Pl','2Pl','3Pl')
for r in rd('forms_verbs.tsv'):
    if r['cell_id'] not in _D193_CELLS: continue
    for _neg,_k in ((False,'olumlu'),(True,'olumsuz')):
        _f=r[_C.get(_k,_k)]
        if not _f or _f[-1] not in 'êî': continue
        if r['lemma']=='bîyene':   # D201 (in line with D162/D163): biber-/nêber- must not leak into bîyene
            _f=' '.join({'biberê':'bibê','nêberê':'nêbê'}.get(x,x) for x in _f.split(' '))
        for _p in _D193_PERS:
            add(r['lemma'],r['cell_id'],_f,_neg,False,None,'V',(_p,))
        if _f.endswith('ê'):   # D201: ma (1pl) -îme/-yîme is STANDARD in all tenses (var=False); short -me after -îy stays +Var
            _b=_f[:-1]
            add(r['lemma'],r['cell_id'],_b+'îme',_neg,False,None,'V',('1Pl',))
            if _b.endswith('îy'): add(r['lemma'],r['cell_id'],_b[:-1]+'me',_neg,True,None,'V',('1Pl',))
# D207 ("add as non-standard allomorph, variant and dialect"): dialect layer from Akdağ 2025 (Kilîse, Şankuş) and Qetekonij 2018 (Şankuş), +Var+Dial+Kilise / +Var+Dial+Sankus
# dial_d207.tsv: forms attested in the sources (kind V verb, K copula, N noun, A adjective, C closed class; with page and example number). dial_d207_kural.tsv: suffix rules that hold without exception in the attestations. The standard layer is unchanged.
_d207=rd('dial_d207.tsv') if os.path.exists(os.path.join(h,'dial_d207.tsv')) else []
# D213: dial_d213.tsv: Sermiyan 2019 (DersimWest = Şixhesenan, DersimEast = Dêsiman), Sermiyan 2026 (Hezo), Şanlı 2017 (Hezan).
# Page-numbered attestations only; no rules. Rows identical to the standard form or without a counterpart in the engine are listed with reasons in dial_d213_alinmayan.tsv.
if os.path.exists(os.path.join(h,'dial_d213.tsv')): _d207=_d207+rd('dial_d213.tsv')
_n207=collections.Counter(); _var207=set()
def _ek207(e_,sy_,lem,tg,sf):
    _t=['+'+x for x in tg]; sy_.update(_t); e_[(lem+''.join(_t),sf)]=1
for r in _d207:
    if r['kind'] not in ('V','K'): continue
    c=r['cell']; _x=['Neg'] if r['negative']=='1' else []; _y=['Var','Dial',r['dialect']]
    if r['kind']=='K': _tg=c.split('+')+_x+_y[:2]+([r['suffix_form']] if r['suffix_form'] else [])+_y[2:]
    elif c=='Inf': _tg=['V','Inf',r['suffix_form']]+_x+_y
    elif r['suffix_form'].startswith('O.'): _tg=['V']+[x for x in tags[c.replace('obj*','objpl')] if not x.startswith('O.')]+[r['suffix_form']]+_x+_y
    else: _tg=['V']+tags[c]+_x+_y[:2]+([r['suffix_form']] if r['suffix_form'] else [])+_y[2:]
    _ek207(ent,allsym,r['lemma'],_tg,r['form']); _var207.add((r['lemma'],c,r['suffix_form'],r['negative'],r['dialect'])); _n207[r['kind']+' '+r['dialect']]+=1
if os.path.exists(os.path.join(h,'dial_d207_kural.tsv')):
    _fv207=[(r['lemma'],r['cell_id'],r['affirmative'],r['negative']) for r in rd('forms_verbs.tsv')]+[(l_,'Inf',l_,'') for l_ in _vk]
    for k_ in rd('dial_d207_kural.tsv'):
        for l,c,_o,_z in _fv207:
            if c!=k_['cell'] or l not in _vk or _vk[l].get('preverb'): continue   # preverbal verbs use the dialect preverb separately; rule not applied
            for _neg,f in (('0',_o),('1',_z)):
                if not f.endswith(k_['old_ending']) or (l,c,k_['suffix_form'],_neg,k_['dialect']) in _var207: continue   # the rule does not apply to attested cells
                if _neg=='1' and c=='fpf': continue   # these dialects negate with me-; the attested ones are in the list
                if re.search('an|am',f): continue   # an/am become ûn/on in these dialects; no unattested stems are generated
                if k_['dialect']=='Sankus' and (re.search('[kg]',f) or (re.search('[aeêiîouû][bd][aeêiîouû]',f) and not f.startswith('do bi'))): continue   # Şankuş k > ç, g > c, b > v, d > r
                _g=f[:-len(k_['old_ending'])]
                if c.startswith('pst') and _g.endswith('y'): continue
                if c=='fpf' and _g.endswith('ay'): _g=_g[:-2]
                _tg=['V','Inf',k_['suffix_form']] if c=='Inf' else ['V']+tags[c]
                _tg+=(['Neg'] if _neg=='1' else [])+['Var','Dial']+([k_['suffix_form']] if k_['suffix_form'] and c!='Inf' else [])+[k_['dialect']]
                _ek207(ent,allsym,l,_tg,_g+k_['new_ending']); _n207['kural '+k_['dialect']+' '+c]+=1
print('D207 verbs:',dict(_n207))
# D208 ("apply the missing four tenses as unattested"): sbjprf (kerdbo), sbjplp (şîbîyayêne), dosbjprf (do şîbo), dosbjplp (do şîbîyayêne).
# Unit of attestation: stem type x cell. Attested in the corpus: intransitive 1sg, 3sgM, 3pl and transitive O.3sgM, O.3sgF, O.3pl with consonant-final stems; with vowel-final stems only dayene O.3sgM affirmative (dabo).
# All others get +Taniksiz (Source=Unattested). Dialect variants nê- > ni-/nî- are not generated in these cells.
_inf208={v['lemma']:v['inf'] for v in rd('verbs_kari.tsv')}
_TAN208=('1Sg','3SgM','Pl','3Pl','O.3SgM','O.3SgF','O.3Pl')
_n208=collections.Counter()
for (_a,_s) in list(ent.keys()):
    _p=_a.split('+')
    if 'V' not in _p[1:2] or 'Sbj' not in _p or 'Prf' not in _p: continue
    if 'Dial' in _p:
        if not any(x in _p for x in ('Kilise','Sankus')): del ent[(_a,_s)]
        continue
    _uns=_inf208.get(_p[0],'a')[-1:] not in V+'y'
    _ok='Prs' in _p and 'Do' not in _p and any(x in _p for x in _TAN208) and (_uns or (_p[0]=='dayene' and 'O.3SgM' in _p and 'Neg' not in _p and 'Cnd' not in _p)) and not _s.endswith('îme')
    if _ok: _n208['attested patterns']+=1; continue
    del ent[(_a,_s)]; allsym.add('+Taniksiz'); ent[(_a+'+Taniksiz',_s)]=1; _n208['tanıksız']+=1
print('D208:',dict(_n208))
lexc('zza_verbs.lexc',list(ent.keys()),allsym,'Zazaki verb + copula full-form lexc')
# nouns
nouns={n['lemma']:n for n in rd('nouns.tsv')}; cells=rd('noun_paradigm.tsv')
# D93: Hunspell .dic nouns (nouns_hunspell.tsv); only the two verified classes: feminine in -e (strip e) and consonant-final masculine
if os.path.exists(os.path.join(h,'nouns_hunspell.tsv')):
    for n in rd('nouns_hunspell.tsv'):
        l=n['lemma']
        if l in nouns or not l: continue
        if (n['class']=='F' and l.endswith('e')) or (n['class']=='M' and l[-1] not in V):
            nouns[l]=n
        elif n['class'] in ('F','M') and l.isalpha() and l[0].islower():
            n=dict(n); n['tahmin']='1'; nouns[l]=n   # D96: unverified class: same paradigm + y-glide rule (build)
# D102: homonymous nouns (same spelling, different gender): key lemma|class
if os.path.exists(os.path.join(h,'nouns_homonyms.tsv')):
    for n in rd('nouns_homonyms.tsv'):
        n=dict(n)
        if n['class']=='M' and n['lemma'][-1] in V: n['tahmin']='1'
        nouns[n['lemma']+'|'+n['class']]=n
# D184: derivatives attested in the corpus with suffixes of rules K313-K327 (turetme_turevler_d184.tsv)
_drv=lambda e: 'Drv_'+e.strip('-').replace('ê','e').replace('î','i').replace('ş','s')   # D190: UD value in ASCII (yîş > Yis)
_d184=rd('derivatives_d184.tsv') if os.path.exists(os.path.join(h,'derivatives_d184.tsv')) else []
_d184n={r_['derivative']:_drv(r_['suffix_form']) for r_ in _d184 if r_['pos']=='N'}
for r_ in _d184:
    if r_['pos']=='N' and r_['derivative'] not in nouns:
        nouns[r_['derivative']]={'lemma':r_['derivative'],'class':r_['class_name'],'stem':r_['derivative'],'plural_only':'0','canli':'','source':'D184 derivation '+r_['suffix_form']}
# D190/D189: -ox derivatives are nouns; second-layer derivation (-îye) nouns; features (output of turetme_d190.py)
_r190=lambda f: rd(f) if os.path.exists(os.path.join(h,f)) else []
_ox190=_r190('derivation_ox_d190.tsv'); _ox190set={r_['lemma'] for r_ in _ox190}
for r_ in _ox190:
    if r_['lemma'] not in nouns: nouns[r_['lemma']]={'lemma':r_['lemma'],'class':r_['gender'],'stem':r_['lemma'],'plural_only':'0','canli':'','source':'D190 -ox noun'}
_t2190=_r190('derivation_layer2_d190.tsv')
for r_ in _t2190:
    if r_['pos']=='N' and r_['lemma'] not in nouns: nouns[r_['lemma']]={'lemma':r_['lemma'],'class':'F','stem':r_['lemma'],'plural_only':'0','canli':'','source':'D190 TÜR2 -'+r_['tur2']}
_tag190={}
for r_ in _r190('derivation_tags_d190.tsv'): _tag190[r_['lemma']]=['+'+_drv(r_['tur1'])]+(['+Drv2_'+r_['tur2'].replace('î','i')] if r_['tur2'] else [])
for r_ in _t2190: _tag190[r_['lemma']]=['+'+_drv(r_['tur1']),'+Drv2_'+r_['tur2'].replace('î','i'),'+Korpus']
for r_ in _d184:
    if r_['suffix_form']=='-ox': _tag190[r_['derivative']]=['+'+_drv(r_['suffix_form']),'+Korpus']
# D206: -dar/-kar/-ker/-baz/-van derivatives are masculine nouns as well as adjectives (turetme_isim_d206.py output)
for r_ in _r190('derivation_nouns_d206.tsv'):
    if r_['lemma'] in nouns: continue
    nouns[r_['lemma']]={'lemma':r_['lemma'],'class':r_['gender'],'stem':r_['lemma'],'plural_only':'0','canli':'','source':'D206 noun '+r_['suffix_form']}
    if r_['suffix_form']: _tag190.setdefault(r_['lemma'],['+'+_drv(r_['suffix_form'])]+(['+Korpus'] if r_['corpus_note']=='yes' else []))
def _etiketle190(ent_,sym_,pos_):
    _n=0
    for (_a,_s) in list(ent_.keys()):
        _p=_a.split('+')
        if _p[0] in _tag190 and len(_p)>1 and _p[1]==pos_ and not any(x.startswith('Drv') for x in _p):
            del ent_[(_a,_s)]; _t=_tag190[_p[0]]; sym_.update(_t)
            ent_[('+'.join(_p[:2])+''.join(_t)+'+'+'+'.join(_p[2:]),_s)]=1; _n+=1
    return _n
def build(stem,strip,suf):
    if not suf: return stem
    if strip and stem.endswith(strip): stem=stem[:-len(strip)]
    elif suf and suf[0] in V and stem[-1] in V: stem+='y'
    return stem+suf
nent=collections.OrderedDict(); nsym=set()
for n in nouns.values():
    for c in cells:
        if c['class']!=n['class']: continue
        t=['+N','+'+c['def'],'+'+c['number'],'+'+c['rewş'].replace('_','.'),'+'+n['class']]
        if n.get('tahmin'): t.append('+Tahmin')
        _b=build(n['stem'],c['strip'],c['suffix'])
        if n['stem'].endswith('ya') and _b.startswith(n['stem']+'y'): continue   # D123: no komeleya+y+ê (double suffix)
        nsym.update(t); nent[(n['lemma']+''.join(t),_b)]=1
# D104: plural rules and ambiguity allomorphs (+Var) from the thesis (Yildizhan); documented in noun_cogul_belirsiz.tsv
def _addn(n,cell,surf,extra=()):
    t=['+N','+'+cell['def'],'+'+cell['number'],'+'+cell['rewş'].replace('_','.'),'+'+n['class'],'+Var']+['+'+x for x in extra]
    if n.get('tahmin'): t.append('+Tahmin')
    nsym.update(t); nent[(n['lemma']+''.join(t),surf)]=1
_pl=[c for c in cells if c['number']=='Pl' and c['rewş']=='sade']
_isg=[c for c in cells if c['def']=='Indef' and c['number']=='Sg' and c['rewş']=='sade' and c['class']=='M']
for n in nouns.values():
    st=n['stem']
    for c in _pl:
        if n['class']=='F' and st.endswith('îye'): _addn(n,c,st[:-3]+'î' if c['def']=='Indef' or True else st)   # mîye->mî, cenîye->cenî
        if n['class']=='F' and st.endswith('a') and len(st)>2: _addn(n,c,st[:-1]+'ey')                         # manga->mangey
        if n['class']=='M' and st.endswith('î'): _addn(n,c,st+'y')                                              # rî->rîy
    if n['class']=='M':
        for c in _isg:
            for suf in ('ê','ên','êr'): _addn(n,c,build(st,c['strip'],suf))
# D120: feminine -e roots: y-glide without dropping e (hikayeye, hikayeyan, hikayeyi); +Var
_vi=set('aeêiîuûo')
for n in nouns.values():
    st=n['stem']
    if n['class']!='F' or not st.endswith('e') or len(st)<3: continue
    for c in cells:
        if c['class']!='F' or c['strip']!='e' or not c['suffix'] or c['suffix'][0] not in _vi: continue
        _addn(n,c,st+'y'+c['suffix'])
# D122b: alternative a->e before the y-glide in roots ending in -a (keyna+y+ênda ~ keyne+y+ênda); +Var, original form kept
for n in nouns.values():
    st=n['stem']
    if len(st)<3 or not st.endswith('a') or st.endswith('ya'): continue   # D123: -ya already has the suffix (komeleya) -> no second suffix
    for c in cells:
        if c['class']!=n['class'] or not c['suffix'] or c['suffix'][0] not in _vi: continue
        b_=build(st,c['strip'],c['suffix'])
        if b_.startswith(st+'y'): _addn(n,c,st[:-1]+'e'+b_[len(st):])
# D117: rows of noun_alomorf.tsv (+Var) are attached to the noun paradigm
_na=rd('noun_alomorf.tsv')
_cm={(c['cell_id'],c['class']):c for c in cells}
_AG213={'Vakur':'Vakur','Başûrî':'Basuri','Merkez':'Merkez'}   # D213: forms of Bingöl 2026 p.84 get region features
for r_ in _na:
    _x213=('Dial',_AG213[r_['dialect']]) if r_['dialect'] in _AG213 else ('Dial',)
    c=_cm.get((r_['cell_id'],r_['class_name']))
    if not c: continue
    for n in nouns.values():
        if n['class']==r_['class_name'] and not n['stem'].endswith('ya'): _addn(n,c,build(n['stem'],'' if (r_['class_name']=='F' and r_['alt_suffix'] in ('ênda','êkê')) else c['strip'],r_['alt_suffix']),extra=_x213)   # D122: in F ênda/êkê e is kept: keyne+y+ênda
        if n['class']==r_['class_name'] and n['stem'].endswith('a') and not n['stem'].endswith('ya') and len(n['stem'])>=3 and r_['alt_suffix'][0] in _vi:
            _addn(n,c,build(n['stem'][:-1]+'e','' ,r_['alt_suffix']),extra=_x213)   # D122b: a->e
# D149: dialect layer in nouns (+Var+Dial+<Dialect>)
_cmap={(c['cell_id'],c['class']):c for c in cells}
for n in nouns.values():
    st=n['stem']
    if n['class']=='F' and st.endswith('e') and len(st)>=3:
        c=_cmap[('def.sg.namite','F')]
        for suf in ('er','êr','êre','êri'): _addn(n,c,st[:-1]+suf,extra=('Dial','CermikSiverek') if suf=='er' else ('Dial','Taniksiz'))            # Paul 1998 pp.21, 27: feminine oblique -er; author: -er and -êr
        for suf in ('î','i'): _addn(n,c,st[:-1]+suf,extra=('Dial','Qulp'))       # Bulan 2024 p.42 Table 3.4: feminine singular oblique -î (i)
    if n['class']=='F' and st.endswith('a') and not st.endswith('ya') and len(st)>=3:
        c=_cmap[('def.sg.namite','F')]
        for suf in ('er','êr','êre','êri'): _addn(n,c,st[:-1]+suf,extra=('Dial','CermikSiverek') if suf=='er' else ('Dial','Taniksiz'))            # keyna -> keyner, keynêr (Paul keyneri)
        _addn(n,_cmap[('def.pl.veng','F')],st[:-1]+'eyno',extra=('Dial','Qulp'))   # keyna -> keyneyno (Bulan p.29; D122b a>e)
    elif st[-1:] in V and n['class'] in ('F','M'):
        _addn(n,_cmap[('def.pl.veng',n['class'])],st+'yno',extra=('Dial','Qulp'))   # Bulan 2024 p.29: Keyney-no
    if n['class'] in ('F','M'):
        for cid in ('def.pl.namite','indef.pl.namite'):
            c=_cmap[(cid,n['class'])]
            b_=build(st,c['strip'],c['suffix'])
            if b_.endswith('an'):
                for suf in ('ûn','û'): _addn(n,c,b_[:-2]+suf,extra=('Dial','Dersim'))   # Selcan 1998 p.274: oblique plural -u(n) (Vate û)
# D131: +y forms of -ya stem nouns as far as seen in the corpus (exception to D123; isim_ya_form.tsv)
if os.path.exists(os.path.join(h,'noun_ya_forms.tsv')):
    _cmm={(c['cell_id'],c['class']):c for c in cells}
    for r_ in rd('noun_ya_forms.tsv'):
        c_=_cmm.get((r_['cell_id'],r_['class']))
        if c_:
            t=['+N','+'+c_['def'],'+'+c_['number'],'+'+c_['rewş'].replace('_','.'),'+'+r_['class'],'+Var']; nsym.update(t); nent[(r_['lemma']+''.join(t),r_['form'])]=1
# D132: noun/adjective + enclitic copula (a, e, o, ye); isim_kopula_formlar.tsv
if False and os.path.exists(os.path.join(h,'noun_copula_forms.tsv')):   # D193: the copula is never attached; attached spellings in the corpus are errors, neither standard nor variant
    for r_ in rd('noun_copula_forms.tsv'):
        # D188 ("in nominal sentences the copula is written separately after any word class; y is added only after a vowel"):
        # attached noun/adjective+copula forms are not standard (+Var); no y after a consonant (kitabyê > kitabê)
        if r_['form'].endswith('yê') and len(r_['form'])>2 and r_['form'][-3] not in 'aeêiîouû': r_['form']=r_['form'][:-2]+'ê'
        t=['+'+r_['pos'],'+Cop','+'+PERS[r_['person']]]+(['+'+r_['class']] if r_['class'] else [])+['+Var']; nsym.update(t)
        # D174 ("e also drops here in feminine words ending in e"): kêneke > kêneka/kênekê/kêneko (as in ezafe); the old y form (kênekeya) is +Var
        if r_['pos']=='N' and r_['class']=='F' and r_['lemma'].endswith('e') and r_['form'].startswith(r_['lemma']+'y'):
            nent[(r_['lemma']+''.join(t),r_['lemma'][:-1]+r_['form'][len(r_['lemma'])+1:])]=1; nsym.add('+Var'); nent[(r_['lemma']+''.join(t)+'+Var',r_['form'])]=1
        else: nent[(r_['lemma']+''.join(t),r_['form'])]=1
# D156: relational suffix -ij (Malmîsanij 1996 Çira 6 pp.60, 63; Malmîsanij & Mosa 2017 p.13): only words found in the sources (turetme_ij.tsv); masculine -ij standard, -ic/-iz and feminine -iji/-ice/-ize +Var
if os.path.exists(os.path.join(h,'derivation_ij.tsv')):
    _ij190={(r_['base'],r_['gender']):r_['form'] for r_ in rd('derivation_ij.tsv') if r_['standard_form']=='yes'}
    for r_ in rd('derivation_ij.tsv'):
        t=['+N','+Der','+Ij','+'+r_['gender']]+([] if r_['standard_form']=='yes' else ['+Var']); nsym.update(t); nent[(_ij190.get((r_['base'],r_['gender']),r_['form'])+''.join(t),r_['form'])]=1   # D190: the lemma is the derived word
# D157 (feminine -ije standard; -ij productive): -ij/-ije productive on place names (turetme_ij_tabanlar.tsv); full noun inflection (noun_paradigm M/F). -ic/-iz/-iji/-ice/-ize +Var. y after vowel-final bases (ewropayij), e drops (licoke > licokij).
if os.path.exists(os.path.join(h,'derivation_ij_bases.tsv')):
    _np=list(rd('noun_paradigm.tsv'))
    _nij=0
    for r_ in rd('derivation_ij_bases.tsv'):
        b=r_['base']
        b=b[:-1] if b.endswith('e') else (b+'y' if b[-1] in 'aoûêîiu' else b)
        for _suf,_g,_std in (('ij','M',1),('ic','M',0),('iz','M',0),('ije','F',1),('iji','F',0),('ice','F',0),('ize','F',0)):
            stem=b+_suf
            for c_ in _np:
                if c_['class']!=_g: continue
                if _suf=='iji' and c_['suffix']: continue   # -iji only in the bare form (Malmîsanij 1996); no inflected form in the source
                surf=build(stem,c_['strip'],c_['suffix'])
                t=['+N','+Der','+Ij','+'+c_['def'],'+'+c_['number'],'+'+c_['rewş'].replace('_','.'),'+'+_g]+([] if _std else ['+Var'])
                nsym.update(t); nent[(b+('ij' if _g=='M' else 'ije')+''.join(t),surf)]=1; _nij+=1   # D190: the lemma is the derived word (dewij, dewije)
    print('D157 productive -ij entries:',_nij)
# D165: se'et with apostrophe = saete (standard), bare singular +Var
_t=['+N','+Def','+Sg','+sade','+F','+Var']; nsym.update(_t); nent[('saete'+''.join(_t),"se'et")]=1
# D184: derivation feature on derived nouns (lemma+N+Drv_suffix+Korpus+...)
for (_a,_s) in list(nent.keys()):
    _p=_a.split('+')
    if _p[0] in _d184n and len(_p)>1 and _p[1]=='N':
        del nent[(_a,_s)]; _t=['+'+_d184n[_p[0]],'+Korpus']; nsym.update(_t)
        nent[('+'.join(_p[:2])+''.join(_t)+'+'+'+'.join(_p[2:]),_s)]=1
# D181: in the corpus dîya is the past of dîyene (mi ti dîya) and dîyaya the perfect of dîyayene; there is no noun evidence. The inferred feminine noun dîya from Hunspell was removed.
_d181=[k for k in nent if k[0].split('+')[0]=='dîya']
for k in _d181: del nent[k]
print('D181 noun entry dîya removed:',len(_d181))
# D177: "derived words ending in -xane are always masculine"; D176: muze, hîrêgoşe, sazge, dereke masculine.
# Feminine (F) entries of these nouns are dropped; masculine paradigm (vowel-final: y-glide) and masculine copula are generated.
_m177={l for l in nouns if '|' not in l and l.endswith('xane')}|{'muze','hîrêgoşe','sazge','dereke'}
_m177={l for l in _m177 if l in nouns}
for (_a,_s) in list(nent.keys()):
    _p=_a.split('+')
    if _p[0] in _m177 and '+F' in _a: del nent[(_a,_s)]
for _l in sorted(_m177):
    for c in cells:
        if c['class']!='M': continue
        t=['+N','+'+c['def'],'+'+c['number'],'+'+c['rewş'].replace('_','.'),'+M']; nsym.update(t)
        nent[(_l+''.join(t),build(_l,c['strip'],c['suffix']))]=1
if False and os.path.exists(os.path.join(h,'noun_copula_forms.tsv')):   # D193: the copula is never attached; attached spellings in the corpus are errors
    for r_ in rd('noun_copula_forms.tsv'):
        if r_['lemma'] in _m177 and r_['pos']=='N':
            _b188=r_['form'][:-2]+'ê' if (r_['form'].endswith('yê') and len(r_['form'])>2 and r_['form'][-3] not in 'aeêiîouû') else r_['form']   # D188
            t=['+N','+Cop','+'+PERS[r_['person']],'+M','+Var']; nsym.update(t); nent[(r_['lemma']+''.join(t),_b188)]=1
# D177: "derived words ending in îye are always feminine and the final e drops, unless the root itself contains îye".
# Feminines with îye in the root (feminine_e_exceptions.tsv, group feminine-root-îye): the y form is standard, the form without e is +Var.
_k177=set()
if os.path.exists(os.path.join(h,'feminine_e_exceptions.tsv')):
    _k177={r_['lemma'] for r_ in rd('feminine_e_exceptions.tsv') if r_.get('rule_group') in ('feminine-root-îye','feminine')}   # D178: the 55 feminines in the list also keep e
_by=collections.defaultdict(list)
for (_a,_s) in nent:
    if _a.split('+')[0] in _k177: _by['+'.join(x for x in _a.split('+') if x!='Var')].append((_a,_s))
for _b,_es in _by.items():
    _l=_b.split('+')[0]; _st=[e for e in _es if '+Var' not in e[0]]; _vr=[e for e in _es if '+Var' in e[0]]
    for (_a,_s) in _st:
        _w=[v for v in _vr if v[1].startswith(_l+'y') and _l[:-1]+v[1][len(_l)+1:]==_s]
        if _w:
            _va,_vs=_w[0]; del nent[(_a,_s)]; del nent[(_va,_vs)]
            nent[(_a,_vs)]=1; nent[(_a+'+Var',_s)]=1
# D207: dialect layer in nouns (dial_d207.tsv)
_nk207=0
for r_ in _d207:
    if r_['kind']!='N' or r_['lemma'] not in nouns: continue
    n=nouns[r_['lemma']]; c=_cmap.get((r_['cell'],n['class']))
    if c: _addn(n,c,r_['form'],extra=('Dial',r_['dialect'])); _nk207+=1
print('D207 nouns:',_nk207)
print('D190 noun feature:',_etiketle190(nent,nsym,'N'))
lexc('zza_nouns.lexc',list(nent.keys()),nsym,'Zazaki noun full-form lexc')

# adjectives (D37)
adjs=rd('adjectives.tsv'); apar=rd('adj_paradigm.tsv'); aent=collections.OrderedDict(); asym=set()
# D94: Hunspell adjectives: only consonant-final ones (adj_paradigm verified for this class)
_have={a['lemma'] for a in adjs}
_red170={r_['word'] for r_ in rd('hunspell_adjectives_rejected.tsv')} if os.path.exists(os.path.join(h,'hunspell_adjectives_rejected.tsv')) else set()
if os.path.exists(os.path.join(h,'hunspell_adjective_candidates.tsv')):
    for r_ in rd('hunspell_adjective_candidates.tsv'):
        w_=r_['adjective']
        if w_ in _red170: continue   # D170: adjectives rejected by the author (D165, D165b) are not taken
        if w_ and w_ not in _have and w_[-1] not in V and w_.isalpha() and w_[0].islower():
            adjs.append({'lemma':w_,'stem':w_,'not':'hunspell'}); _have.add(w_)
_d184a={}
for r_ in _d184:
    if r_['pos']=='A' and r_['derivative'] not in _have and r_['derivative'] not in _ox190set:   # D190: -ox noun
        adjs.append({'lemma':r_['derivative'],'stem':r_['derivative'],'not':'D184 derivation '+r_['suffix_form']}); _have.add(r_['derivative']); _d184a[r_['derivative']]=_drv(r_['suffix_form'])
adjs=[a for a in adjs if a['lemma'] not in _ox190set]   # D190: -ox derivatives are nouns only
for a in adjs:
    for r in apar:
        t=['+A']+(['+'+_d184a[a['lemma']],'+Korpus'] if a['lemma'] in _d184a else [])+['+'+r['rewş'],'+'+r['number_gender']]; asym.update(t)
        aent[(a['lemma']+''.join(t),build(a['stem'],'',r['suffix']))]=1
# D196: dictionary adjectives written with the -e pattern and ending in a vowel; paradigm adj_paradigm_unlu.tsv (feminine -ye, plural -yî, oblique plural -yan)
if os.path.exists(os.path.join(h,'adjectives_vowel_d196.tsv')):
    _apu=rd('adj_paradigm_vowel.tsv')
    for _a in rd('adjectives_vowel_d196.tsv'):
        if _a['lemma'] in _have: continue
        for r in _apu:
            t=['+A','+'+r['rewş'],'+'+r['number_gender']]; asym.update(t)
            aent[(_a['lemma']+''.join(t),_a['lemma']+r['suffix'])]=1
for r_ in _t2190:   # D190: TYPE2 -ane (adjective/adverb): bare form only
    if r_['pos']=='A': aent[(r_['lemma']+'+A+sade',r_['lemma'])]=1; asym.update(['+A','+sade'])
for r_ in _d207:   # D207: dialect layer in adjectives
    if r_['kind']=='A': _ek207(aent,asym,r_['lemma'],['A',r_['cell'],r_['suffix_form'],'Var','Dial',r_['dialect']],r_['form'])
print('D190 adjective feature:',_etiketle190(aent,asym,'A'))
lexc('zza_adj.lexc',list(aent.keys()),asym,'Zazaki adjective (ezafe-agreeing) lexc')
# closed classes / pos draft (D35)
cent=collections.OrderedDict(); csym=set()
for r in rd('pos_draft.tsv'):
    if r['upos'] in ('VERB',): continue
    t=['+'+r['upos']]; csym.update(t)
    cent[(r['form'].replace(' ','_')+''.join(t),r['form'])]=1
# D94: closed classes: pronoun, adposition, conjunction, numeral, Hunspell closed class
_seen_pos=set()
def addc(sf,tags,lem=None):
    sf=sf.strip()
    if not sf or '...' in sf: return
    # D95: no duplicate of the same word in the same class (priority: ours > Karabeyeser/Malmisanij > Kirkan > Hun)
    if tags:
        k_=(sf,tags[0])
        if (tags[0] in ('ADP','CCONJ','SCONJ','ADV','INTJ','PART') or 'Hun' in tags) and k_ in _seen_pos: return
        _seen_pos.add(k_)
    t=['+'+x for x in tags if x]; csym.update(t)
    cent[((lem or sf).replace(' ','_')+''.join(t),sf)]=1
GEN={'eril':'M','disil':'F','cogul':'Pl'}
for r in rd('pronoun_paradigm.tsv'):
    for k,g in GEN.items():
        for f in r[_C.get(k,k)].split('/'): addc(f,['PRON',r['kind'].replace(' ','_'),r['subtype'].split(' ')[0],r['rewş'],g])
for r in rd('pronouns_other.tsv'):
    for k in ('sade','oblik'):
        for f in r[_C.get(k,k)].split('/'): addc(f,['PRON',r['class_name'],k])
for r in rd('personal_pronouns.tsv'):
    for k in ('grup1','grup2'):
        f=r[_C.get(k,k)].split(' (')[0].split()[0] if r[_C.get(k,k)] else ''
        if f not in ('yê',): addc(f,['PRON','kisi',r['person'],k])
for r in rd('adpositions.tsv'):
    for f in r['adposition'].replace('[','').replace(']','').split('/'):
        addc(f.replace('...','').strip(),['ADP',r['kind'].replace(' ','_'),'Pri'+r['priority']])
for r in rd('conjunctions.tsv'):
    addc(r['conjunction'],['CCONJ','Parca'+r['part'],'Pri'+r['priority']])
for r in rd('numerals.tsv'):
    for k,tg in (('asil',['Card']),('sira_eril',['Ord','M']),('sira_disil',['Ord','F'])):
        addc(r[_C.get(k,k)],['NUM']+tg)
if os.path.exists(os.path.join(h,'hunspell_closed_candidates.tsv')):
    UP={'pron':'PRON','adp':'ADP','num':'NUM','cconj':'CCONJ','sconj':'SCONJ','cconj_adv':'CCONJ','adv':'ADV','intj':'INTJ','part':'PART'}
    for r in rd('hunspell_closed_candidates.tsv'):
        if r['class_name'] in UP and r['word'] and ' ' not in r['word']: addc(r['word'],[UP[r['class_name']],'Hun'])
if os.path.exists(os.path.join(h,'allomorph_closed.tsv')):
    for r in rd('allomorph_closed.tsv'):
        addc(r['form'],r['upos'].split('+')+['Var']+r['tag'].split('/'),r['standard_form'])   # D214: upos can be 'V+Prs+Imp+2Sg' (vace, vaze)
if os.path.exists(os.path.join(h,'propn_tahmin.tsv')):
    for r in rd('propn_tahmin.tsv'): addc(r['word'],['PROPN','Tahmin'])
if os.path.exists(os.path.join(h,'corpus_words.tsv')):
    for r in rd('corpus_words.tsv'): addc(r['word'],[r['upos'],'Korpus'])
# D114: the first 300 words filled in by the author (sozcuk_ilk300.tsv): OZEL->PROPN, ALOMORF(+_FIIL)->standard lemma +Var, IZAFE->root+Ez, YENI->untagged word
for _fn in ('words_first300.tsv','words_gxv.tsv'):
  if os.path.exists(os.path.join(h,_fn)):
    for r in rd(_fn):
        t=r['kind']; sf=r['word']; lem=r['lemma_or_standard'] or None; up=r['upos'] or 'X'
        if t=='OZEL': addc(sf,['PROPN','Kundo300'])
        elif t in ('ALOMORF','ALOMORF_FIIL'): addc(sf,[up,'Var','Kundo300'],lem)
        elif t=='IZAFE': addc(sf,[up,'Ez','Kundo300'],lem)
        else: addc(sf,[up,'Kundo300'])
# D133: fused adpositions are closed-class lemmas in the lexicon (cira rule)
if os.path.exists(os.path.join(h,'fused_adpositions.tsv')):
    for r in rd('fused_adpositions.tsv'):
        if r['kind']=='ZARF': addc(r['word'],['ADV','Kaynasik'])
        elif r['suffix_form']=='dê': addc(r['word'],['N','Ez','Dê','Var'],r['base'])   # D174 ("an inserted d is de-ezafe"): verdê = ver + de-ezafe, mîyandê = mîyan + de-ezafe
        else: addc(r['word'],['X','Var','Ort'],r['base']+'_'+r['suffix_form'])   # attached spelling: base + adposition (Bingol 2026 p.52)
# D166: items moved from the fused-adposition list to the right class (interjection, adverb, dialect noun); verb imperatives are in the verb lexc
if os.path.exists(os.path.join(h,'fused_moved_d166.tsv')):
    for r_ in rd('fused_moved_d166.tsv'):
        if r_['upos']!='VERB':
            _t=['+'+r_['upos']]+(['+'+x for x in r_['tag'].split('+')] if r_['tag'] else []); csym.update(_t)
            cent[(r_['lemma']+''.join(_t),r_['word'])]=1
# D167: Paul 1998 §86-91 (approved by the author)
for _lem,_sf,_tg in (
    ('ci','ci','PRON+kisi+3+grup2+Zayif'),                      # 3rd-person weak oblique, all numbers and genders (Paul §86a ǰi)
    ('aye','ay','PRON+kisi+3sgf+grup2+Var'),                    # Paul āy
    ('naye','nay','PRON+işaret_zamiri+yakın+obl+F+Var'),        # Paul nāy
    ('nînan','nîna','PRON+işaret_zamiri+yakın+obl+Pl+Var'),     # Paul nīnā(n)
    ('kamî','kê','PRON+soru+oblik+Var'),                        # Paul kē
    ('kamcîn','kamcî','PRON+soru+sade+Var'),                    # Paul kāmǰī; author: "variant"
    ('ez','e','PRON+kisi+1sg+grup1+Var'),                       # Paul §86b before e(z) do / zî
    ('coy','coy','PRON+kalip'),                                 # Paul ǰo(y): qandê coy, verê coy; author: "add"
    ('coy','co','PRON+kalip+Var'),                              # co ra
    ('pîya','pîya','ADV'),                                      # "birlikte" = together (Paul §89b); author: "add"
    ('çi','çiçî','PRON+soru+sade+Var'),                         # author: "variant of the question word çi"
    ('kamî','kamî','PRON+soru+sade+Pl'),                        # author: kamî is both direct plural and masculine oblique
    ('deme','deme','ADV'),                                      # D215: deme is an adverb
    ('key','key','ADV+soru'),                                   # author: key is an interrogative adverb asking about time
):
    _t=['+'+x for x in _tg.split('+')]; csym.update(_t); cent[(_lem+''.join(_t),_sf)]=1
# D149: dialect layer in pronouns (Selcan 1998 p.303 ine > îne; Yıldız 2023 Tables 32-43 Modan)
for _f in ('îne',): addc(_f,['PRON','kisi','3pl','grup2','Var','Dial','Dersim'],'înan')
for _f in ('Hîn','Hîna','Hayî','Heyî'): addc(_f.lower(),['PRON','kisi','3pl','grup1','Var','Dial','Modan'],'ê')
for _f in ('Wu','Hawi','Hawo','Hawu'): addc(_f.lower(),['PRON','kisi','3sgm','grup1','Var','Dial','Modan'],'o')
# D147: MEB greetings (attached spelling), interjection +Var+MEB
for _w,_l in (('rojbaş','roj_baş'),('şodirbaş','şodir_baş'),('şewbaş','şew_baş'),('şanbaş','şan_baş')): addc(_w,['INTJ','Var','MEB'],_l)
for r_ in _d207:   # D207: dialect layer in closed classes
    if r_['kind']!='C': continue
    _t=['+'+x for x in r_['cell'].split('+')+['Var','Dial',r_['dialect']]]; csym.update(_t); _son207.append((r_['lemma']+''.join(_t),r_['form']))
lexc('zza_closed.lexc',list(cent.keys()),csym,'Zazaki closed-class words and examples (draft)')
print(len(aent),'adjective entries,',len(cent),'closed-class/draft entries')
open(os.path.join(h,'zza_tags.txt'),'w',encoding='utf-8').write('\n'.join(sorted(allsym|nsym))+'\n')
print(len(ent),'verb entries,',len(nent),'noun entries,',len(allsym|nsym),'etiket')
print('D173 bilinmeyen eski etiket:',sorted(_UNK173))
