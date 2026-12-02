#!/usr/bin/env python3
"""Construit les tables du jeu de données à partir des fichiers d'origine (raw/).

    python3 scripts/build_dataset.py

Entrées (lecture seule)
  raw/Source_TA_alignés/Texte_<n>_ENFR_*.xlsx          phrases EN et sortie de TA FR, une paire par ligne
  raw/Annotations_clean_erreursTA/*Texte<n>_clean_variation*.xlsx   une ligne par occurrence annotée
  docs/typologie_des_erreurs_terminologiques.md        définitions des codes d'erreur
  scripts/decisions_manuelles_traduction.tsv           positions françaises tranchées à la main
Sorties
  data/{documents,segments,concepts,occurrences,labels}.tsv
  data/step_term_mt.jsonl                              mêmes données, une ligne JSON par document (relit les TSV)
  codebook/{error_codes,variation_types,severity}.tsv
  step_term_mt_dataset.xlsx                            vue de lecture (une feuille par table)
  build_report.md                                      comptes et cas particuliers

Conventions
  Texte : blancs (retours à la ligne, espaces multiples, insécables) réduits à une espace.
  Positions : en caractères, dans le texte normalisé de la phrase, début inclus, fin exclue, à partir de 0.

Position du terme anglais. La colonne `position` des fichiers d'annotation est l'indice du terme dans le document
bilingue de Label Studio : pour chaque paire i, la phrase anglaise e_i puis sa traduction f_i,
3 caractères de séparation par paire, après un en-tête de C caractères. Le début de e_i y vaut
C + 3*i + somme_{j<i}(len(e_j) + len(f_j)) (longueurs brutes). C est estimé par texte (résidu le
plus fréquent sur les lignes sans ambiguïté). Pour chaque ligne, on cherche le terme dans les phrases
égales à segment_source et on garde l'occurrence dont le résidu est le plus proche de C.
Statuts (src_span_status) :
  exact            résidu égal à C
  shifted          résidu à moins de TOLERANCE caractères de C (première phrase, petits décalages)
  other_sentence   position compatible avec une phrase voisine de segment_source, où le terme se trouve
  unique_match     résidu hors tolérance, mais le terme n'apparaît qu'une fois dans segment_source
  ambiguous        plusieurs occurrences du terme dans segment_source, aucune compatible avec la position
  not_found        terme introuvable
Dans les trois derniers cas, la phrase retenue est segment_source.
Recherche du terme : mots entiers d'abord (avec forme discontinue : mots du terme dans l'ordre,
écart maximal MAX_GAP), simple sous-chaîne ensuite.

Position de la traduction française. Les fichiers d'annotation n'en donnent pas : on cherche
traduction_fr dans la phrase traduite (mots entiers, puis sous-chaîne, puis sans la casse).
Statuts (mt_span_status) : unique_match, ambiguous (plusieurs occurrences, position non renseignée),
not_found (forme reconstituée lors de l'annotation, absente telle quelle de la phrase), manual (tranché à la main).
Une position trouvée est douteuse si la traduction réapparaît dans la phrase avec une autre casse, ou
si deux occurrences du même terme anglais dans la phrase reçoivent la même position. Les cas douteux
sont tranchés dans scripts/decisions_manuelles_traduction.tsv. Un cas douteux qui n'y figure pas
passe en ambiguous et est signalé dans build_report.md.
"""

from __future__ import annotations

import bisect
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
SRC_DIR = next(p for p in RAW.iterdir() if p.is_dir() and p.name.startswith("Source_TA_align"))
ANN_DIR = RAW / "Annotations_clean_erreursTA"
DATA = ROOT / "data"
CODEBOOK = ROOT / "codebook"
TYPOLOGY_MD = ROOT / "docs" / "typologie_des_erreurs_terminologiques.md"
DECISIONS = ROOT / "scripts" / "decisions_manuelles_traduction.tsv"
NUMERIC_COLS = {"text_number", "n_segments", "n_annotated_segments", "n_occurrences", "n_concepts", "seg_num",
                "n_TV", "n_V", "src_start", "src_end", "src_discontinuous", "mt_start", "mt_end", "mt_n_matches",
                "source_row", "label_num", "n_labels"}

PAIR_SEPARATOR = 3
TOLERANCE = 12
MAX_GAP = 80
LEVELS = ("words", "substring")

