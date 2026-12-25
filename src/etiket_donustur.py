#!/usr/bin/env python3
"""D173: engine tags -> Universal Dependencies (UPOS + Feature=Value).
Old analysis: kerdene+V+Prs+Ind+3SgM+Neg  ->  new: kerdene+VERB+Tense=Pres+Mood=Ind+Person=3+Number=Sing+Gender=Masc+Polarity=Neg
Usage: from etiket_donustur import ud; ud('kerdene+V+Prs+Ind+3SgM')   (converts old queries to the new analysis: backward compatibility)
          python etiket_donustur.py  -> etiket_donusum_d173.tsv (old tag, new tag(s), Leipzig, description)
"""
import re, os

POS = {'V': 'VERB', 'VERB': 'VERB', 'N': 'NOUN', 'NOUN': 'NOUN', 'A': 'ADJ', 'ADJ': 'ADJ', 'PRON': 'PRON', 'PROPN': 'PROPN',
       'ADV': 'ADV', 'ADP': 'ADP', 'CCONJ': 'CCONJ', 'SCONJ': 'SCONJ', 'NUM': 'NUM', 'INTJ': 'INTJ', 'PART': 'PART',
       'DET': 'DET', 'AUX': 'AUX', 'X': 'X'}
# old tag -> (new features, Leipzig, description)
MAP = {
    'Prs': (['Tense=Pres'], 'PRS', 'present tense'), 'Pst': (['Tense=Past'], 'PST', 'past tense'),
    'Fut': (['Tense=Fut'], 'FUT', 'future tense'), 'Prf': (['Aspect=Perf'], 'PRF', 'perfect'),
    'Ipfv': (['Aspect=Imp'], 'IPFV', 'imperfect (-êne)'), 'Ind': (['Mood=Ind'], 'IND', 'indicative'),
    'Sbj': (['Mood=Sub'], 'SBJV', 'subjunctive'), 'Imp': (['Mood=Imp'], 'IMP', 'imperative'),
    'Cnd': (['Zza_Particle=Eke'], 'COND', 'conditional (eke)'), 'Opt': (['Zza_Particle=Wa'], 'OPT', 'optative (wa)'),
    'Do': (['Zza_Particle=Do'], 'FUT', 'do + dilek (do şîbo, do şîbîyayêne; D208)'),
    'Taniksiz': (['Source=Unattested'], '', 'form possible by rule but unattested in corpus and grammars (D208)'),
    'Nec': (['Zza_Particle=Gani'], 'NEC', 'necessity (ganî)'), 'Nfh': (['Evident=Nfh'], 'NFH', 'indirect (non-firsthand)'),
    'Neg': (['Polarity=Neg'], 'NEG', 'negative'), 'Inf': (['VerbForm=Inf'], 'INF', 'infinitive (-ene)'),
    'Def': (['Definite=Def'], 'DEF', 'definite'), 'Indef': (['Definite=Ind'], 'INDF', 'indefinite'),
    'Sg': (['Number=Sing'], 'SG', 'singular'), 'Pl': (['Number=Plur'], 'PL', 'plural'), 'K': (['Number=Ptan'], 'PL.TANT', 'plurale tantum noun'),
    'Ptcp': (['VerbForm=Part'], 'PTCP', 'participle (D215)'), 'Act': (['Voice=Act'], 'ACT', 'active (D215)'),
    'M': (['Gender=Masc'], 'M', 'masculine'), 'F': (['Gender=Fem'], 'F', 'feminine'),
    'sade': (['Case=Nom'], 'DIR', 'direct case'), 'namite': (['Case=Obl'], 'OBL', 'oblique (namite = oblique)'),
    'obl': (['Case=Obl'], 'OBL', 'oblique'), 'oblik': (['Case=Obl'], 'OBL', 'oblique'), 'veng': (['Case=Voc'], 'VOC', 'vocative'),
    'grup1': (['Case=Nom'], 'DIR', 'pronoun, direct'), 'grup2': (['Case=Obl'], 'OBL', 'pronoun, oblique'),
    'nam.sade': (['Ezafe=Noun', 'Case=Nom'], 'EZ.DIR', 'noun ezafe, direct'), 'nam.obl': (['Ezafe=Noun', 'Case=Obl'], 'EZ.OBL', 'noun ezafe, oblique'),
    'sif.sade': (['Ezafe=Adj', 'Case=Nom'], 'EZ.DIR', 'adjective ezafe, direct'), 'sif.obl': (['Ezafe=Adj', 'Case=Obl'], 'EZ.OBL', 'adjective ezafe, oblique'),
    'Ez': (['Ezafe=Yes'], 'EZ', 'izafe'), 'Dê': (['EzafeForm=De'], 'EZ(-dê)', 'izafe -dê'),
    'all': ([], '', 'same form for all persons (no person given)'),
    'Cmp': (['Compound=Lvc'], 'LVC', 'noun part of a compound verb'), 'Nom': ([], '', '(with Cmp)'),
    'Der': ([], '', '(with Ij)'), 'Ij': (['Derivation=Ij'], '-IJ', '-ij / -ije "native of" derivation'),
    'Card': (['NumType=Card'], 'CARD', 'cardinal number'), 'Ord': (['NumType=Ord'], 'ORD', 'ordinal number'),
    'kisi': (['PronType=Prs'], 'PRS.PRON', 'personal pronoun'), 'kişi': (['PronType=Prs'], 'PRS.PRON', 'personal pronoun'),
    'işaret_zamiri': (['PronType=Dem'], 'DEM', 'demonstrative pronoun'), 'işaret_sıfatı': (['PronType=Dem'], 'DEM', 'demonstrative determiner'),
    'işaret_sifati': (['PronType=Dem'], 'DEM', 'demonstrative determiner'),
    'yakın': (['Deixis=Prox'], 'PROX', 'proximal'), 'yakin': (['Deixis=Prox'], 'PROX', 'proximal'), 'uzak': (['Deixis=Remt'], 'DIST', 'distal'),
    'soru': (['PronType=Int'], 'Q', 'interrogative'), 'belgisiz': (['PronType=Ind'], 'INDF', 'indefinite pronoun'), 'ilgi': (['PronType=Rel'], 'REL', 'relative'),
    'dönüşlü': (['Reflex=Yes'], 'REFL', 'reflexive'), 'donuslu': (['Reflex=Yes'], 'REFL', 'reflexive'), 'refl': (['Reflex=Yes'], 'REFL', 'reflexive'),
    'işteş': (['PronType=Rcp'], 'RECP', 'reciprocal'), 'kalip': (['Variant=Fixed'], '', 'formulaic form (coy)'), 'Zayif': (['Variant=Short'], '', 'weak form (ci)'),
    'önedat': (['AdpType=Prep'], 'PREP', 'preposition'), 'peyedat': (['AdpType=Post'], 'POST', 'postposition'), 'çift': (['AdpType=Circ'], 'CIRC', 'circumposition'),
    'artedat': (['AdpType=Post'], 'POST', 'postposition (Kundo 2026-12-19)'),
    'veredat': (['AdpType=Prep'], 'PREP', 'preposition (Kundo 2026-12-19)'), 'veredatî': (['AdpType=Prep'], 'PREP', 'preposition (Kundo 2026-12-19)'),
    'peyedatî': (['AdpType=Post'], 'POST', 'postposition'), 'bazine': (['AdpType=Circ'], 'CIRC', 'circumposition (2026-12-19)'),
    'bazinedat': (['AdpType=Circ'], 'CIRC', 'circumposition (2026-12-19)'), 'önedat_öbeği': (['AdpType=Prep'], 'PREP', 'prepositional phrase'),
    'Var': (['Variant=Yes'], '', 'non-standard recognized form (CKMorph non-standard tag)'), 'Ime': (['Variant=Ime'], '', '1pl -îme variant'),
    'Dial': (['Dialect=Yes'], '', 'dialect form'), 'diyalekt': (['Dialect=Yes'], '', 'dialect form'),
    'Dersim': (['Dialect=Dersim'], '', 'Dersim'), 'Modan': (['Dialect=Modan'], '', 'Modan'), 'Qulp': (['Dialect=Qulp'], '', 'Qulp'),
    'Siverek': (['Dialect=Siverek'], '', 'Siverek'), 'Buderan': (['Dialect=Buderan'], '', 'Büderan'), 'Piran': (['Dialect=Piran'], '', 'Piran'),
    'Cewlig': (['Dialect=Cewlig'], '', 'Çewlîg'),
    'Kilise': (['Dialect=Kilise'], '', 'Kilîse, Şankuş (Akdağ 2025)'), 'Sankus': (['Dialect=Sankus'], '', 'Şankuş (Qetekonij 2018)'),
    'CermikSiverek': (['Dialect=CermikSiverek'], '', 'Çermik-Siverek (Paul 1998)'), 'Vakur': (['Dialect=Vakur'], '', 'Vakur (Bingöl 2026)'),
    'Basuri': (['Dialect=Basuri'], '', 'Başûrî (Bingöl 2026)'), 'Merkez': (['Dialect=Merkez'], '', 'Merkez (Bingöl 2026)'),
    'DersimWest': (['Dialect=DersimWest'], '', 'West Dersim, Şixhesenan (Sermiyan 2019)'), 'DersimEast': (['Dialect=DersimEast'], '', 'East Dersim, Dêsiman (Sermiyan 2019)'),
    'Hezo': (['Dialect=Hezo'], '', 'Hezo / Kozluk (Sermiyan 2026)'), 'Hezan': (['Dialect=Hezan'], '', 'Hezan, Lice (Şanlı 2017)'),
    'MEB': (['Source=MEB'], '', 'MEB Kurdî 5-8'), 'Kirkan': (['Source=Kirkan'], '', 'Kırkan 2020/2021'), 'Hun': (['Source=Hunspell'], '', 'Hunspell'),
    'Korpus': (['Source=Corpus'], '', 'corpus'), 'korpus': (['Source=Corpus'], '', 'corpus'), 'Kundo300': (['Source=Kundo300'], '', 'Kundo 300 list'),
    'Demir': (['Source=Demir'], '', 'Bahrî Demîr, dimilki.net (D209)'),
    'Tahmin': (['Source=Guess'], '', 'inferred class'), 'Ort': (['Spelling=Joined'], '', 'attached spelling'), 'Kaynasik': (['Fused=Yes'], '', 'fused form'),
    'Pri1': ([], '', 'internal priority (removed from output)'), 'Pri2': ([], '', 'internal priority'), 'Pri3': ([], '', 'internal priority'),
    'Parca1': ([], '', 'internal mark'), 'unluOnu': (['Variant=PreVowel'], '', 'before a vowel (min)'), 'ek/edat': ([], '', 'internal mark'),
}
PER = re.compile(r'^(O\.)?([123])(Sg|Pl)?(M|F)?$', re.I)
NUMV = {'sg': 'Sing', 'pl': 'Plur'}; GENV = {'m': 'Masc', 'f': 'Fem'}

