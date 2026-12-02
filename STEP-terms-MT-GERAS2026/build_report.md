# Rapport de construction

Généré par `scripts/build_dataset.py`. Ne pas modifier à la main.

## Comptes

| | valeur |
|---|---:|
| documents | 10 |
| segments (paires de phrases) | 4432 |
| segments dont les blancs ont été normalisés | 221 |
| segments annotés | 2000 |
| concepts (familles) | 260 |
| occurrences | 3377 |
| occurrences TV / V | 1505 / 1872 |
| étiquettes | 4329 |

## Position du terme anglais (src_span_status)

| statut | occurrences |
|---|---:|
| exact | 3213 |
| shifted | 155 |
| other_sentence | 6 |
| unique_match | 0 |
| ambiguous | 1 |
| not_found | 2 |

Termes discontinus : 60.

En-tête C du document bilingue, par texte : T01: 19, T02: 15, T03: 15, T04: 15, T05: 15, T06: 15, T07: 15, T08: 13, T09: 15, T10: 17.

## Position de la traduction (mt_span_status)

| statut | occurrences |
|---|---:|
| unique_match | 2881 |
| manual | 7 |
| ambiguous | 403 |
| not_found | 86 |

## Positions françaises tranchées à la main (scripts/decisions_manuelles_traduction.tsv) (8)

- T01_O0080 « fault creep », traduit « glissement de faille », manual, position 52-72. « fault creep » est dans la parenthèse (also aseismic slip and fault creep), traduite « (également glissement aseismique et glissement de faille) ». Le « Glissement de faille » suivant traduit « Fault slip », non annoté.
- T01_O0083 « creep event », traduit « événement de glissement », manual, position 46-69. « creep event » est dans la parenthèse, traduite « (également événement de glissement et ...) ». « Événement de glissement lent » en début de phrase traduit « Slow slip event » (autre occurrence).
- T04_O0092 « gabbro », traduit « gabbro », manual, position 52-58. « b) deformed gabbro » est traduit « b) gabbro déformé ». « Gabbro » en a) appartient à « Uunimäki gabbro » (autre occurrence).
- T05_O0221 « continental forearc », traduit « marge continentale », not_found, sans position. Premier « continental forearc » (dans « marine and continental forearc »), traduit « marge marine et continentale ». La forme relevée, « marge continentale », est reconstituée et n'apparaît pas telle quelle à cet endroit.
- T05_O0223 « continental forearc », traduit « marge continentale », manual, position 212-230. Second « continental forearc » (« the continental forearc »), traduit « la marge continentale » en fin de phrase.
- T05_O0304 « N », traduit « N », manual, position 44-45. « N = 200 » est traduit « N = 200 ». Les autres « n » de la phrase sont des élisions (« l’on », « n’était »).
- T07_O0136 « friction angle », traduit « angle de frottement », manual, position 72-91. Premier « friction angle » (« the friction angleϕ »), traduit « l'angle de frottementϕ » : le ϕ collé empêchait la recherche automatique.
- T07_O0138 « friction angle », traduit « angle de frottement », manual, position 201-220. Second « friction angle » (« the friction angle is 15° »), traduit « l'angle de frottement est de 15° ».

## Positions françaises douteuses non tranchées (passées en ambiguous) (0)

Aucune.

## Terme retrouvé dans une autre phrase que segment_source (6)

- T01 ligne 169 (other_sentence) : terme « fault creep » retrouvé dans la phrase 250, alors que segment_source désigne une autre phrase
- T01 ligne 315 (other_sentence) : terme « seismic slip » retrouvé dans la phrase 250, alors que segment_source désigne une autre phrase
- T01 ligne 316 (other_sentence) : terme « seismic slip » retrouvé dans la phrase 250, alors que segment_source désigne une autre phrase
- T04 ligne 32 (other_sentence) : terme « UGB » retrouvé dans la phrase 108, alors que segment_source désigne une autre phrase
- T08 ligne 9 (other_sentence) : terme « Forearc basin » retrouvé dans la phrase 16, alors que segment_source désigne une autre phrase
- T08 ligne 168 (other_sentence) : terme « Outer forearc high » retrouvé dans la phrase 16, alors que segment_source désigne une autre phrase

## Occurrences sans étiquette (categorie_erreur vide) (4)

- T01_O0185 (T01 ligne 504)
- T01_O0238 (T01 ligne 506)
- T01_O0283 (T01 ligne 505)
- T01_O0476 (T01 ligne 507)

## Gravité unique « NA » étendue à toutes les étiquettes (I_non_erreur, B1 à B4) (3)

- T01_O0015 : I_non_erreur ## B3_same_trad_term_var / niveau « NA »
- T01_O0045 : I_non_erreur ## B3_same_trad_term_var / niveau « NA »
- T01_O0503 : I_non_erreur ## B3_same_trad_term_var / niveau « NA »

## Gravité non attribuée (nombre de gravités différent du nombre d'étiquettes) (1)

- T01_O0262 : A6_err_choixlexical ## A3_creation_litt / niveau « 3 »

## Séparateur « # » au lieu de « ## » (1)

- T01_O0014 : A6_err_choixlexical # B6_var_incorrect_incoherent

## Identifiants Label Studio en nombre différent des étiquettes (0)

Aucune.