# Références bibliographiques : en-têtes <metadata> des textes anglais du projet (déc. 2025).
# Texte 1 n'a pas d'en-tête : référence vérifiée sur les notices en ligne (eScholarship, OSTI), 2026-11-16.
DOC_META = {
    1: ("R. Bürgmann, The geophysics, geology and mechanics of slow fault slip, Earth and Planetary Science "
        "Letters, Volume 495, 2018, Pages 112-134", "https://doi.org/10.1016/j.epsl.2018.04.062"),
    2: ("Robert R. Loucks, Deep entrapment of buoyant magmas by orogenic tectonic stress: Its role in "
        "producing continental crust, adakites, and porphyry copper deposits, Earth-Science Reviews, "
        "Volume 220, 2021", "https://doi.org/10.1016/j.earscirev.2021.103744"),
    3: ("Samuel Angiboust, Jesus Muñoz-Montecinos, Aitor Cambeses, Tom Raimondo, Damien Deldicque, "
        "Antonio Garcia-Casco, Jolts in the Jade factory: A route for subduction fluids and their "
        "implications for mantle wedge seismicity, Earth-Science Reviews, Volume 220, 2021, 103720",
        "https://www.sciencedirect.com/science/article/abs/pii/S001282522100221X"),
    4: ("Jaakko Kara, Tuomas Leskelä, Markku Väisänen, Pietari Skyttä, Yann Lahaye, Markku Tiainen, "
        "Hanna Leväniemi, Early Svecofennian rift-related magmatism: Geochemistry, U-Pb-Hf zircon isotope "
        "data and tectonic setting of the Au-hosting Uunimäki gabbro, SW Finland, Precambrian Research, "
        "Volume 364, 2021, 106364", "https://www.sciencedirect.com/science/article/pii/S0301926821002928"),
    5: ("Orlando Álvarez, Mario Gimenez, Andrés Folguera, Carlos Alberto Moreno Chaves, Carla Braitenberg, "
        "Reviewing megathrust slip behavior for recent Mw > 8.0 earthquakes along the Peru-Chilean margin "
        "from satellite GOCE gravity field derivatives, Tectonophysics, Volume 769, 2019, 228188",
        "https://doi.org/10.1016/j.tecto.2019.228188"),
    6: ("Dapeng Zhao, Jian Wang, Zhouchuan Huang, Xin Liu, Seismic structure and subduction dynamics of "
        "the western Japan arc, Tectonophysics, Volume 802, 2021, 228743",
        "https://www.sciencedirect.com/science/article/pii/S0040195121000275"),
    7: ("Tan, E., Lavier, L. L., Van Avendonk, H. J., & Heuret, A. (2012). The role of frictional strength "
        "on plate coupling at the subduction interface. Geochemistry, Geophysics, Geosystems, 13(10).",
        "https://doi.org/10.1029/2012GC004214"),
    8: ("C. Witt, J.Y. Reynaud, D. Barba, M. Poujol, C. Aizprua, M. Rivadeneira, C. Amberg, From accretion "
        "to forearc basin initiation: The case of SW Ecuador, Northern Andes, Sedimentary Geology, "
        "Volume 379, 2019, Pages 138-157", "https://doi.org/10.1016/j.sedgeo.2018.11.009"),
    9: ("P. Agard, C. Prigent, M. Soret, B. Dubacq, S. Guillot, D. Deldicque, Slabitization: Mechanisms "
        "controlling subduction development and viscous coupling, Earth-Science Reviews, Volume 208, 2020, "
        "103259", "https://doi.org/10.1016/j.earscirev.2020.103259"),
    10: ("E.H. Rutter, D.R. Faulkner, R. Burgess, Structure and geological history of the Carboneras Fault "
         "Zone, SE Spain: Part of a stretching transform fault system, Journal of Structural Geology, "
         "Volume 45, 2012, Pages 68-86", "https://doi.org/10.1016/j.jsg.2012.08.009"),
}

# Niveau 1 de la typologie (la colonne source_erreur du Texte 3 en donne l'abréviation).
BLOCKS = {
    "A": ("lexi-termino", "Erreurs lexicales et terminologiques"),
    "B": ("lexi-termino", "Erreurs lexicales et terminologiques"),
    "C": ("synt-struct", "Erreurs syntaxiques et structurelles"),
    "D": ("synt-struct", "Erreurs syntaxiques et structurelles"),
    "E": ("lang-cib", "Erreurs d'adaptation à la langue cible"),
    "F": ("lang-cib", "Erreurs d'adaptation à la langue cible"),
    "G": ("transfert", "Erreurs de transfert"),
    "H": ("transfert", "Erreurs de transfert"),
    "I": ("absence", "Absence d'erreur"),
    "J": ("", "Type annotateur"),
}
EXTRA_CODES = {  # codes définis seulement dans le tableau récapitulatif de la typologie
    "I": ("Aucune erreur", "Aucune erreur", "Aucune erreur de traduction concernant le terme ou la variante."),
    "J": ("Type annotateur", "Annotation à revoir",
          "Annotations à revoir ou à discuter en cas de doute."),
}

