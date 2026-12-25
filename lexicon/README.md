# Lexicon tables

Tab-separated, UTF-8 files read by the scripts in `src/`. Zazaki data are kept as written in the sources.

`gxv_headwords.txt` holds only headwords, part-of-speech codes and cross-references (`b.` = "see") from the Vate Working Group dictionary (GXV), used with the group's written permission. It contains no definitions or translations.

Some cells hold internal tag names that the engine reads as codes and converts to Universal Dependencies features (`src/etiket_donustur.py`): for example `sade`/`namite` (direct/oblique case), `yakın`/`uzak` (proximal/distal), `ön`/`araya` positions of preverbs, and pronoun types such as `işaret_sıfatı` (demonstrative determiner). `D<number>` in source and note columns is the number of a project decision.