def _per(t):
    m = PER.match(t)
    if not m: return None
    o = '[obj]' if m.group(1) else ''
    r = [f'Person{o}={m.group(2)}']
    if m.group(3): r.append(f'Number{o}={NUMV[m.group(3).lower()]}')
    if m.group(4): r.append(f'Gender{o}={GENV[m.group(4).lower()]}')
    return r

UNKNOWN = set()
def ud(a):
    """Converts an old analysis string to the D173 UD analysis. Leaves it if already converted (contains =)."""
    if '=' in a: return a
    p = a.split('+'); lem, tg = p[0], p[1:]
    if not tg: return a
    pos = POS.get(tg[0]); rest = tg[1:] if pos else tg
    if not pos:
        if tg[0] == 'Cop': pos, rest = 'AUX', tg[1:]
        else: pos = 'X'
    out = []
    if pos == 'AUX': out.append('VerbType=Cop')
    pst_prf = 'Pst' in rest and 'Prf' in rest
    for i, t in enumerate(rest):
        if t == 'Cop': out.append('Clitic=Cop'); continue
        if pst_prf and t == 'Pst': out.append('Tense=Pqp'); continue
        if pst_prf and t == 'Prf': continue
        if t == 'Inf' and i + 1 < len(rest) and rest[i + 1] == 'M': out.append('VerbForm=Vnoun'); continue
        if t in ('işaret_sıfatı', 'işaret_sifati') and pos == 'PRON': pos = 'DET'
        if t.startswith('Drv2_'): out.append('Derivation[2]=' + t[5:].capitalize()); continue   # D190: second derivation (-îye > Derivation[2]=Iye)
        if t.startswith('Drv_'): out.append('Derivation=' + t[4:].capitalize()); continue   # D184: derivational affix (bê- > Derivation=Be)
        if t in MAP: out += MAP[t][0]; continue
        pr = _per(t)
        if pr and 'Cop' in rest and pos != 'AUX': pr = [x.replace('=', '[subj]=', 1) for x in pr]   # D174: in noun+copula, subject agreement is separate from noun gender
        if pr: out += pr; continue
        UNKNOWN.add(t); out.append('Zza=' + t)
    seen = []; [seen.append(x) for x in out if x not in seen]
    return '+'.join([lem, pos] + seen)

if __name__ == '__main__':
    h = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(h, 'tag_conversion_d173.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('old_tag\tnew_tag\tleipzig\tdescription\n')
        for k, v in POS.items(): f.write(f'{k}\t{v}\t\tsözcük türü (UD UPOS)\n')
        f.write('Cop\tAUX+VerbType=Cop (başta) / Clitic=Cop (isimde)\tCOP\tkopula\n')
        f.write('Pst+Prf\tTense=Pqp\tPLUPRF\tpluperfect (plp); with Nfh, indirect pluperfect (nfp)\n')
        f.write('Inf+M\tVerbForm=Vnoun\tVN\teril mastar (-iş / -yîş)\n')
        f.write('1Sg, 2SgM, 3SgF, Pl…\tPerson=…|Number=…|Gender=…\t1SG, 2SG.M, 3SG.F\tperson / number / gender\n')
        f.write('O.3SgM…\tPerson[obj]=3|Number[obj]=Sing|Gender[obj]=Masc\tO.3SG.M\tobject agreement in transitive past\n')
        for k, (v, l, d) in MAP.items(): f.write(f"{k}\t{'+'.join(v) or '(removed)'}\t{l}\t{d}\n")
    print('ok')