VARIATION_CATEGORIES = {
    "VG": "Variation graphique",
    "VMS": "Variation morphosyntaxique",
    "VR": "Variation par réduction",
    "VE": "Variation par expansion",
    "VL": "Variation lexicale",
}
# Sous-types tels qu'écrits dans les fichiers d'annotation -> libellé de docs/typologie_des_variations_terminologiques.csv
VARIATION_SUBTYPE_LABELS = {
    "VG MWT abréviation sigle": "Alternance entre un terme complexe (MWT) et un acronyme/sigle/abréviation",
    "VG termes formes artificielles": "Termes et formes artificielles (symboles, formules chimiques et autres)",
    "VG changement ortho": "Changements orthographiques (tiret, espace, minuscule, majuscule, région)",
    "VG abréviation certains constituants": "Abréviation de certains constituants d'un terme complexe",
    "VMS changement structure": "Changement de structure",
    "VMS changement morpho": "Changement morphologique",
    "VMS changement ordre constituants": "Changement de l'ordre des constituants",
    "VMS changement flexion": "Changement concernant la flexion",
    "VMS flexion": "Changement concernant la flexion",
    "VR extension": "Réduction de l'extension",
    "VR base": "Réduction de la base",
    "VR autres": "Autres réductions",
    "VE trait sémantique": "Ajout d'un trait sémantique ou attribut (pertinent mais superflu)",
    "VE insertion lexicale": "Insertion lexicale (nominale, verbale, paraphrastique)",
    "VL changement base": "Unité complexe : changement de la base",
    "VL changement extension": "Unité complexe : changement d'extension (attribut)",
    "VL changement base extension": "Unité complexe : changement de la base et de l'extension",
}

SEVERITY = [
    ("0", "neutre", "Une meilleure traduction est possible, mais la traduction proposée ne peut être pénalisée "
                    "comme une erreur (niveau prévu par la grille, jamais utilisé dans ces données)."),
    ("1", "mineur", "Impact très limité sur le texte cible : ne nuit ni à la lisibilité, ni à la compréhension, "
                    "ni à la pertinence du contenu."),
    ("2", "majeur", "Impact majeur sur la traduction : affecte la compréhension, la lisibilité ou la pertinence "
                    "du message."),
    ("3", "critique", "Obstacle à l'utilisation du texte : perte de sens ou distorsion grave."),
    ("NA", "non noté", "Pas de gravité attribuée. La typologie des erreurs ne prévoit pas de gravité pour "
                       "I_non_erreur, J et les étiquettes B (B1 à B7)."),
]


# ------------------------------------------------------------------ texte
def clean(v) -> str:
    return "" if v is None else " ".join(str(v).split())


def clean_multiline(v) -> str:
    """Commentaires : lignes non vides jointes par « / »."""
    if v is None:
        return ""
    return " / ".join(clean(line) for line in str(v).splitlines() if clean(line))


def normalize_with_map(s: str):
    """Texte aux blancs réduits + indice normalisé de chaque caractère brut non blanc."""
    out, idx, pending = [], [], False
    for ch in s:
        if ch.isspace():
            pending = bool(out)
            idx.append(None)
        else:
            if pending:
                out.append(" ")
                pending = False
            idx.append(len(out))
            out.append(ch)
    return "".join(out), idx


def split_multi(v) -> list[str]:
    """Valeurs séparées par « ## » (une fois par « # »)."""
    if v is None:
        return []
    return [x.strip() for x in re.split(r"\s*#{1,2}\s*", str(v)) if x.strip()]


def term_pattern(term: str, bounded: bool) -> re.Pattern:
    words = term.split()
    core = r"\s+".join(re.escape(w) for w in words)
    if bounded:
        core = r"(?<!\w)" + core + r"(?!\w)"
    return re.compile(core, re.IGNORECASE)


def term_spans(sentence: str, term: str, level: str):
    """Occurrences (début, fin, discontinu) du terme dans la phrase brute, sans tenir compte de la casse."""
    if not term:
        return []
    if level == "substring":
        pat = term_pattern(term, bounded=False)
        return [(m.start(1), m.end(1), False)
                for m in re.finditer(r"(?=(" + pat.pattern + r"))", sentence, re.IGNORECASE)]
    spans = [(m.start(), m.end(), False) for m in term_pattern(term, bounded=True).finditer(sentence)]
    words = term.split()
    if len(words) < 2:
        return spans
    seen = {(a, b) for a, b, _ in spans}
    word_pats = [term_pattern(w, bounded=True) for w in words]
    for m0 in word_pats[0].finditer(sentence):
        cur, ok = m0.end(), True
        for p in word_pats[1:]:
            m = p.search(sentence, cur)
            if not m or m.start() - cur > MAX_GAP:
                ok = False
                break
            cur = m.end()
        if ok and (m0.start(), cur) not in seen:
            spans.append((m0.start(), cur, True))
    return spans


def find_all(hay: str, needle: str, bounded: bool, ignore_case: bool):
    flags = re.IGNORECASE if ignore_case else 0
    core = re.escape(needle)
    if bounded:
        core = r"(?<!\w)" + core + r"(?!\w)"
    return [m.start(1) for m in re.finditer(r"(?=(" + core + r"))", hay, flags)]


