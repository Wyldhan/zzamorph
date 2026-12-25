# 4. Multiword constructions

## Preverbal verbs

| No | Rule name | Rule | Generated words | Allomorphs, variants, dialect forms |
|---|---|---|---|---|
| K261 | separable / inside (36 verbs) | D158, D160: separable prefix; bi- / nê- / me- goes between prefix and root (ranêkerd, rabiker). | rakerdene: ranêkeno; imperative rabikerepêkerdene: pênêkeno; imperative pêbikereadayene: anêdano; imperative abide | rakerdene: ranêkero (+Variant=Yes+Dialect=Yes+Dialect=Modan)rakerdene: rake (+Variant=Yes+Source=Kirkan)pêkerdene: pênêkero (+Variant=Yes+Dialect=Yes+Dialect=Modan) |
| K262 | lexicalized / preposed (22 verbs) | D158: the prefix is lexicalized; bi- / nê- / me- precedes the whole verb. The old inside form is +Var. | cinayene: nêcineno; imperative bicineweşanayene: nêweşaneno; imperative biweşaneweçînitene: nêweçîneno; imperative biweçîne | cinayene: cinêno (+Variant=Yes+Dialect=Yes+Dialect=Modan)cinayene: cinêneno (+Variant=Yes)cinayene: cibine (+Variant=Yes)weşanayene: wenêşano (+Variant=Yes+Dialect=Yes+Dialect=Modan)vb. |
| K263 | mixed / preposed (8 verbs) | D158: both orders occur in the corpus, mostly preposed; preposed is standard, inside is +Var. | ronayene: nêronano; imperative bironetadayene: nêtadano; imperative bitadeageyrayene: nêageyreno; imperative biageyre | ronayene: ronênano (+Variant=Yes)ronayene: rone (+Variant=Yes+Source=Kirkan)tadayene: tanêdano (+Variant=Yes)tadayene: tabide (+Variant=Yes)vb. |
| K264 | mixed / inside (4 verbs) | D158: both orders occur in the corpus, mostly inside; inside is standard, preposed is +Var. | dekerdene: denêkeno; imperative dekereroniştene: ronênişeno; imperative bironişewedaritene: wenêdareno; imperative webidare | dekerdene: denêkero (+Variant=Yes+Dialect=Yes+Dialect=Modan)dekerdene: nêdekeno (+Variant=Yes)dekerdene: deke (+Variant=Yes+Source=Kirkan)roniştene: ronênişo (+Variant=Yes+Dialect=Yes+Dialect=Modan)vb. |
| K265 | lexicalized / inside (1 verb) | D158: Kundo's decision (denêkewî standard): the negative prefix goes inside even when the verb is lexicalized. | dekewtene: denêkeweno; imperative dekewe | dekewtene: denêkewo (+Variant=Yes+Dialect=Yes+Dialect=Modan)dekewtene: nêdekeweno (+Variant=Yes) |
| K266 | detached preverb rule | D159: finds a preverb + verb pair written apart and analyses it as a preverbal verb (onfiil_ayrik_kurallar.tsv). Does not change the analyzer. |  |  |
| K267 | confidence: medium | preverb follows the verb, other words may intervene | kewt ta → takewtenevazeno ra → rawuştenebiverde ra → raverdayene |  |
| K268 | confidence: low | preverb is homographic (may also be an adposition) | benê ra → rabîyenekeno a → akerdenebî ra → rabîyene |  |
| K269 | confidence: high | preverb immediately follows the verb, no sentence boundary | darnena we → wedarnayenedarîyaya we → wedarîyayenedana we → wedayene |  |

## Compound verbs

| No | Rule name | Rule | Generated words | Allomorphs, variants, dialect forms |
|---|---|---|---|---|
| K270 | compound verb | D152, D160: noun/adjective + light verb, two separate words; the noun may take ezafe before the light verb (ezafe forms from the corpus). 96 compounds in the lexicon. |  |  |
| K271 | qal kerdene | noun part: qal / qalê / qala; ezafe: qalê:M,qala:F | qal keno / nêkeno |  |
| K272 | veng dayene | noun part: veng / vengê / venga; ezafe: venga:F,vengê:M | veng dano / nêdano |  |
| K273 | hetkarî kerdene | noun part: hetkarî / hetkarîya; ezafe: hetkarîya:F | hetkarî keno / nêkeno |  |
| K274 | veng ameyene | noun part: veng / vengê / venga; ezafe: vengê:M,venga:F | veng yeno / nêno |  |
| K275 | qayît kerdene | noun part: qayît / qayîtê; ezafe: qayîtê:M | qayît keno / nêkeno |  |
| K276 | veng kerdene | noun part: veng / vengê; ezafe: vengê:M | veng keno / nêkeno |  |
| K277 | nas kerdene | noun part: nas; ezafe: (none) | nas keno / nêkeno | naskerdene (+Variant=Yes+Source=MEB) |
| K278 | awan kerdene | noun part: awan; ezafe: (none) | awan keno / nêkeno | awankerdene (+Variant=Yes+Source=MEB) |
| K279 | kifş bîyene | noun part: kifş; ezafe: (none) | kifş beno / nêbeno |  |
| K280 | derbaz kerdene | noun part: derbaz; ezafe: (none) | derbaz keno / nêkeno |  |

