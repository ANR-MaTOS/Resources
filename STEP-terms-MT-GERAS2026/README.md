# STEP-terms-MT: denominative variation and terminology errors in machine-translated Earth science articles (EN→FR)

This repository contains the annotation of base terms and their denominative variants in ten English research articles in Earth and Planetary Sciences (STEP), and of their translation into French by one of the document-level MT systems developed in the ANR project MaTOS (Peng et al., 2025a): EuroLLM-9B fine-tuned on English–French abstracts in STEP from ParaEPS (Peng et al., 2026), prompted with *Translate the following English source text to French*. The annotation was carried out in two campaigns on Label Studio. In the first, each base term (TV) and each of its variants (V) was identified in the English source texts, and each variant was linked to its base term with a variation type (Cornejo Cárcamo et al., 2025). In the second, the French translation of each occurrence received error and coherence labels and a severity score (Cornejo Cárcamo et al., 2026). The annotation protocol and both typologies are in `docs/` (in French).

The Label Studio exports of both campaigns are available on Zenodo: https://doi.org/10.5281/zenodo.25098984. The tables in this repository were rebuilt from the cleaned annotation extractions in `raw/` by `scripts/build_dataset.py`.

| | |
|---|---:|
| articles | 10 |
| sentence pairs | 4,432 (2,000 with at least one annotated occurrence) |
| term families (base term and its variants) | 260 |
| term occurrences | 3,377 (1,505 TV, 1,872 V) |
| labels (error, coherence and control labels) | 4,329 |
| labels with a severity score | 1,024 |

A term family groups all occurrences annotated with the same base term (column `famille` of the annotation files), across texts; five families occur in more than one text.

## Files

| file | content |
|---|---|
| `data/documents.tsv` | the 10 articles: reference, DOI and counts |
| `data/segments.tsv` | sentence pairs: English source and French MT output |
| `data/concepts.tsv` | term families: a base term and its variants |
| `data/occurrences.tsv` | one row per annotated occurrence, with its position in both sentences |
| `data/labels.tsv` | one row per label, with its severity |
| `data/step_term_mt.jsonl` | the same data, one line per document |
| `codebook/` | error codes, variation types and severity scale (labels and definitions in French) |
| `docs/` | annotation protocol and typologies (in French) |
| `raw/` | input files: aligned sentence pairs and cleaned annotation extractions, with SHA-256 checksums |
| `scripts/build_dataset.py` | rebuilds `data/`, `codebook/`, the spreadsheet and `build_report.md` from `raw/` |
| `scripts/decisions_manuelles_traduction.tsv` | French positions decided by hand |
| `step_term_mt_dataset.xlsx` | all tables in one spreadsheet |

Positions are character offsets in the sentence as given in `segments.tsv`. They start at 0 and the end is excluded. The French position is left empty when the translation appears several times in the sentence or does not appear as written (`mt_span_status`). In the severity column, `NA` means that no severity was given: read the files with `keep_default_na=False` in pandas.

## Columns

**`documents.tsv`**

| column | content |
|---|---|
| `doc_id` | text identifier, `T01` to `T10` |
| `text_number` | text number, 1 to 10 |
| `file_stem` | name of the input file in `raw/`, without extension |
| `reference`, `url` | reference of the article and DOI link |
| `n_segments`, `n_annotated_segments` | sentence pairs, and sentence pairs with at least one annotated occurrence |
| `n_occurrences`, `n_concepts` | annotated occurrences and term families in the text |
| `source_file_alignment`, `source_file_annotation` | input files in `raw/` |

**`segments.tsv`**

| column | content |
|---|---|
| `seg_id` | sentence pair identifier, e.g. `T01_S0001` |
| `doc_id` | text |
| `seg_num` | position of the pair in the text, from 1 |
| `src_en`, `mt_fr` | English sentence and its French machine translation (whitespace normalised) |
| `n_occurrences` | annotated occurrences in the pair |

**`concepts.tsv`**

| column | content |
|---|---|
| `concept_id` | term family identifier, e.g. `C001` |
| `label_en` | base term of the family, in its most frequent spelling |
| `doc_ids` | texts in which the family occurs, separated by `\|` |
| `n_occurrences`, `n_TV`, `n_V` | occurrences, of which base-term and variant occurrences |
| `other_spellings` | other spellings of the family label in the annotation files, separated by `\|` |

**`occurrences.tsv`**

