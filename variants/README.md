# Variant to standard table

`variants.tsv.gz` is generated from the `lexc` files of build D215 (2026-12-25).
Columns: analysis (features without Variant, Dialect and Source), variant_form, standard_form, dialect, source.

| Network | Variant rows | Rows without a standard form |
|---|---|---|
| Verbs | 669,376 | 290,494 |
| Nouns | 388,552 | 22,390 |
| Adjectives | 132 | 5 |
| Closed classes | 1,533 | 939 |

Rows come from paradigm expansion, so they are inflected forms, not distinct words.
An empty standard_form means the standard networks have no form with the same analysis.
Source values `Guess` (inferred) and `Unattested` (generated, not found in a source) are not attestations.
The derivation network and the Demir fallback network are not included.