## Adpositions

| No | Rule name | Rule | Generated words | Allomorphs, variants, dialect forms |
|---|---|---|---|---|
| K281 | noun before adposition: animate / always | oblique before an adposition | merdimî de, kutikî ra |  |
| K282 | noun before adposition: inanimate / definite | oblique before an adposition | dare de (definite dare; feminine oblique = direct), awe ra |  |
| K283 | noun before adposition: inanimate / indefinite / usual | direct form before an adposition | dest de, wext de, ca de |  |
| K284 | noun before adposition: source support / - | before an adposition: - | Windfuhr (ed.) 2009, Zazaki chapter (Paul), pp. 568-569, Table 9.17: masculine singular inanimate nouns are always direct before -di(r), mostly direct before -a and -ra, tend to be direct in allative use; animates are oblique everywhere |  |
| K285 | noun before adposition: lexc implementation / - | before an adposition: - | for inanimates the direct form is primary and the oblique a variant; animacy/definiteness will be added to the lexicon later |  |
| K286 | adposition class: clitic adposition (oblique noun + adposition, no ezafe) | class rule (edat_sinif.tsv) | a, de, ro, ra |  |
| K287 | adposition class: preposition (uninflected) | class rule (edat_sinif.tsv) | bahdê, seba, sey, heta, hetanî |  |
| K288 | adposition class: preposition (takes oblique; ezafe rare) | class rule (edat_sinif.tsv) | bê, bi |  |
| K289 | adposition class: ezafe noun-adposition (noun-like: serê, verê, mîyanê; may then take ra/de) | class rule (edat_sinif.tsv) | mîyan, ser, ver, cêr, dime |  |
| K290 | adposition class: clitic adposition (uninflected) | class rule (edat_sinif.tsv) | rê |  |
| K291 | adposition class: ezafe noun-adposition (noun-like: gore + ê) | class rule (edat_sinif.tsv) | gore (goreyê) |  |
| K292 | adposition class: locative adverb (inside/there), not an adposition; Kundo 2026-12-17; see yer_adverbi_tede_tey.tsv | class rule (edat_sinif.tsv) | tede |  |
| K293 | adposition class: ci + ra fusion, not regular; separate lemma, not rule-generated | class rule (edat_sinif.tsv) | cira |  |
| K294 | adposition class: ezafe noun-adposition (noun-like: outside; Kundo 2026-12-17) | class rule (edat_sinif.tsv) | tever |  |
| K295 | adposition class: ezafe noun-adposition (noun-like) | class rule (edat_sinif.tsv) | hetê |  |
| K296 | adposition class: two-part | class rule (edat_sinif.tsv) | bi...ra, bi...wa/ya/a, bi...bê, a...ra, beyntarê...de |  |
| K297 | fused form: adverb | D140: most fused adpositions are adverbs or preverbs, not ADP | pêra = pê ra, têde = tê de |  |
| K298 | fused form: de-ezafe | D174 (Kundo): an inserted d is de-ezafe; base + -dê ezafe | verdê = ver + de-izafe (-dê), mîyandê = mîyan + de-izafe (-dê) |  |
| K299 | fused form: attached spelling | base + adposition; Bingöl 2026, p. 52 | verra = ver ra, cayode = cayo de |  |
| K300 | D166 moved: hadê | Correction: interjection "come on", not a fusion of ha+dê | hadê = hadê +INTJ |  |
| K301 | D166 moved: hade | Correction: interjection, variant of hadê | hade = hadê +INTJ +Var |  |
| K302 | D166 moved: hayde | Correction: interjection "come on" | hayde = hayde +INTJ |  |
| K303 | D166 moved: handê | Correction: "this much", variant of hende | handê = hende +ADV +Var |  |
| K304 | D166 moved: hande | Correction: "this much", variant of hende | hande = hende +ADV +Var |  |
| K305 | D166 moved: hinde | Correction: "this much", variant of hende | hinde = hende +ADV +Var |  |
| K306 | D166 moved: cêra | Correction: "apart"; not a fusion of ci+ra | cêra = cêra +ADV |  |
| K307 | D166 moved: desinde | Correction: "at once" | desinde = desinde +ADV |  |
| K308 | D166 moved: raverde | Correction: 2sg imperative of raverdayene without bi- (standard rabiverde) | raverde = raverdayene +VERB +Prs+Imp+2Sg+Var |  |
| K309 | D166 moved: raverdê | Correction: 2pl imperative of raverdayene without bi- (standard rabiverdê) | raverdê = raverdayene +VERB +Prs+Imp+2Pl+Var |  |
| K310 | D166 moved: pêrdê | Correction: dialect noun pêr "father" + ezafe -dê | pêrdê = pêr +N +Ez+Dê+Var+Dial |  |
| K311 | D166 removed | teyra (inflection of the noun teyr) and madê (made + ezafe) are not fused adpositions | teyra, madê |  |