| column | content |
|---|---|
| `occ_id` | occurrence identifier, e.g. `T01_O0001` |
| `doc_id`, `seg_id`, `concept_id` | text, sentence pair and term family |
| `term_status` | `TV` (base term) or `V` (variant) |
| `variation_categories` | variation category of a variant (`VG`, `VMS`, `VR`, `VE`, `VL`); several categories, separated by `\|`, mark multiple changes; empty for base terms |
| `variation_subtypes` | variation subtypes as labelled in the annotation files (in French), separated by `\|` |
| `src_term`, `src_start`, `src_end` | English term and its position in `src_en` |
| `src_discontinuous` | `1` if the English term is discontinuous in the sentence |
| `src_span_status` | how the English position was established: `exact`, `shifted`, `other_sentence`, `unique_match`, `ambiguous` or `not_found` (see `scripts/build_dataset.py`) |
| `mt_term`, `mt_start`, `mt_end` | French translation as recorded by the annotators, and its position in `mt_fr` |
| `mt_span_status` | `unique_match`, `ambiguous` (several matches, no position), `not_found` (not found as written, no position) or `manual` (position set by hand) |
| `mt_n_matches` | number of matches of `mt_term` in `mt_fr` |
| `comment` | annotators' comment (in French) |
| `source_file`, `source_row` | file and row of the annotation in `raw/` |

**`labels.tsv`**

| column | content |
|---|---|
| `occ_id` | occurrence |
| `label_num` | rank of the label within the occurrence, from 1 |
| `code`, `code_short` | label as written in the annotation files (e.g. `A6_err_choixlexical`) and its short code (`A6`); see `codebook/error_codes.tsv` |
| `severity` | severity score, 1 to 3 (see `codebook/severity.tsv`), or `NA` when no severity was given |
| `ls_annotation_id` | identifier of the Label Studio annotation, when available |

## Loading the data

```python
import pandas as pd

occ = pd.read_csv("data/occurrences.tsv", sep="\t", keep_default_na=False)
labels = pd.read_csv("data/labels.tsv", sep="\t", keep_default_na=False)
segments = pd.read_csv("data/segments.tsv", sep="\t", keep_default_na=False)

# one row per label, with its occurrence and sentence pair
df = labels.merge(occ, on="occ_id").merge(segments[["seg_id", "src_en", "mt_fr"]], on="seg_id")
```

To rebuild the tables from `raw/`: `pip install openpyxl`, then `python3 scripts/build_dataset.py`.

## Known issues

- Only the terms and variants identified beforehand are annotated. A sentence without annotation may still contain terms.
- Four occurrences in text 1 have no error label (T01_O0185, T01_O0238, T01_O0283, T01_O0476).
- T05_O0307 and T06_O0047 carry the label J (annotation to review).

## Annotation procedure

Both campaigns were carried out by Master's students in translation and terminology and PhD students in translation studies: five annotators for the first campaign (two texts each), three for the second. The annotators met every week to discuss difficult cases, and in the second campaign each label results from a consensus among the three annotators. Terms, variants and the French equivalents proposed by the system were checked in the Géosciences corpus, in the terminology databases ARTES, Termium Plus, IATE and UNTERM, and on Google Scholar. The severity score is fixed for each error category (1 minor, 2 major, 3 critical; see `codebook/severity.tsv`). Since the labels result from consensus, no inter-annotator agreement was computed.

## Licence

The annotations (positions, variation types, labels and severity scores), the codebook and the documentation are distributed under the [Creative Commons Attribution 4.0 International licence](https://creativecommons.org/licenses/by/4.0/).

The English sentences and their French machine translation (`src_en`, `mt_fr` and the files in `raw/`) come from the ten source articles and are not covered by this licence. Each article remains subject to its own licence, and copyright remains with its authors or publishers:

| texts | licence |
|---|---|
| T04, T06, T10 | CC BY |
| T02 | CC BY-NC-ND |
| T03, T09 | publisher-specific open-access licence |
| T05, T08 | other open-access licence |
| T01, T07 | unknown |

Before reusing the article texts or their translations, check the licence of each article on the publisher's website.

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

@dataset{cornejocarcamo_2026_zenodo,
  AUTHOR = {[Cornejo Cárcamo, José, Kübler, Natalie, Mestivier, Alexandra, & Zhu, Lichao]},
  TITLE = {[Human annotation of denominative variation and terminological errors in the machine translation of Earth and Planetary Sciences research articles (English→French)]},
  YEAR = {2026},
  PUBLISHER = {Zenodo},
  DOI = {10.5281/zenodo.25098984},
  URL = {https://doi.org/10.5281/zenodo.25098984},
}
```

## Funding

This work was carried out within the ANR project MaTOS (Machine Translation for Open Science, ANR-22-CE23-0033).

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

– Peng, Z., Zhu, L., Bawden, R., Bénard, M., de la Clergerie, É., Huguin, M., Kübler, N., Lerner, P., Mestivier, A., & Yvon, F. (2026). Parallel Corpora of Scholarly Documents for English-French Machine Translation. 84–95. https://doi.org/10.63317/2jm9pkbjkg95

– Rossi, C., Cornejo Cárcamo, J., Kübler, N., & Mestivier, A. (2026, September 4). Errare humanum est: Regards croisés sur l’erreur en traduction humaine et automatique. Journée d’études Repenser l’erreur en traduction. https://hal.science/hal-05742555
