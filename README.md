# ZzaMorph: a finite-state morphological analyzer and generator for Zazaki

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25639025.svg)](https://doi.org/10.5281/zenodo.25639025)

**Dr. Veysel Yildizhan**, Project Manager and Coordinator
ORCID: [0000-0002-0419-2789](https://orcid.org/0000-0002-0419-2789) · vyildizhan@outlook.com

Zazaki (also called Kirmanckî, Kirdkî and Dimilkî) is treated in this work as a Kurdic language/dialect.

## Abstract

We present ZzaMorph, a finite-state morphological analyzer and generator for Zazaki built with HFST. It grows out of a Hunspell-based spelling checker and morphological analyzer developed as doctoral research (Yıldızhan, 2025). ZzaMorph is anchored in a standard orthography and also covers the variants we compiled from published and academic sources, each labelled so that it can be traced back to its source and related to the standard. The engine covers verbs, nouns, adjectives, closed word classes and derivation, and emits Universal Dependencies style features. In the current build it recognizes 14,930 of the 20,000 most frequent word types of our corpus (74.7%). We have not yet measured accuracy on a manually annotated test set.

## 1. Introduction

Morphological analysis is a basic layer for spelling correction, lexicography, corpus annotation and machine translation. Zazaki has rich inflection: nouns mark gender, number, case, definiteness and ezafe; verbs combine several stems with person, tense, aspect, mood and polarity; and past-tense transitive clauses follow ergative alignment. Dialectal variation adds further forms.

Our aim is an analyzer that (a) produces and recognizes standard forms, (b) recognizes attested variants without presenting them as standard, and (c) records the source of every rule and variant.

## 2. From the Hunspell thesis to ZzaMorph

The first stage of this work was a Hunspell analyzer and spelling checker based on a corpus of the journal *Vate* (Yıldızhan, 2025), whose Zazaki (`zza`) Hunspell resources are also available in [KurdishHunspell](https://github.com/sinaahmadi/KurdishHunspell) (Ahmadi, 2021). Its affix file holds 1,306 rules and its dictionary 73,893 entries (version 0.3). The first inflection tables of ZzaMorph come from that thesis.

For ZzaMorph we moved from affix stripping to finite-state transducers. We did not carry over the affix file. We used the dictionary as a source of lexical entries: verbs with a complete stem set and transitivity, and nouns and adjectives of the paradigm classes we had verified. We compared the output of the two systems and recorded the differences. We then built the verb lexicon around a table of verb stems that we compiled ourselves, and extended the grammar class by class against published descriptions. Every rule and decision is numbered in `rules/`.

## 3. Related work

Descriptive grammars of Zazaki include Paul (1998), Selcan (1998), Todd (2002) and Malmîsanij (2015). The position of Zazaki among Iranian languages is discussed in the literature, and not every author groups it in the same way (see Paul, 1998; Windfuhr, 2009; Yıldızhan, 2025).

Computational resources include a corpus for the Zaza–Gorani family (Ahmadi, 2020), the [KurdishHunspell](https://github.com/sinaahmadi/KurdishHunspell) morphological analyzer and spell checker for Sorani, Kurmanji and Zazaki (Ahmadi, 2021), the PARME parallel corpora (Ahmadi et al., 2025) and the UD_Zazaki-ZSD treebank (Universal Dependencies, n.d.). Our presentation and evaluation plan follow CKMorph, a finite-state analyzer for Central Kurdish (Naserzade et al., 2023). The finite-state method follows Beesley and Karttunen (2003).

## 4. Lexicon

The lexicon has four sources: the thesis dictionary, the Vate Working Group's unpublished Kirmanckî–Turkish dictionary draft (GXV; Grûba Xebate ya Vateyî, 2026), our own verb stem table, and words added by the author after checking the corpus.

| Network | Lemmas, all forms | Lemmas, standard only |
|---|---|---|
| Verbs | 1,990 | 1,184 |
| Nouns | 21,431 | 19,887 |
| Adjectives | 4,692 | 4,600 |
| Closed and other classes | 5,906 | 5,073 |
| Derivation | 1,515 | n/a |

A lemma may occur in more than one network, so the rows are not additive.

## 5. Morphotactics

Rules are organized by level: phonology and orthography, inflection, derivation, multiword constructions, variants and sources, and cross-cutting decisions. Each rule has a permanent number (K001–K510). The full rule set, with generated examples, is in `rules/`.

**Nouns and adjectives.** We model gender, number, case, definiteness and ezafe by paradigm class. Adjectives agree with the noun they modify.

![Figure 1: Finite-state morphotactics of Zazaki nominals and adjectives](figures/nominal-fst.svg)

*Figure 1. Finite-state morphotactics of Zazaki nominals: (a) noun inflection with optional two-layer derivation (`zza_nouns` / `zza_turetme`), and (b) consonant-final vs. vowel-final adjective agreement (`zza_adj`).*

**Verbs.** Each verb has a present stem, a subjunctive/imperative stem and a past stem, together with transitivity. In the first person singular of the subjunctive and future, the standard ending is *-a* (*bikera*, *do bikera*). In cells whose subject ends in *-ê*, the first person plural in *-îme* is also standard (*kenîme*). In past transitive clauses the verb agrees with the object.

**Copula.** We write the copula as a separate word in all cases. We treat attached spellings as spelling errors and the engine does not accept them.

**Preverbs and compound verbs.** Preverbal elements and light-verb compounds are modelled as separate layers.

![Figure 2: Verb morphotactics finite-state transducer](figures/verb-fst.svg)

*Figure 2. Verb morphotactics transducer (`zza_verbs`) showing mood particles, internal negation, three-stem branching (s1, s2, s3), split-ergative past-tense agreement, non-finite forms, and optional variant/dialect/source tags in the full layer.*

**Derivation.** Derived words carry a derivation feature. We apply one-lemma analysis where a form is lexicalized. The active participle is formed with *-ox*; *-oxe* is its feminine.

## 6. Orthography and phonology

Standard forms follow the Vate orthography (Grûba Xebate ya Vateyî, 2023). A glide *y* is inserted between vowels according to the preceding sound. When a vowel-final present stem meets an ending that begins with *e*, the *e* is dropped and no glide is inserted (*dana*, *şina*, *gêna*).

## 7. Variants and the standard

In this work, the standard follows the standardization recommendations of the Vate Working Group.

In the current implementation a headword of the GXV draft counts as standard and everything else is a variant or dialect form. We build two sets of networks: a standard set and a full set. In the full set, non-standard analyses carry `Variant=` or `Dialect=` features.

The variants are meant to lead to the standard: a user who types a regional form should reach the standard one. Sources of variant and dialect forms are Akdağ (2025), Qetekonij (2018), Yıldız (2023), Sermiyan (2019, 2026), Şanlı (2017), Bingöl (2013, 2026a, 2026b), Paul (1998), Selcan (1998), Kırkan (2020), the Kurdî 5–8 school books, and Demîr (2011). Demîr's verbs form a separate fallback network that is consulted only when the main engine gives no analysis.

## 8. Implementation

Grammar and lexicon are kept in tab-separated tables. Python scripts turn them into `lexc` files, which are compiled with HFST 3.16. The same transducers are used for analysis and generation. Features follow Universal Dependencies, with a mapping to Leipzig glossing abbreviations.

To build the lexicon files and run the tests, use `sh build.sh`. Compressed copies of the `lexc` files are in `lexc/`, with usage notes in `lexc/USAGE.txt`.

A limited version of our local web interface is in `site/`. The full service is at [nlp.vacorpus.com](https://nlp.vacorpus.com).

![Figure 3: Bidirectional dual-layer HFST architecture of ZzaMorph](figures/architecture-fst.svg)

*Figure 3. Bidirectional dual-layer HFST architecture of ZzaMorph, showing the five core networks (full and standard `_std` layers), the `zza_demir` fallback network, the TSV-to-HFST build pipeline, and variant-to-standard normalization (`normalize.py`).*

## 9. Coverage and testing

| Measure | Result |
|---|---|
| Most frequent 20,000 word types recognized | 14,930 (74.7%) |
| Modal/mood reference forms (Kırkan, 2021) | 44/44 |
| Object agreement reference forms | 17/17 |
| Participle reference forms | 36/36 |

The reference tables were derived while writing the rules. They guard against regressions and are not an independent evaluation. Coverage means that at least one analysis is returned, not that it is correct.

## 10. Limitations

- Accuracy and ambiguity have not been measured on a manually annotated set.
- "Standard" has two meanings in the current build: membership in the standard networks, and absence of a variant feature. They do not yet coincide for all forms.
- Some noun genders and classes are inferred and have not been verified one by one.
- Some headwords and paradigm classes are not yet covered.
- Some variant material collected from sources is not yet in the engine.
- Dialect forms rest on the sources cited and have not all been checked with speakers of each dialect.

## 11. Conclusion

ZzaMorph turns a corpus-based spelling checker into a documented finite-state morphology for Zazaki, with a standard core and traceable variants. Next steps are a manually annotated evaluation set and a single definition of the standard.

## Data availability

Tables, scripts, rules and `lexc` sources are in this repository. Transducers can be compiled from them with HFST. The Vate corpus is not distributed; only counts derived from it are included.

## Ethics

The study uses published and academic sources and a text corpus. It involved no experiments with human participants. Native-speaker judgments are those of the author.

## Use of AI tools

The author is a linguist; linguistic analysis, grammatical rules, lexicon curation, and native-speaker judgments are entirely the author's own work. Claude (Anthropic) was used as a coding assistant for writing and maintaining the software implementation (Python build scripts, tests, and the local web interface) under the author's direction and verification.

## Author contributions (CRediT)

Veysel Yildizhan: Conceptualization, Data curation, Formal analysis, Investigation, Methodology, Project administration, Resources, Software, Supervision, Validation, Writing – original draft, Writing – review and editing.

## Competing interests

The author is a member of the Vate Working Group, whose dictionary draft and orthography this work uses.

## Funding

This work received no funding.

## Acknowledgements

The author thanks Onur Şenoğlu and Deniz Gündüz for the verb conjugation table.

## Citation

Yildizhan, V. (2026). *ZzaMorph: a finite-state morphological analyzer and generator for Zazaki* (Version 1.0.1) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25639025

Structured citation metadata is in [`CITATION.cff`](CITATION.cff) (Concept DOI for all versions: [`10.5281/zenodo.25639025`](https://doi.org/10.5281/zenodo.25639025)).

## Licence

Data and text: [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Code: [PolyForm Noncommercial 1.0.0](LICENSE). Attribution is required; see `CITATION.cff`. Material from the GXV draft is used with the written permission of the Vate Working Group and is not covered by these licences without that group's consent. See `LICENSE-DATA`.

## References

Adak, A., Aydın, T., Acar, H., Ergün, Z., Tayfun, M., & Bingöl, İ. (n.d.). *Kurdî 8: Zazakî* [Unpublished textbook].

Ahmadi, S. (2020). Building a corpus for the Zaza–Gorani language family. In *Proceedings of the 7th Workshop on NLP for Similar Languages, Varieties and Dialects* (pp. 70–78).

Ahmadi, S. (2021). *Hunspell for Sorani Kurdish spell checking and morphological analysis*. arXiv:2109.06374. https://github.com/sinaahmadi/KurdishHunspell

Ahmadi, S., Sennrich, R., Karami, E., Marani, A., Fekrazad, P., Akbarzadeh Baghban, G., Hadi, H., Heidari, S., Dogan, M., Asadi, P., Bashir, D., Ghodrati, M. A., Amini, K., Ashourinezhad, Z., Baladi, M., Ezzati, F., Ghasemifar, A., Hosseinpour, D., Abbaszadeh, B., . . . Zamani Roodsari, S. (2025). PARME: Parallel corpora for low-resourced Middle Eastern languages. In *Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)* (pp. 30032–30053). https://doi.org/10.18653/v1/2025.acl-long.1451

Akdağ, S. (2025). *Taybetmendîyê fekê dewa Kilîseyî ya Şenguşî: Hetê morfolojîyê karan ra yew analîz* [Master's thesis, Mardin Artuklu Üniversitesi].

Beesley, K. R., & Karttunen, L. (2003). *Finite state morphology*. CSLI Publications.

Bingöl, İ. (2013). *Kirmanckî (Zazakî) de pêveronayîşê fekê Çewlîgî û Gimgimî* [Master's thesis, Mardin Artuklu Üniversitesi].

Bingöl, İ. (2026a). Verbal morphology and alignment in Zazaki: A comparative study of the Bingöl and Varto dialects. *Kurdiname, 14*, 39–62. https://doi.org/10.55106/kurdiname.1885943

Bingöl, İ. (2026b). *Zazakî de sentaks: Têverşanıtışê fekê vakur, merkez û başûrî* [Doctoral dissertation, Marmara Üniversitesi].

Demîr, B. (2011). *Dimilkî.Net: Zazaca sözlük*. http://www.dimilki.net

Grûba Xebate ya Vateyî. (2023). *Rastnuştişê kirmanckî (zazakî)* (3rd ed.). Weşanxaneyê Vateyî.

Grûba Xebate ya Vateyî. (2026). *Kirmanckî (Zazakî)-Tirkî sözlük taslağı* [Unpublished dictionary draft].

Kırkan, A. (2020). Zazakî de raweya fermanî. *Kurdiname, 3*, 99–108.

Kırkan, A. (2021). *Zazakî de kar*. Peywend.

Malmîsanij, M. (2015). *Kurmancca ile karşılaştırmalı Kırmancca (Zazaca) dilbilgisi*. Weşanxaneyê Vateyî.

Naserzade, M., Mahmudi, A., Veisi, H., Hosseini, H., & MohammadAmini, M. (2023). CKMorph: A comprehensive morphological analyzer for Central Kurdish. *International Journal of Digital Humanities, 5*, 187–232. https://doi.org/10.1007/s42803-022-00062-7

Paul, L. (1998). *Zazaki: Grammatik und Versuch einer Dialektologie*. Reichert.

Qetekonij, M. M. (2018). *Tayê xususîyetê fekê Şankuşî* (R. Lezgîn, Ed.). Weşanxaneyê Roşna.

Selcan, Z. (1998). *Grammatik der Zaza-Sprache: Nord-Dialekt (Dersim-Dialekt)*. Wissenschaft und Technik Verlag.

Sermiyan, U. (2019). *Tayê taybetmendîyê kirmanckîya Dêrsimî* [Master's thesis, Mardin Artuklu Üniversitesi].

Sermiyan, U. (2026). *The Dimbilî of Hezo* [Thesis, Universität Bamberg].

Şanlı, E. (2017). *Têvernayîşê kurmanckî û zazakî: Nimûneyê Licê û Hezanî* [Master's thesis, Mardin Artuklu Üniversitesi].

Todd, T. L. (2002). *A grammar of Dimili (also known as Zaza)* (2nd ed.). Iremet Förlag.

Universal Dependencies. (n.d.). *UD_Zazaki-ZSD*. https://universaldependencies.org

Windfuhr, G. (Ed.). (2009). *The Iranian languages*. Routledge.

Yıldırım, K., Adak, A., Acar, H., Ergün, Z., Bingöl, İ., & Pertev, R. (2016). *Kurdî 5: Zazakî* (5th ed.). Millî Eğitim Bakanlığı Yayınları.

Yıldırım, K., Adak, A., Acar, H., Aydın, T., Tayfun, M., Bingöl, İ., Pertev, R., Çeçen, R., Bülbül, M., & Ergün, Z. (2016). *Kurdî 6: Zazakî*. Millî Eğitim Bakanlığı Yayınları.

Yıldırım, K., Adak, A., Acar, H., Aydın, T., Tayfun, M., Pertev, R., Çeçen, R., Bülbül, M., Ergün, Z., & Bingöl, İ. (2016). *Kurdî 7: Zazakî*. Millî Eğitim Bakanlığı Yayınları.

Yıldız, P. (2023). *Dimilîyê modanî û fekê înan* [Doctoral dissertation, Dicle Üniversitesi].

Yıldızhan, V. (2025). *Zazaki için Hunspell: Vate Dergisi derlemi temelli morfolojik analizör ve yazım denetleyicisi* [Doctoral dissertation, Dicle Üniversitesi].
