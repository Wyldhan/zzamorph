# 6. Cross-cutting decisions

## D189–D196

| No | Rule name | Rule | Generated words | Allomorphs, variants, dialect forms |
|---|---|---|---|---|
| K458 | derivation–inflection order (D189) | PREFIX + ROOT + TYPE1 + TYPE2 + BEL + HAL (+ separate copula). No derivational suffix after an inflectional ending (no counterexample in the corpus). | hêzdarîya (hêz+dar+îye+a); şaredarîyanê |  |
| K459 | two-layer derivation (D189, D190) | Derivation has at most two layers: TYPE1 (-dar, -kar, -ker, -baz, -van, -ij, -ik, -ox, -iş...) + TYPE2 (-îye, -ane, -ênî). No TYPE1 after TYPE2. One-lemma rule (dewij), -ox as noun, Derivation feature on 2,658 lemmas. | hêzdarîye, ajnevanîye, dewijane, alîkarîye |  |
| K460 | bê- / ne- prefix scope (D189) | bê-/ne- attaches directly to the root and forms an adjective; TYPE2 comes on top of it: [bê+root]+îye. | bêbextîye, bêvengîye, bêhîşîya |  |
| K461 | BEL + HAL combinations (D189) | BEL (-êk/-êke, -an, -î) co-occurs with HAL (-î/-e, -ê/-a/-o) only in êk+î, êk+ê, êk+o, êke+a, an+ê (-anê); plain plural -î closes the word. | dewijanê, hêzdarêkî |  |
| K462 | -îye feminine derivative (D189) | An -îye derivative is feminine; its oblique equals the direct form (no ending); e drops before a vowel-initial ending. | hetkarîye → hetkarîya |  |
| K463 | person distinction in plural (D193, D195) | In plural cells of the general present, subjunctive, future (D193) and intransitive past/perfect/plp/nfp (D195), ma (Person=1: -îme/-ê/-î), şima (Person=2: -ê/-î) and ê (Person=3: -ê/-î) are tagged separately. | kenê (1/2/3), kenîme (1); ameyê (1/2/3), ameyîme (1) |  |
| K464 | mood particle tag (D195) | The particles eke / wa / ganî are now tagged Zza_Particle=Eke/Wa/Gani instead of Mood=; Mood has a single value (Ind, Sub, Imp). | eke keno (+Zza_Particle=Eke); wa bikero (+Zza_Particle=Wa) |  |
| K465 | missing GXV headwords (D195) | Only missing headwords with a dictionary code were added: 505 nouns (n/m/zh) + 48 homonyms (nouns_homonyms.tsv). 679 headwords without a code, 16 verbs and multiword/hyphenated headwords were not added; 96 compound verbs. | nouns_hunspell.tsv (+505), nouns_homonyms.tsv (+48) |  |
| K466 | vowel-final dictionary adjectives (D196) | 535 adjectives written with the -e pattern in the GXV dictionary whose headword ends in a vowel (adjectives_vowel_d196.tsv) are connected through adj_paradigm_vowel.tsv (feminine -ye, plural -yî, oblique plural -yan). | adî → adîye / adîyî / adîyan; abaza → abazaye / abazayî / abazayan |  |

## D197–D215

| No | Rule name | Rule | Generated words | Allomorphs, variants, dialect forms |
|---|---|---|---|---|
| K496 | dolaylı imperative stemsi (D198) | The 3rd-person imperative is built on the S2 (subjunctive) stem; old S1 forms are +Var. | bikero, bido, bivajo, şêro, bêro | biko, bidayo (+Var) |
| K497 | intransitive plp/nfp ma (D198) | 1pl -bîyîme is standard; -bîme is +Var. | kewtbîyîme, amebîyîme, şîbîyîme | kewtbîme, amebîme (+Var) |
| K498 | object ma with vowel-final transitive stem (D199) | -yîme by y-insertion in past and perfect; plp/nfp -bîme. | dayîme, dîyîme, kerdbîme | dîme (+Var) |
| K499 | ma -îme/-yîme (D201) | -ê and -îme are both standard in all tenses; short -me after -îy is +Var. | kenîme, bikerîme, kewtîme, bibîme | şîme (+Var) |
| K500 | inflection of derived nouns (D206) | Derivatives in -dar, -kar, -ker, -baz, -van inflect as masculine nouns as well as adjectives. | goşdar, xizmetkar |  |
| K501 | dialect layer (D207, D213, D214) | A dialect form enters only on the basis of a source, with +Variant and Dialect features; it does not enter the standard layer. Entries without a source were removed. |  | Kilise, Sankus, DersimWest, DersimEast, Hezo, Hezan, CermikSiverek |
| K502 | four subjunctive cells (D208) | sbjprf, sbjplp, dosbjprf, dosbjplp; forms without an attestation get Source=Unattested. | kerdbo, şîbîyayêne, do şîbo |  |
| K503 | Demîr layer (D209) | Bahrî Demîr's verbs form a separate network (zza_demir), consulted only when the main engine gives no analysis. |  | +Source=Demir |
| K504 | root in derivation (D210) | Feminine -e drops before a vowel-initial suffix; if neither the stripped root nor its -e form is in the dictionary, the word counts as a root. | dewe > dewij; guhdar (root) |  |
| K505 | linking roots to GXV (D211) | Gender and headword are checked against GXV; a feminine noun with a short indefinite -êk is +Var. | roje > rojêk | şewêk, saetêk (+Var) |
| K506 | est and çin (D28, D215) | Both are adverbs only; the copula is written separately. | est o, çin a |  |
| K507 | deme, sare, bendike (D215) | deme is an adverb; sare is a masculine and bendike a feminine noun. | deme, sare, bendike |  |
| K508 | meşîbîyayê (D215) | Single reading: negative past-habitual subjunctive (sbjipf). |  | meşîbîyayê, meşîbîyayêne (Kilise) |
| K509 | active participle (D215; Malmîsanij 10.3) | S3 + -ox (masc.), -oxe (fem.), -oxî (plural); y after a vowel. Not built from -îyayene verbs. Linked to the verb lemma with VerbForm=Part, Voice=Act. | rotene: rotox / rotoxe / rotoxî; werdene: werdox / werdoxe / werdoxî | vatoxî |
| K510 | not counted as derived (D215) | These words count as roots; they get no derivation feature. | haydar, zarok, peyker, netewe, biray, qantir, korkut |  |
