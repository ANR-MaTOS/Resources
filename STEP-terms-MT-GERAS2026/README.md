# STEP-terms-MT

Ten research articles in Earth and Planetary Sciences (STEP), written in English, were translated in full into French by the document-level MT system developed in MaTOS (Peng et al., 2025), trained on abstracts of scientific articles in this domain. In the translations, each occurrence of a base term (TV) or of one of its variants (V) was annotated by hand with its French translation, variation type, error labels and severity. Variation types follow (Cornejo Cárcamo et al., 2025), error labels follow (Cornejo Cárcamo et al., 2026). The annotation protocol and both typologies are in `docs/` (in French).

| | |
|---|---:|
| articles | 10 |
| sentence pairs | 4,432 |
| term chains | 260 |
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
@inproceedings{cornejocarcamo:hal-05898557,
  TITLE = {{Annotation humaine de la variation dénominative et des erreurs terminologiques dans les sorties de traduction automatique
}},
  AUTHOR = {Cornejo C{\'a}rcamo, Jos{\'e} and K{\"u}bler, Natalie and Mestivier, Alexandra and Zhu, Lichao},
  URL = {https://hal.science/hal-05898557},
  BOOKTITLE = {{Livrable D4.2-1}},
  ADDRESS = {Paris, France},
  ORGANIZATION = {{Projet ANR MaTOS}},
  YEAR = {2026},
  MONTH = Dec,
  HAL_ID = {hal-05898557},
}
```

## Project References

– Cornejo Cárcamo, J., Kübler, N., Mestivier, A. & Zhu, L. (2026). Annotation humaine de la variation dénominative et des erreurs terminologiques dans les sorties de traduction automatique. Livrable D4.2-1, Projet ANR MaTOS. https://hal.science/hal-05898557

– Cornejo Cárcamo, J., Kübler, N., Mestivier, A., & Zhu, L. (2026). Human annotation of denominative variation and terminological errors in the machine translation of Earth and Planetary Sciences research articles (English→French). https://doi.org/10.5281/zenodo.25098984

– Cornejo Cárcamo, J., Kübler, N., & Mestivier, A. (2026a). Annotation de la variation terminologique intratextuelle: Défis méthodologiques et mise en pratique sur Label Studio. Colloque international des Étudiant\timeses chercheur\timeseuses en DIdactique des langues et en Linguistique (CEDIL). https://hal.science/hal-05672038

– Cornejo Cárcamo, J., Kübler, N., & Mestivier, A. (2026b). Caractérisation de la variation terminologique en sciences de la Terre et des Planètes. École Doctorale 661 Sciences du langage. https://hal.science/hal-05658216

– Cornejo Cárcamo, J., Kübler, N., & Mestivier, A. (2026c). Qualitative analysis of machine-translated terms and their intratextual variants: How does the machine handle variation? Rencontres Doctorales Monique Mémet – 47e colloque du GERAS. https://hal.science/hal-05560658

– Cornejo Cárcamo, J., Kübler, N., Mestivier, A., & Zhu, L. (2025). Proposition d’une méthodologie pour l’annotation de la variation dénominative dans les textes scientifiques en sciences de la Terre. Beyond Single Words, Paris, France. https://hal.science/hal-05442584

– Cornejo Cárcamo, J., Mestivier, A., & Kübler, N. (2026, August 31). Specialised LLMs for Scientific Automatic Translation. European Society for the Study of English – Seminar 16: Translation and AI: Training and Practice. https://hal.science/hal-05736566

– Dahan, N., Yvon, F., & Bawden, R. (2026, October 28). TermJudge: A Document-Level Metric Judging, Not Counting, Terminology in Machine Translation Evaluation. WMT 2026 - The Eleventh Conference in Machine Translation. https://hal.science/hal-05762452

– Peng, Z., Bawden, R., & Yvon, F. (2025a). Investigating Length Issues in Document-level Machine Translation (arXiv:2412.17592). arXiv. https://doi.org/10.48550/arXiv.2412.17592

– Peng, Z., Bawden, R., & Yvon, F. (2025b). Self-Retrieval from Distant Contexts for Document-Level Machine Translation. WMT 2025 - Conference on Machine Translation. https://hal.science/hal-05353046
– Peng, Z., Zhu, L., Bawden, R., Bénard, M., Clergerie, É. D. L., Huguin, M., Kübler, N., Lerner, P., Mestivier, A., & Yvon, F. (2026). Parallel Corpora of Scholarly Documents for English-French Machine Translation. 84–95. https://doi.org/10.63317/2jm9pkbjkg95

– Rossi, C., Cornejo Cárcamo, J., Kübler, N., & Mestivier, A. (2026, September 4). Errare humanum est: Regards croisés sur l’erreur en traduction humaine et automatique. Journée d’études Repenser l’erreur en traduction. https://hal.science/hal-05742555
