# STEP-terms-MT

Ten research articles in Earth and Planetary Sciences (STEP), written in English, were translated in full into French by the document-level MT system developed in MaTOS (Peng et al., 2025), trained on abstracts of scientific articles in this domain. In the translations, each occurrence of a base term (TV) or of one of its variants (V) was annotated by hand with its French translation, variation type, error labels and severity. Variation types follow (Cornejo Cárcamo et al., 2025), error labels follow (Cornejo Cárcamo et al., 2026). The annotation protocol and both typologies are in `docs/` (in French).

| | |
|---|---:|
| articles | 10 |
| sentence pairs | 4,432 |
| term families | 260 |
| term occurrences | 3,377 (1,505 TV, 1,872 V) |
| error labels | 4,329 |

## Files

| file | content |
|---|---|
| `data/documents.tsv` | the 10 articles and their references |
| `data/segments.tsv` | sentence pairs: English source and French MT output |
| `data/concepts.tsv` | term families |
| `data/occurrences.tsv` | one row per annotated occurrence, with its position in both sentences |
| `data/labels.tsv` | one row per error label, with its severity |
| `data/step_term_mt.jsonl` | the same data, one line per document |
| `codebook/` | error codes, variation types and severity scale |
| `raw/` | original files: sentence pairs and annotations |
| `scripts/build_dataset.py` | rebuilds `data/` and `codebook/` from `raw/` |
| `step_term_mt_dataset.xlsx` | all tables in one spreadsheet |

Positions are character offsets in the sentence as given in `segments.tsv`. They start at 0 and the end is excluded. The French position is left empty when the translation appears several times in the sentence or does not appear as written (`mt_span_status`). In the severity column, `NA` means that no severity was given: read the files with `keep_default_na=False` in pandas.

## Known issues

- Only the terms and variants identified beforehand are annotated. A sentence without annotation may still contain terms.
- Four occurrences in text 1 have no error label (T01_O0185, T01_O0238, T01_O0283, T01_O0476).
- T05_O0307 and T06_O0047 carry the label J (annotation to review).

## Citation

```
@inproceedings{carcamo:hal-05560658,
  TITLE = {{Qualitative analysis of machine-translated terms and their intratextual variants: how does the machine handle variation?}},
  AUTHOR = {Cornejo C{\'a}rcamo, Jos{\'e} and K{\"u}bler, Natalie and Mestivier, Alexandra},
  URL = {https://hal.science/hal-05560658},
  BOOKTITLE = {{Rencontres Doctorales Monique M{\'e}met -- 47e colloque du GERAS}},
  ADDRESS = {Dijon, France},
  ORGANIZATION = {{Groupe d'Etude et de Recherche en Anglais de Sp{\'e}cialit{\'e} (GERAS)}},
  YEAR = {2026},
  MONTH = Mar,
  HAL_ID = {hal-05560658},
}
```

## References

- Cornejo Cárcamo, J., Kübler, N., Mestivier, A. and Zhu, L. (2025). Proposition d'une méthodologie pour l'annotation de la variation dénominative dans les textes scientifiques en sciences de la Terre. Beyond Single Words, Paris. https://hal.science/hal-05442584
- Cornejo Cárcamo, J., Kübler, N. and Mestivier, A. (2026). Qualitative analysis of machine-translated terms and their intratextual variants: how does the machine handle variation? Rencontres Doctorales Monique Mémet, 47th GERAS Conference, Dijon. https://hal.science/hal-05560658
- Peng, Z., Bawden, R. and Yvon, F. (2025). Investigating Length Issues in Document-level Machine Translation. Proceedings of Machine Translation Summit XX, Volume 1, pages 4–23. https://aclanthology.org/2025.mtsummit-1.3/