# ------------------------------------------------------------------ lecture
def read_sheet(path: Path):
    ws = openpyxl.load_workbook(path, read_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    header = [str(h).strip() if h is not None else "" for h in rows[0]]
    out = []
    for k, r in enumerate(rows[1:], start=2):
        if any(v is not None for v in r):
            d = dict(zip(header, r))
            d["_row"] = k
            out.append(d)
    return out


def discover():
    src, ann = {}, {}
    for p in SRC_DIR.glob("*.xlsx"):
        src[int(re.match(r"Texte_(\d+)_", p.name).group(1))] = p
    for p in ANN_DIR.glob("*.xlsx"):
        ann[int(re.search(r"Texte(\d+)_clean", p.name).group(1))] = p
    assert set(src) == set(ann) == set(range(1, 11)), (sorted(src), sorted(ann))
    return [(n, src[n], ann[n]) for n in range(1, 11)]


# ------------------------------------------------------------------ position du terme anglais
def decode_positions(rows, pairs):
    cum = [0]
    for e, f in pairs:
        cum.append(cum[-1] + len(e) + len(f))
    by_sentence = defaultdict(list)
    for i, (e, _) in enumerate(pairs):
        by_sentence[clean(e)].append(i)

    def residual(r, i, a):
        return int(r["position"]) - (PAIR_SEPARATOR * i + cum[i]) - a

    def candidates(r, level):
        out = []
        for i in by_sentence.get(clean(r["segment_source"]), []):
            for a, b, disc in term_spans(pairs[i][0], clean(r["terme_anglais"]), level):
                out.append((i, a, b, disc, residual(r, i, a)))
        return out

    est = Counter()
    for r in rows:
        c = candidates(r, "words")
        if len(c) == 1:
            est[c[0][4]] += 1
    C = est.most_common(1)[0][0]
    starts = [C + PAIR_SEPARATOR * i + cum[i] for i in range(len(pairs))]

    def best(c):
        return min(c, key=lambda x: (abs(x[4] - C), x[0]))

    decoded = []
    for r in rows:
        found = None
        for level in LEVELS:
            c = [x for x in candidates(r, level) if abs(x[4] - C) <= TOLERANCE]
            if c:
                i, a, b, disc, res = best(c)
                found = (i, a, b, disc, "exact" if res == C else "shifted")
                break
        if found is None:
            pos = int(r["position"])
            i0 = max(0, bisect.bisect_right(starts, pos) - 1)
            for level in LEVELS:
                c = []
                for j in (i0, i0 - 1, i0 + 1):
                    if 0 <= j < len(pairs):
                        for a, b, disc in term_spans(pairs[j][0], clean(r["terme_anglais"]), level):
                            res = residual(r, j, a)
                            if abs(res - C) <= TOLERANCE:
                                c.append((j, a, b, disc, res))
                if c:
                    found = (*best(c)[:4], "other_sentence")
                    break
        if found is None:
            for level in LEVELS:
                c = candidates(r, level)
                if c:
                    found = (*c[0][:4], "unique_match") if len(c) == 1 else (None, None, None, None, "ambiguous")
                    break
        decoded.append(found or (None, None, None, None, "not_found"))

    # phrase de chaque ligne : celle du décodage, sinon segment_source (la plus proche de la position si doublon)
    seg_of = []
    for r, d in zip(rows, decoded):
        if d[0] is not None:
            seg_of.append(d[0])
            continue
        cands = by_sentence.get(clean(r["segment_source"]), [])
        assert cands, f"segment_source introuvable (ligne {r['_row']})"
        pos = int(r["position"])
        seg_of.append(min(cands, key=lambda i: abs(starts[i] - pos)))
    return C, decoded, seg_of


# ------------------------------------------------------------------ position de la traduction
def locate_translation(mt_text: str, term: str):
    if not term:
        return None, None, "not_found", 0
    for bounded, ic in ((True, False), (False, False), (True, True), (False, True)):
        hits = find_all(mt_text, term, bounded, ic)
        if hits:
            if len(hits) == 1:
                return hits[0], hits[0] + len(term), "unique_match", 1
            return None, None, "ambiguous", len(hits)
    return None, None, "not_found", 0


# ------------------------------------------------------------------ codebook
def md_plain(s: str) -> str:
    s = s.replace("\\", "")
    s = re.sub(r"\*+", "", s)
    return " ".join(s.split())


def parse_typology(path: Path):
    """code court -> (libellé de famille, libellé du code, définition), depuis « Explication des catégories »."""
    text = path.read_text(encoding="utf-8")
    body = text.split("Explication des catégories", 1)[1]
    family_label, out = {}, {}
    for line in body.splitlines():
        m = re.match(r"^###\s+([A-H])\.\s+(.*)$", line)
        if m:
            family_label[m.group(1)] = md_plain(m.group(2))
            continue
        m = re.match(r"^\|\s*([A-H]\d)\.\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$", line)
        if m:
            code = m.group(1)
            out[code] = (family_label.get(code[0], ""), md_plain(m.group(2)), md_plain(m.group(3)))
    return out


# ------------------------------------------------------------------ écriture
def write_tsv(path: Path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        for r in rows:
            assert len(r) == len(header)
            for v in r:
                assert "\t" not in str(v) and "\n" not in str(v), (path.name, v)
            w.writerow(r)


def add_sheet(wb, title, header, rows, widths=None, wrap=()):
    ws = wb.create_sheet(title)
    ws.append(header)
    numeric = [h in NUMERIC_COLS for h in header]
    for r in rows:
        ws.append([int(v) if isnum and isinstance(v, str) and re.fullmatch(r"-?\d+", v) else v
                   for v, isnum in zip(r, numeric)])
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for k, h in enumerate(header, start=1):
        width = (widths or {}).get(h, min(max(len(str(h)) + 2, 10), 40))
        ws.column_dimensions[get_column_letter(k)].width = width
        if h in wrap:
            for cell in ws.iter_rows(min_row=2, min_col=k, max_col=k):
                cell[0].alignment = Alignment(wrap_text=True, vertical="top")


def write_jsonl(path: Path):
    """Une ligne JSON par document, construite en relisant les TSV de data/ (mêmes valeurs, structure imbriquée).
    Champ vide -> null, listes séparées par « | » -> listes, positions et rangs -> entiers. La gravité reste
    une chaîne (« 1 », « 2 », « 3 », « NA ») car NA est une valeur (gravité non notée), null = non attribuée."""
    def read(name):
        with open(DATA / name, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f, delimiter="\t"))

    def num(v):
        return int(v) if v != "" else None

    def text(v):
        return v if v != "" else None

    def items(v):
        return v.split("|") if v != "" else []

    concepts = {c["concept_id"]: c["label_en"] for c in read("concepts.tsv")}
    labels = defaultdict(list)
    for lab in sorted(read("labels.tsv"), key=lambda x: (x["occ_id"], int(x["label_num"]))):
        labels[lab["occ_id"]].append({"code": lab["code"], "code_short": lab["code_short"],
                                      "severity": text(lab["severity"]),
                                      "ls_annotation_id": text(lab["ls_annotation_id"])})
    occ_by_seg = defaultdict(list)
    for o in read("occurrences.tsv"):
        occ_by_seg[o["seg_id"]].append({
            "occ_id": o["occ_id"], "concept_id": o["concept_id"], "concept": concepts[o["concept_id"]],
            "term_status": o["term_status"],
            "variation_categories": items(o["variation_categories"]),
            "variation_subtypes": items(o["variation_subtypes"]),
            "src": {"term": o["src_term"], "start": num(o["src_start"]), "end": num(o["src_end"]),
                    "discontinuous": None if o["src_discontinuous"] == "" else o["src_discontinuous"] == "1",
                    "status": o["src_span_status"]},
            "mt": {"term": o["mt_term"], "start": num(o["mt_start"]), "end": num(o["mt_end"]),
                   "status": o["mt_span_status"], "n_matches": int(o["mt_n_matches"])},
            "labels": labels[o["occ_id"]],
            "comment": text(o["comment"]),
            "source": {"file": o["source_file"], "row": int(o["source_row"])},
        })
    segs_by_doc = defaultdict(list)
    for s in read("segments.tsv"):
        segs_by_doc[s["doc_id"]].append({"seg_id": s["seg_id"], "seg_num": int(s["seg_num"]),
                                         "src_en": s["src_en"], "mt_fr": s["mt_fr"],
                                         "occurrences": occ_by_seg[s["seg_id"]]})
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for d in read("documents.tsv"):
            rec = {"doc_id": d["doc_id"], "text_number": int(d["text_number"]), "reference": d["reference"],
                   "url": text(d["url"]), "source_file_alignment": d["source_file_alignment"],
                   "source_file_annotation": d["source_file_annotation"], "segments": segs_by_doc[d["doc_id"]]}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


# ------------------------------------------------------------------ construction
def main():
    documents, segments, occurrences, labels = [], [], [], []
    concept_forms = defaultdict(Counter)
    report = defaultdict(list)
    counts = Counter()
    seg_text = {}

    for n, src_path, ann_path in discover():
        doc_id = f"T{n:02d}"
        pairs = [(str(r["sentence"] or ""), str(r["sortie_TA"] or "")) for r in read_sheet(src_path)]
        norm_pairs = [(normalize_with_map(e), normalize_with_map(f)) for e, f in pairs]
        rows = read_sheet(ann_path)
        C, decoded, seg_of = decode_positions(rows, pairs)
        report["header_C"].append(f"{doc_id}: {C}")

        doc_occ = []
        for r, (i, a, b, disc, status), si in zip(rows, decoded, seg_of):
            (src_norm, src_idx), (mt_norm, _) = norm_pairs[si]
            seg_id = f"{doc_id}_S{si + 1:04d}"
            src_term = clean(r["terme_anglais"])
            if i is not None:
                na, nb = src_idx[a], src_idx[b - 1] + 1
                surface = src_norm[na:nb]
                if not disc:
                    assert surface.lower() == src_term.lower(), (doc_id, r["_row"], surface, src_term)
                src_start, src_end, src_disc = na, nb, int(disc)
            else:
                src_start = src_end = ""
                src_disc = ""
            if clean(r["segment_source"]) != src_norm:
                report["segment_source_differs"].append(
                    f"{doc_id} ligne {r['_row']} ({status}) : terme « {src_term} » retrouvé dans la phrase "
                    f"{si + 1}, alors que segment_source désigne une autre phrase")
            mt_term = clean(r["traduction_fr"])
            mt_start, mt_end, mt_status, mt_n = locate_translation(mt_norm, mt_term)
            fam = clean(r["famille"])
            key = fam.lower().rstrip(" .,;")
            concept_forms[key][fam] += 1
            vt = clean(r.get("variation_type"))
            subtypes = [clean(x) for x in vt.split(";") if clean(x)]
            cats = []
            for s in subtypes:
                c0 = s.split()[0]
                assert c0 in VARIATION_CATEGORIES, s
                if c0 not in cats:
                    cats.append(c0)
            status_tv = clean(r["type"])
            assert status_tv in ("TV", "V")
            if status_tv == "TV":
                assert not subtypes, (doc_id, r["_row"])
            doc_occ.append({
                "doc_id": doc_id, "seg_index": si, "seg_id": seg_id, "concept_key": key,
                "term_status": status_tv, "variation_categories": "|".join(cats),
                "variation_subtypes": "|".join(subtypes),
                "src_term": src_term, "src_start": src_start, "src_end": src_end,
                "src_discontinuous": src_disc, "src_span_status": status,
                "mt_term": mt_term, "mt_start": "" if mt_start is None else mt_start,
                "mt_end": "" if mt_end is None else mt_end, "mt_span_status": mt_status, "mt_n_matches": mt_n,
                "comment": clean_multiline(r.get("commentaire")),
                "source_file": ann_path.name, "source_row": r["_row"],
                "_raw": r,
            })
            counts[f"src:{status}"] += 1

        doc_occ.sort(key=lambda o: (o["seg_index"], o["src_start"] if o["src_start"] != "" else 10 ** 6,
                                    o["source_row"]))
        per_seg = Counter(o["seg_index"] for o in doc_occ)
        for k, o in enumerate(doc_occ, start=1):
            o["occ_id"] = f"{doc_id}_O{k:04d}"
            r = o.pop("_raw")
            codes = split_multi(r.get("categorie_erreur"))
            sev = split_multi(r.get("niveau_erreur"))
            ids = split_multi(r.get("error_id"))
            if not codes:
                report["no_label"].append(f"{o['occ_id']} ({doc_id} ligne {o['source_row']})")
            if len(sev) != len(codes):
                if (len(sev) == 1 and sev[0] == "NA"
                        and all(c.startswith(("I_", "B1", "B2", "B3", "B4")) for c in codes)):
                    sev = ["NA"] * len(codes)
                    report["severity_broadcast"].append(
                        f"{o['occ_id']} : {r.get('categorie_erreur')} / niveau « {r.get('niveau_erreur')} »")
                else:
                    report["severity_unassigned"].append(
                        f"{o['occ_id']} : {r.get('categorie_erreur')} / niveau « {r.get('niveau_erreur')} »")
                    sev = [""] * len(codes)
            if ids and len(ids) != len(codes):
                report["ls_id_mismatch"].append(o["occ_id"])
                ids = []
            if re.search(r"(?<!#)#(?!#)", str(r.get("categorie_erreur") or "")):
                report["single_hash"].append(f"{o['occ_id']} : {r.get('categorie_erreur')}")
            for j, code in enumerate(codes):
                short = re.match(r"([A-J]\d?)", code).group(1)
                labels.append([o["occ_id"], j + 1, code, short, sev[j], ids[j] if ids else ""])
            occurrences.append(o)
            counts["labels"] += len(codes)

        for i, ((e_norm, _), (f_norm, _)) in enumerate(norm_pairs):
            sid = f"{doc_id}_S{i + 1:04d}"
            segments.append([sid, doc_id, i + 1, e_norm, f_norm, per_seg.get(i, 0)])
            seg_text[sid] = (e_norm, f_norm)
            if pairs[i][0] != e_norm or pairs[i][1] != f_norm:
                counts["segments_whitespace_normalized"] += 1
        ref, url = DOC_META[n]
        documents.append([doc_id, n, src_path.stem, ref, url, len(pairs), len(per_seg), len(doc_occ),
                          len({o["concept_key"] for o in doc_occ}), src_path.name, ann_path.name])

    # positions françaises douteuses, tranchées à la main
    with open(DECISIONS, encoding="utf-8", newline="") as f:
        decisions = {(d["source_file"], int(d["source_row"])): d for d in csv.DictReader(f, delimiter="\t")}
    same_span = Counter((o["seg_id"], o["src_term"].lower(), o["mt_start"], o["mt_end"])
                        for o in occurrences if o["mt_start"] != "")
    applied = set()
    for o in occurrences:
        mt = seg_text[o["seg_id"]][1]
        doubtful = o["mt_start"] != "" and (
            same_span[(o["seg_id"], o["src_term"].lower(), o["mt_start"], o["mt_end"])] > 1
            or len(find_all(mt, o["mt_term"], bounded=True, ignore_case=True)) > 1)
        key = (o["source_file"], o["source_row"])
        d = decisions.get(key)
        if d:
            applied.add(key)
            o["mt_start"] = int(d["mt_start"]) if d["mt_start"] else ""
            o["mt_end"] = int(d["mt_end"]) if d["mt_end"] else ""
            o["mt_span_status"] = d["mt_span_status"]
            if o["mt_start"] != "":
                assert mt[o["mt_start"]:o["mt_end"]].lower() == o["mt_term"].lower(), (o["occ_id"], d)
            where = f"position {o['mt_start']}-{o['mt_end']}" if o["mt_start"] != "" else "sans position"
            report["mt_manual"].append(f"{o['occ_id']} « {o['src_term']} », traduit « {o['mt_term']} », "
                                       f"{d['mt_span_status']}, {where}. {d['justification']}")
        elif doubtful:
            o["mt_start"] = o["mt_end"] = ""
            o["mt_span_status"] = "ambiguous"
            report["mt_doubtful"].append(f"{o['occ_id']} « {o['src_term']} », traduit « {o['mt_term']} »")
        counts[f"mt:{o['mt_span_status']}"] += 1
    assert applied == set(decisions), f"décisions sans occurrence : {set(decisions) - applied}"

    # concepts
    keys = sorted(concept_forms, key=lambda k: (concept_forms[k].most_common(1)[0][0].lower(), k))
    concept_id = {k: f"C{j:03d}" for j, k in enumerate(keys, start=1)}
    occ_by_concept = defaultdict(list)
    for o in occurrences:
        o["concept_id"] = concept_id[o["concept_key"]]
        occ_by_concept[o["concept_key"]].append(o)
    concepts = []
    for k in keys:
        occ = occ_by_concept[k]
        forms = concept_forms[k]
        concepts.append([concept_id[k], forms.most_common(1)[0][0],
                         "|".join(sorted({o["doc_id"] for o in occ})), len(occ),
                         sum(o["term_status"] == "TV" for o in occ), sum(o["term_status"] == "V" for o in occ),
                         "|".join(sorted(f for f in forms if f != forms.most_common(1)[0][0]))])

    # vérifications
    for o in occurrences:
        src, mt = seg_text[o["seg_id"]]
        if o["src_start"] != "":
            span = src[o["src_start"]:o["src_end"]]
            assert o["src_discontinuous"] or span.lower() == o["src_term"].lower()
        if o["mt_start"] != "":
            assert mt[o["mt_start"]:o["mt_end"]].lower() == o["mt_term"].lower()
    assert len({o["occ_id"] for o in occurrences}) == len(occurrences)

    # tables
    write_tsv(DATA / "documents.tsv",
              ["doc_id", "text_number", "file_stem", "reference", "url", "n_segments", "n_annotated_segments",
               "n_occurrences", "n_concepts", "source_file_alignment", "source_file_annotation"], documents)
    write_tsv(DATA / "segments.tsv", ["seg_id", "doc_id", "seg_num", "src_en", "mt_fr", "n_occurrences"],
              segments)
    write_tsv(DATA / "concepts.tsv",
              ["concept_id", "label_en", "doc_ids", "n_occurrences", "n_TV", "n_V", "other_spellings"], concepts)
    occ_cols = ["occ_id", "doc_id", "seg_id", "concept_id", "term_status", "variation_categories",
                "variation_subtypes", "src_term", "src_start", "src_end", "src_discontinuous", "src_span_status",
                "mt_term", "mt_start", "mt_end", "mt_span_status", "mt_n_matches", "comment",
                "source_file", "source_row"]
    write_tsv(DATA / "occurrences.tsv", occ_cols, [[o[c] for c in occ_cols] for o in occurrences])
    label_cols = ["occ_id", "label_num", "code", "code_short", "severity", "ls_annotation_id"]
    write_tsv(DATA / "labels.tsv", label_cols, labels)
    write_jsonl(DATA / "step_term_mt.jsonl")

    # codebook
    typo = parse_typology(TYPOLOGY_MD)
    code_count = Counter(l[3] for l in labels)
    code_full = defaultdict(Counter)
    for l in labels:
        code_full[l[3]][l[2]] += 1
    error_rows = []
    for short in sorted(set(typo) | set(EXTRA_CODES) | set(code_count),
                        key=lambda c: (c[0], int(c[1:]) if c[1:] else 0)):
        fam_label, label, definition = typo.get(short) or EXTRA_CODES[short]
        block_code, block_label = BLOCKS[short[0]]
        error_rows.append([short, "|".join(code_full[short]) if short in code_full else "", short[0], fam_label,
                           block_code, block_label, label, definition, code_count.get(short, 0)])
    write_tsv(CODEBOOK / "error_codes.tsv",
              ["code_short", "code_in_data", "family", "family_label", "block_code", "block_label", "label",
               "definition", "n_labels"], error_rows)
    sub_count = Counter(s for o in occurrences for s in o["variation_subtypes"].split("|") if s)
    var_rows = []
    for cat, cat_label in VARIATION_CATEGORIES.items():
        for s in sorted(x for x in sub_count if x.split()[0] == cat):
            var_rows.append([cat, cat_label, s, VARIATION_SUBTYPE_LABELS.get(s, ""), sub_count[s]])
    write_tsv(CODEBOOK / "variation_types.tsv",
              ["category", "category_label", "subtype_in_data", "typology_label", "n_occurrences"], var_rows)
    sev_count = Counter(l[4] for l in labels)
    write_tsv(CODEBOOK / "severity.tsv", ["severity", "label", "definition", "n_labels"],
              [[v, lab, d, sev_count.get(v, 0)] for v, lab, d in SEVERITY])

    # vue de lecture
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    labels_by_occ = defaultdict(list)
    for l in labels:
        labels_by_occ[l[0]].append(l[2] + (f" ({l[4]})" if l[4] not in ("", "NA") else ""))
    concept_label = {c[0]: c[1] for c in concepts}
    reading = []
    for o in occurrences:
        src, mt = seg_text[o["seg_id"]]
        reading.append([o["occ_id"], o["seg_id"], src, mt, concept_label[o["concept_id"]], o["term_status"],
                        o["variation_subtypes"], o["src_term"], o["mt_term"], " | ".join(labels_by_occ[o["occ_id"]]),
                        o["comment"]])
    add_sheet(wb, "lecture",
              ["occ_id", "seg_id", "phrase_EN", "phrase_TA_FR", "famille", "statut", "variation", "terme_EN",
               "traduction_TA", "etiquettes (gravite)", "commentaire"], reading,
              widths={"phrase_EN": 60, "phrase_TA_FR": 60, "famille": 25, "variation": 25, "terme_EN": 25,
                      "traduction_TA": 25, "etiquettes (gravite)": 35, "commentaire": 40},
              wrap=("phrase_EN", "phrase_TA_FR", "commentaire"))
    for name, path in [("documents", DATA / "documents.tsv"), ("segments", DATA / "segments.tsv"),
                       ("concepts", DATA / "concepts.tsv"), ("occurrences", DATA / "occurrences.tsv"),
                       ("labels", DATA / "labels.tsv"), ("codes_erreur", CODEBOOK / "error_codes.tsv"),
                       ("types_variation", CODEBOOK / "variation_types.tsv"),
                       ("gravite", CODEBOOK / "severity.tsv")]:
        with open(path, encoding="utf-8", newline="") as f:
            rr = list(csv.reader(f, delimiter="\t"))
        add_sheet(wb, name, rr[0], rr[1:],
                  widths={"src_en": 60, "mt_fr": 60, "reference": 60, "definition": 80, "label": 40})
    wb.save(ROOT / "step_term_mt_dataset.xlsx")

    # rapport
    n_occ = len(occurrences)
    lines = ["# Rapport de construction", "",
             "Généré par `scripts/build_dataset.py`. Ne pas modifier à la main.", "",
             "## Comptes", "",
             "| | valeur |", "|---|---:|",
             f"| documents | {len(documents)} |",
             f"| segments (paires de phrases) | {len(segments)} |",
             f"| segments dont les blancs ont été normalisés | {counts['segments_whitespace_normalized']} |",
             f"| segments annotés | {sum(d[6] for d in documents)} |",
             f"| concepts (familles) | {len(concepts)} |",
             f"| occurrences | {n_occ} |",
             f"| occurrences TV / V | {sum(o['term_status'] == 'TV' for o in occurrences)} / "
             f"{sum(o['term_status'] == 'V' for o in occurrences)} |",
             f"| étiquettes | {len(labels)} |", "",
             "## Position du terme anglais (src_span_status)", "", "| statut | occurrences |", "|---|---:|"]
    for s in ["exact", "shifted", "other_sentence", "unique_match", "ambiguous", "not_found"]:
        lines.append(f"| {s} | {counts['src:' + s]} |")
    lines += ["", f"Termes discontinus : {sum(o['src_discontinuous'] == 1 for o in occurrences)}.", "",
              "En-tête C du document bilingue, par texte : " + ", ".join(report["header_C"]) + ".", "",
              "## Position de la traduction (mt_span_status)", "", "| statut | occurrences |", "|---|---:|"]
    for s in ["unique_match", "manual", "ambiguous", "not_found"]:
        lines.append(f"| {s} | {counts['mt:' + s]} |")
    assert sum(v for k, v in counts.items() if k.startswith("mt:")) == len(occurrences)
    sections = [
        ("mt_manual", "Positions françaises tranchées à la main (scripts/decisions_manuelles_traduction.tsv)"),
        ("mt_doubtful", "Positions françaises douteuses non tranchées (passées en ambiguous)"),
        ("segment_source_differs", "Terme retrouvé dans une autre phrase que segment_source"),
        ("no_label", "Occurrences sans étiquette (categorie_erreur vide)"),
        ("severity_broadcast", "Gravité unique « NA » étendue à toutes les étiquettes (I_non_erreur, B1 à B4)"),
        ("severity_unassigned", "Gravité non attribuée (nombre de gravités différent du nombre d'étiquettes)"),
        ("single_hash", "Séparateur « # » au lieu de « ## »"),
        ("ls_id_mismatch", "Identifiants Label Studio en nombre différent des étiquettes"),
    ]
    for key, title in sections:
        lines += ["", f"## {title} ({len(report[key])})", ""]
        lines += [f"- {x}" for x in report[key]] or ["Aucune."]
    (ROOT / "build_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
