*Document de synthèse — Variation terminologique et TA*

**Synthèse du protocole d’annotation des erreurs terminologiques dans la sortie de TA**

[**1\. Corpus et système de TA	1**](#1.-corpus-et-système-de-ta)

[**2\. Protocole d’annotation	2**](#2.-protocole-d’annotation)

[2.1. Typologie d’erreurs	2](#2.1.-typologie-d’erreurs)

[2.2. La distinction entre les étiquettes B1–B4 et B5–B7	4](#2.2.-la-distinction-entre-les-étiquettes-b1–b4-et-b5–b7)

[2.3. Annotation sur Label Studio	4](#2.3.-annotation-sur-label-studio)

[2.4. Processus en trois étapes	5](#2.4.-processus-en-trois-étapes)

[**3\. Pipeline d’extraction	5**](#3.-pipeline-d’extraction)

[**4\. Résultats clés	6**](#4.-résultats-clés)

[4.1. Vue d’ensemble	6](#4.1.-vue-d’ensemble)

[4.2. Du nombre d’occurrences au nombre d’étiquettes	7](#4.2.-du-nombre-d’occurrences-au-nombre-d’étiquettes)

[4.3. Distribution des étiquettes par macro-catégorie	8](#4.3.-distribution-des-étiquettes-par-macro-catégorie)

[4.4. Variation correcte vs variation erronée	8](#4.4.-variation-correcte-vs-variation-erronée)

[4.5. D’où vient la variation observée en sortie ?	9](#4.5.-d’où-vient-la-variation-observée-en-sortie-?)

[4.6. Chaînes terminologiques et progression discursive	9](#4.6.-chaînes-terminologiques-et-progression-discursive)

[Forearc basin (Texte 8\) : instabilité très marquée dans les propositions du système	10](#forearc-basin-\(texte-8\)-:-instabilité-marquée-dans-les-propositions-du-système)

[Slow slip (Texte 1\) : terme de base stable, variantes instables	11](#slow-slip-\(texte-1\)-:-terme-de-base-stable,-variantes-instables)

[Mantle wedge (Texte 3\) : décrochages intermittents	13](#mantle-wedge-\(texte-3\)-:-décrochages-intermittents)

[Subduction interface (Texte 7\) : terme de base stable, erreur reproduite sur une variante	14](#subduction-interface-\(texte-7\) :-terme-de-base-stable,-erreur-reproduite-sur-une-variante)

[Low-frequency earthquakes (Texte 1\) : fluctuation de registre	15](#low-frequency-earthquakes-\(texte-1\)-:-fluctuation-de-registre)

[**5\. À retenir	16**](#5.-à-retenir)

## **1\. Corpus et système de TA** {#1.-corpus-et-système-de-ta}

Le corpus est composé de dix articles de recherche en anglais dans le domaine des Sciences de la Terre et des Planètes (STEP), soit environ 117 750 mots. Les articles proviennent de sept revues à comité de lecture et couvrent plusieurs sous-domaines (tectonique, sismologie, pétrologie, géochimie, sédimentologie, géophysique, géologie structurale).

Les dix articles ont été traduits intégralement de l’anglais vers le français par le système de TA développé dans le cadre du projet, entraîné sur des résumés d’articles scientifiques en STEP. L’analyse porte exclusivement sur la traduction des termes de base (TV) et de leurs variantes (V) identifiés dans une étude antérieure (Cornejo Cárcamo, Kübler & Mestivier, 2025), et non sur la qualité globale des sorties.

Le tableau ci-dessous présente la distribution des occurrences annotées par texte.

| Texte | Total | TV | V | Familles |
| :---: | :---: | :---: | :---: | :---: |
| 1 | 502 | 253 | 249 | 25 |
| 2 | 205 | 119 | 86 | 13 |
| 3 | 162 | 64 | 98 | 21 |
| 4 | 418 | 200 | 218 | 57 |
| 5 | 615 | 281 | 334 | 59 |
| 6 | 286 | 75 | 211 | 24 |
| 7 | 325 | 171 | 154 | 17 |
| 8 | 283 | 153 | 130 | 15 |
| 9 | 293 | 131 | 162 | 30 |
| 10 | 284 | 54 | 230 | 10 |
| **Total** | **3 373** | **1 501** | **1 872** | **271** |

   
*Tableau 1\. Distribution des annotations par texte.*

## **2\. Protocole d’annotation** {#2.-protocole-d’annotation}

### **2.1. Typologie d’erreurs** {#2.1.-typologie-d’erreurs}

L’annotation des erreurs de traduction repose sur une typologie spécifiquement développée pour le projet, inspirée de la grille MeLLANGE (Kübler, 2008), de la typologie de Kübler, Mestivier et Pecman (2022) et des travaux de Cabezas García et León Araúz (2023). La typologie distingue quatre macro-catégories d’erreurs, complétées par une catégorie d’absence d’erreur et une catégorie permettant d’annoter la cohérence (ou incohérence) des termes traduits tout au long du texte.

| Macro-catégorie | Code | Sous-catégorie |
| ----- | :---: | ----- |
| **A. Sélection incorrecte d’équivalent terminologique** | **A1** | Terme traduit par un autre terme du domaine (inexact) |
|  | **A2** | Terme traduit par une construction de langue générale (paraphrase) |
|  | **A3** | Terme traduit par une création (littérale) du système |
|  | **A4** | Non-traduction d’un terme qui devrait être traduit |
|  | **A5** | Traduction d’un terme qui ne devrait pas être traduit |
|  | **A6** | Choix lexical incorrect d’un (ou de plusieurs) constituant(s) d’un terme |
|  | **A7** | Terme traduit par un mot de langue générale |
| **B. (In)cohérence terminologique dans un texte** | **B1** | Différentes traductions pour un même terme de base |
|  | **B2** | Différentes traductions pour une même variante terminologique |
|  | **B3** | Terme de base et variante traduits de la même manière |
|  | **B4** | Différentes variantes traduites de la même manière |
|  | **B5** | Terme de base traduit incorrectement et incohérent par rapport aux autres traductions au sein du même texte |
|  | **B6** | Variante traduite incorrectement et incohérente par rapport aux autres traductions au sein du même texte |
|  | **B7** | Terme de base et variante traduits incorrectement de la même manière |
| **C. Erreurs liées aux constituants (analyse syntaxique) des termes complexes ou des GNC** | **C1** | Identification erronée de la tête du terme |
|  | **C2** | Modifieur rattaché au mauvais constituant |
|  | **C3** | Ordre erroné des constituants |
| **D. Erreurs liées aux relations sémantiques** | **D1** | Restitution erronée des liens sémantiques entre constituants |
|  | **D2** | Factorisation non détectée (ou partiellement) d’un constituant |
| **E. Erreurs de transposition** | **E1** | Absence d’explicitation nécessaire (non-adaptation de la structure synthétique vers la structure analytique) |
|  | **E2** | Calque erroné |
| **F. Erreurs grammaticales ou phraséologiques liées au contexte** | **F1** | Problème de détermination, d’erreur en nombre ou en genre |
|  | **F2** | Absence ou erreur de préposition |
|  | **F3** | Collocation ou phraséologie erronée pour le domaine |
|  | **F4** | Erreur d’orthographe |
| **G. Altération du contenu** | **G1** | Ajout injustifié d’une unité lexicale ou d’un syntagme |
|  | **G2** | Omission d’un constituant ou de plusieurs constituants |
|  | **G3** | Traduction inintelligible ou hallucination |
| **H. Problèmes d’expression en langue cible** | **H1** | Inadaptation des poids des constituants (ponctuation, etc.) |
|  | **H2** | Style/registre inapproprié pour le texte cible |
| **I. Absence d’erreur** | **I** | Aucune erreur de traduction concernant le terme/la variante |

   
*Tableau 2\. Typologie complète des erreurs terminologiques.*

Chaque erreur est accompagnée d’un score de gravité sur une échelle de 0 à 3 (0 \= neutre, 1 \= mineur, 2 \= majeur, 3 \= critique). Les catégories B ne portent pas de score individuel, l’(in)cohérence n’étant évaluable qu’à l’échelle du document.

### **2.2. La distinction entre les étiquettes B1–B4 et B5–B7** {#2.2.-la-distinction-entre-les-étiquettes-b1–b4-et-b5–b7}

Les catégories B occupent une place particulière dans la typologie : elles permettent d’annoter l’(in)cohérence des choix terminologiques du système au fil du document. Ce phénomène n’apparaît pas dans une évaluation phrase par phrase.

**B1 à B4 (variation correcte) :** Le système produit des traductions qui varient d’une occurrence à l’autre, mais chaque traduction reste correcte après vérification en corpus et dans les bases de données terminologiques (ARTES, Termium Plus, IATE, UNTERM). Ces catégories documentent l’utilisation par le système de *Legitimate Interlingual Variants* (Haque et al., 2019\) tout en signalant un écart en lien avec la cohérence terminologique attendue.

**B5 à B7 (variation erronée) :** La variation s’accompagne d’erreurs. Autrement dit, le système produit des traductions différentes et incorrectes d’un même terme tout au long du texte. Ces catégories cumulent l’erreur terminologique et l’instabilité, ce qui indique un dysfonctionnement dans la restitution des occurrences des formes qui reviennent à plusieurs reprises dans le texte.

Les étiquettes B ne sont jamais attribuées seules. Elles accompagnent toujours une étiquette de nature (A, C–H) ou d’absence d’erreur (I). Une occurrence peut ainsi porter plusieurs étiquettes, séparées par le délimiteur « \#\# » dans le fichier final.

### **2.3. Annotation sur Label Studio** {#2.3.-annotation-sur-label-studio}

L’annotation a été réalisée sur Label Studio, à l’aide d’une interface configurée par un code XML organisé en sept blocs de taxonomies. L’extrait suivant montre la structure du bloc *Lexicales et terminologiques*, qui regroupe les étiquettes A (orange), B (jaune) et les scores de gravité pour ce bloc :

\<Header value="Lexicales et terminologiques"/\>  
\<Taxonomy name="lexi-termino" toName="text" labeling="true"\>  
	\<Choice value="A1\_term\_inexact" color="\#e6a21b"/\>  
	\<Choice value="A3\_creation\_litt" color="\#e6a21b"/\>  
	\<Choice value="A6\_err\_choixlexical" color="\#e6a21b"/\>  
	...  
	\<Choice value="B1\_diff\_trads\_terme" color="\#fede4d"/\>  
	\<Choice value="B5\_term\_incorrect\_incoherent" color="\#fede4d"/\>  
	...  
	\<Choice value="0" color="\#d6d6d6"/\>  
	\<Choice value="3" color="\#d6d6d6"/\>  
\</Taxonomy\>  
L’attribut labeling="true" active le mode d’annotation par sélection de texte. Ainsi, l’annotateur sélectionne un segment, puis sélectionne une ou plusieurs étiquettes pour les attribuer. Le texte bilingue (segments anglais et français alternés) est contenu dans un champ unique, ce qui permet de sélectionner indifféremment des segments dans le texte source ou dans la traduction.

### **2.4. Processus en trois étapes** {#2.4.-processus-en-trois-étapes}

L’annotation a été réalisée par deux annotateurs travaillant de manière concertée. En effet, chaque erreur a fait l’objet d’un échange jusqu’à accord sur l’annotation à retenir, et les cas difficiles ont été discutés avec l’équipe du projet, lors des réunions et sur des outils collaboratifs en ligne. L’annotation suit un processus en trois temps pour chaque terme de base ou variante :

**Étape 1\. Annotation du terme source.** L’annotateur repère le terme dans le texte anglais, sélectionne le segment correspondant et attribue l’étiquette TV (terme de base) ou V (variante) via le bloc *English annotation*. Cette annotation crée un objet parent identifié par un identifiant unique (ann\_id).

**Étape 2\. Annotation de l’erreur.** L’annotateur repère la traduction du terme dans la sortie de TA (texte français), sélectionne le segment correspondant et attribue les étiquettes d’erreur pertinentes parmi les sept blocs disponibles, accompagnées du score de gravité pour chaque erreur. Si la traduction est correcte, seule l’étiquette I\_non\_erreur est attribuée (éventuellement accompagnée d’une étiquette B si un phénomène de variation est observé dans la sortie).

**Étape 3\. Regroupement par glisser-déposer.** L’annotateur relie l’annotation d’erreur à l’annotation du terme source en effectuant un glisser-déposer de l’erreur sur l’annotation TV ou V (dans l’onglet *Regions*). Cette opération crée un lien parent-enfant : le champ parentID de l’annotation d’erreur pointe vers l’ann\_id du terme source. Ce mécanisme permet d’associer chaque erreur de manière directe à l’unité terminologique qu’elle concerne.

Lorsque plusieurs étiquettes d’erreur provenant de blocs différents doivent être attribuées à une même occurrence (par exemple A6 et F2), l’annotateur crée une annotation par bloc et regroupe les deux annotations sous le même parent. La validation de chaque annotation implique une vérification en corpus (corpus Géosciences, environ 73 millions de mots en anglais et 192 millions en français), dans les bases de données terminologiques (Termium Plus, IATE, UNTERM) et dans Google Scholar.

## **3\. Pipeline d’extraction** {#3.-pipeline-d’extraction}

Les annotations exportées depuis Label Studio au format JSON sont traitées par un script R (bibliothèques jsonlite, dplyr, readxl, openxlsx). Le pipeline procède en trois étapes principales.

**Extraction des annotations :** chaque annotation du JSON est convertie en une ligne d’un tableau comprenant l’identifiant (ann\_id), l’identifiant du parent (parent\_id), la taxonomie sélectionnée, le texte annoté, les positions de début et de fin et le nom du bloc source.

**Séparation en trois ensembles**, en exploitant la structure parent-enfant créée par le regroupement :

\# Termes racines : étiquettes TV ou V sans parentID  
termes\_racines \<- all\_anns %\>%  
  filter(taxonomy %in% c("TV", "V"), is.na(parent\_id))  
   
\# Enfants composés : constituants disjoints d’un terme complexe  
termes\_enfants \<- all\_anns %\>%  
  filter(taxonomy %in% c("TV", "V"), \!is.na(parent\_id))  
   
\# Erreurs : annotations rattachées à un terme parent  
erreurs \<- all\_anns %\>%  
  filter(\!(taxonomy %in% c("TV", "V")), \!is.na(parent\_id))  
**Fusion et alignement :** les erreurs rattachées à un même terme sont fusionnées en une seule ligne et les catégories sont concaténées par le délimiteur « \#\# ». Chaque terme est aligné avec le segment correspondant à partir de sa position dans le texte source, ce qui produit les colonnes segment\_source et segment\_traduction. Le tableau final est ensuite vérifié manuellement pour corriger les erreurs d’extraction et valider les annotations.

## **4\. Résultats clés** {#4.-résultats-clés}

### **4.1. Vue d’ensemble** {#4.1.-vue-d’ensemble}

Sur les 3 373 occurrences annotées, 2 177 (64,5 %) ne présentent aucune erreur terminologique et 1 196 (35,5 %) portent au moins une étiquette d’erreur. Les termes de base présentent un taux d’erreur de 37,9 %, les variantes un taux de 33,5 %. Cette relation n’est toutefois pas uniforme puisqu’elle varie d’un texte à l’autre.

![][image1]

*Figure 1\. Taux d’erreur des termes de base (TV) et des variantes (V) par texte.*

Nous identifions ainsi trois profils :

●  	Dans les textes 1, 2, 6 et 7, les variantes présentent un taux d’erreur supérieur à celui des termes de base.

●  	Dans les textes 8, 9 et 10, c’est l’inverse : les termes de base, souvent des termes complexes (*forearc basin*, *subduction plate interface*, *fault gouge*), concentrent les erreurs, tandis que les variantes sont mieux gérées.

●  	Les textes 3, 4 et 5 affichent des écarts plus modérés entre les deux types d’unités.

La structure complexe des termes et leur fréquence probable dans les données d’entraînement semblent jouer un rôle au moins aussi important que le statut TV/V. À cela s'ajoute l’asymétrie entre l’anglais et le français : l'anglais scientifique forme des termes complexes par juxtaposition, que le français doit restructurer, et l’équivalent français de certains termes très spécialisés n’est pas toujours stabilisé, ce qui peut contribuer à l’instabilité observée sur les termes de base complexes.

\[À TERMINER\]

### **4.2. Du nombre d’occurrences au nombre d’étiquettes** {#4.2.-du-nombre-d’occurrences-au-nombre-d’étiquettes}

Les 1 196 occurrences erronées ne portent pas toutes une seule étiquette. Nous avons conçu la typologie pour permettre l’attribution de plusieurs étiquettes à une même occurrence lorsqu’une erreur cumule plusieurs phénomènes. Par exemple, un choix lexical incorrect A6, accompagné d’une incohérence terminologique B5, et d’une erreur grammaticale F1. Dans le fichier d’annotation, ces annotations multiples sont séparées par le délimiteur « \#\# » et représentées comme suit : A6\_err\_choixlexical \#\# B5\_term\_incorrect\_incoherent.

La distribution du nombre d’étiquettes par occurrence erronée est la suivante :

| Nombre d’étiquettes d’erreur | Occurrences |
| :---- | :---: |
| 1 étiquette | 598 |
| 2 étiquettes | 527 |
| 3 étiquettes | 63 |
| 4 étiquettes | 8 |

   
*Tableau 3\. Distribution du nombre d’étiquettes d’erreur par occurrence.*

La moitié des occurrences erronées (598 sur 1 196, soit 50 %) portent plus d’une étiquette d’erreur. Cette propriété de la typologie reflète la nature complexe et souvent multidimensionnelle des erreurs terminologiques produites par le système de TA.

Au total, les 1 196 occurrences erronées génèrent **1 873 étiquettes d’erreur** distinctes. Nous utilisons cette unité (l’étiquette individuelle), qui est utilisée pour l’analyse par macro-catégorie présentée ci-dessous, car elle permet de présenter chacun des phénomènes annotés sans en masquer un derrière l’autre.

### **4.3. Distribution des étiquettes par macro-catégorie** {#4.3.-distribution-des-étiquettes-par-macro-catégorie}

L’analyse des 1 873 étiquettes d’erreur, regroupées par macro-catégorie, révèle la prédominance des catégories B (incohérence terminologique).

![][image2]

*Figure 2\. Répartition des étiquettes d’erreur par macro-catégorie (N \= 1 873).*

Les catégories B représentent 44,3 % des étiquettes d’erreur, ce qui indique que l’(in)cohérence terminologique est la difficulté la plus récurrente dans les sorties de TA analysées. Ce phénomène est souvent invisible lorsqu’on s’intéresse à une analyse phrase par phrase et ne devient évident que lorsqu’on effectue une analyse au niveau du document. Par ailleurs, l’(in)cohérence terminologique ne remplace pas les autres types d’erreurs, mais elle s’y superpose. En effet, la quasi-totalité des étiquettes B accompagnent une autre étiquette (A, C–H) qui décrit la nature de l’erreur, tandis que B en signale l’instabilité au fil du document.

### **4.4. Variation correcte vs variation erronée** {#4.4.-variation-correcte-vs-variation-erronée}

Sur les 830 étiquettes B, 292 (35,2 %) relèvent une variation correcte (B1–B4) et 538 (64,8 %) une variation erronée (B5–B7). Le ratio varie selon les textes.

![][image3]

*Figure 3\. Variation correcte (B1–B4) vs variation erronée (B5–B7) par texte.*

Le texte 2 est une exception puisque toutes les étiquettes B sont des B1–B4, c’est-à-dire de la variation « correcte ». À l’opposé, le texte 8 affiche un ratio B5–B7 / Total de 85,8 %, ce qui suggère que la majorité de la variation observée affecte des formes erronées et incohérentes au sein du texte. Les textes 3 (80 %) et 5 (74,1 %) présentent des profils similaires d’instabilité erronée.

### **4.5. D’où vient la variation observée en sortie ?** {#4.5.-d’où-vient-la-variation-observée-en-sortie-?}

La structure des étiquettes B permet de déterminer si la variation observée dans la sortie provient du texte source ou si elle est introduite par le système. Les étiquettes B1 et B2 désignent des cas où une même forme anglaise, strictement identique d’une occurrence à l’autre, reçoit plusieurs traductions : cette variation ne provient donc pas de la source (182 occurrences). Les étiquettes B3 et B4 désignent le cas inverse, c’est-à-dire que des formes anglaises distinctes reçoivent une traduction unique, et la variation présente dans la source est « effacée » (103 occurrences).

Sur les 376 formes anglaises identiques apparaissant au moins deux fois dans un même texte, 197 (soit 52,4 %) reçoivent au moins deux traductions distinctes. Ainsi, pour la moitié des formes sources répétées, le système ne reproduit pas la même traduction. Par ailleurs, 13 de ces 197 formes varient sans aucune occurrence erronée. À l’échelle des familles, 10 familles qui comportent plusieurs formes anglaises distinctes sont rendues par une seule traduction française. Par exemple, *Global Navigation Satellite System* (Texte 1), dont les 25 occurrences, qui alternent dans la source entre la forme développée et le sigle, sont toutes rendues par *GNSS*.

Alors, le système varie là où la source est stable, et uniformise là où la source varie.

### **4.6. Chaînes terminologiques et progression discursive** {#4.6.-chaînes-terminologiques-et-progression-discursive}

Au-delà des chiffres globaux, l’analyse des chaînes terminologiques au fil des textes révèle des dynamiques assez intéressantes. Les figures qui suivent reconstituent, pour quelques familles terminologiques étudiées, la séquence ordonnée des occurrences du terme de base (TV) et de ses variantes (V) dans le flux discursif. Chaque symbole représente un groupe d’occurrences consécutives recevant la même traduction ; sa couleur indique le statut observé ; le marqueur ×N signale le nombre de répétitions consécutives ; le pourcentage sous chaque symbole indique la position de la première occurrence du groupe dans le texte. L’étiquette au-dessus de chaque symbole reproduit la traduction produite par le système et, dans les frises de variantes, la forme anglaise source est rappelée sous le symbole.

### ***Forearc basin*** **(Texte 8\) : instabilité marquée dans les propositions du système** {#forearc-basin-(texte-8)-:-instabilité-marquée-dans-les-propositions-du-système}

**![][image4]**

*Figure 4\. Chaîne terminologique de forearc basin (Texte 8). Frise du haut : occurrences du terme de base. Frise du bas : occurrences des variantes.*

Le cas de *forearc basin* dans le Texte 8 illustre une instabilité très marquée parmi nos annotations. En effet, le terme de base a été identifié 36 fois sur l’ensemble de l’article, mais le système produit 20 traductions distinctes. Parmi ces traductions, une seule occurrence correspond à l’une des formes attestées en corpus (*bassins de l’avant-arc*, à 5 % du texte). La frise du haut révèle un défilement quasi continu de traductions différentes, presque toutes classées comme hallucinations (rouge) ou erreurs d’autres erreurs (orange) : *bassin de marge active*, *bassin de forearc*, *bassin de la zone de subduction*, *bassin préextensionnel*, *bassin de la zone de prisme d’accrétion*, *bassins de la marge sud-américaine*. À aucun moment le système ne converge vers une forme stable, même incorrecte. La frise du bas montre que les variantes par réduction (*basin*, *basins*) sont traitées de manière homogène. Nous identifions trois traductions distinctes pour 40 occurrences, dont une série de 36 occurrences consécutives identiques. Le système échoue donc sur la combinaison du modifieur *forearc* avec la tête *basin*, mais traite correctement la tête seule.

### ***Slow slip*** **(Texte 1\) : terme de base stable, variantes instables** {#slow-slip-(texte-1)-:-terme-de-base-stable,-variantes-instables}

**![][image5]**

*Figure 5\. Chaîne terminologique de slow slip (Texte 1). Frise du haut : occurrences du terme de base. Frise du bas : occurrences des variantes.*

Le cas de *slow slip* dans le Texte 1 présente un profil opposé. Le terme de base est très majoritairement traduit par *glissement lent* (130 occurrences sur 139, avec des séries atteignant 53 occurrences consécutives identiques), une traduction correcte et stable dans l’ensemble du texte. Quelques décrochages ponctuels apparaissent (trois occurrences hallucinées : *Déplacement lent*, *SSE*). La frise du bas, en revanche, montre une dynamique différente. En effet, les variantes (*fault creep*, *aseismic slip*, *slow fault slip*, notamment) reçoivent un éventail de 16 traductions distinctes :

●  	*glissement aseismique* (erreur d’orthographe : la forme correcte est *asismique*),

●  	*creep de faille* (création du système, non-traduction d’un constituant),

●  	*glissement de faille* (terme inexact : on parle de fluage de faille ou fluage asismique pour *fault creep*),

●  	ou encore *glissement lent* (uniformisation, B3, qui efface la distinction voulue par l’auteur entre le terme de base et la variante).

Ce cas illustre le profil le plus représenté dans le corpus puisque le système gère correctement le terme de base, mais aplatit la variation.

### ***Mantle wedge*** **(Texte 3\) : décrochages intermittents** {#mantle-wedge-(texte-3)-:-décrochages-intermittents}

**![][image6]**

*Figure 6\. Chaîne terminologique de mantle wedge (Texte 3).*

Le cas de *mantle wedge* dans le Texte 3 montre un troisième profil. Le système traduit majoritairement correctement le terme par *coin du manteau* (vert), mais produit des hallucinations ponctuelles telles que *Coupe de manteau*, *ride de manteau*, *panneau de manteau*. Ces décrochages se produisent en début, en milieu et en fin de texte. Le système peut donc « décrocher » d’une traduction plutôt stable. De plus, ontrairement à *forearc basin*, le système dispose ici de la traduction correcte (coin du manteau) et la produit majoritairement : le problème n'est donc pas l'absence d'équivalent, mais le fait qu'il ne la maintient pas de façon systématique.

### ***Subduction interface*** **(Texte 7) : terme de base stable, erreur reproduite sur une variante** {#subduction-interface-(texte-7) :-terme-de-base-stable,-erreur-reproduite-sur-une-variante}

**![][image7]**

*Figure 7\. Chaîne terminologique de subduction interface (Texte 7). Frise du haut : occurrences du terme de base. Frise du bas : occurrences des variantes.*

Le cas de *subduction interface* dans le Texte 7 combine deux comportements opposés. Le terme de base est traduit de manière stable puisque les 53 occurrences de cette unité reçoivent toutes la traduction « interface de subduction ». En revanche, la variante lexicale *seismogenic zone* fait l’objet d’une erreur lexicale sur 11 de ses 14 occurrences (*zone sismique*) contre une seule occurrence correcte (*zone sismogène*). Il ne s’agit pas d’une instabilité, mais d’un biais lexical stable : le système reproduit la même erreur à chaque occurrence. La distinction est importante pour la post-édition. En effet, une erreur reproduite à plusieurs reprises se corrige par un remplacement global, une erreur instable exige une vérification occurrence par occurrence.

### ***Low-frequency earthquakes*** **(Texte 1\) : fluctuation de registre** {#low-frequency-earthquakes-(texte-1)-:-fluctuation-de-registre}

**![][image8]**

*Figure 8\. Chaîne terminologique de low-frequency earthquakes (Texte 1).*

Le cas des *low-frequency earthquakes* (LFE) dans le Texte 1 illustre un phénomène distinct des quatre précédents. En effet, le système alterne, au sein du même article, entre deux traductions valides du constituant *earthquake* : « tremblement de terre » (registre courant) et « séisme » (registre scientifique). La première occurrence est rendue avec le registre courant (tremblements de terre à basse fréquence), puis le système adopte le registre spécialisé (séismes de basse fréquence, séismes à basse fréquence), avant de reprendre le registre courant à plusieurs reprises. Le système ne fait pas un choix terminologique stable. Par ailleurs, les sigles *LFEs* (au pluriel anglais) sont calqués en français (la marque du pluriel anglais est conservée dans la sortie), alors que les sigles français sont invariables. Ce cas pose une difficulté particulière, car cette fluctuation de registre affecte le constituant du terme qui a un équivalent employé régulièrement dans la langue générale et qui est probablement surreprésenté dans les données d’entraînement.

## **5\. À retenir** {#5.-à-retenir}

●  	L’(in)cohérence terminologique (catégories B, 44,3 % des étiquettes d’erreur) est le phénomène qui est le plus présent dans les sorties du système de TA. Ce phénomène ne devient évident qu’au niveau du document.

●  	La difficulté de traduction dépend moins du statut TV/V que de la complexité structurelle du terme, de sa fréquence dans les données d’entraînement et des caractéristiques du texte. Les termes de base à plusieurs constituants sont plus difficiles à restituer que les variantes par réduction.

●  	La variation observée en sortie ne reflète pas toujours la variation du texte source : le système varie là où la source est constante (B1, B2, B5–B7) et uniformise là où la source varie (B3, B4, familles entières comme *GNSS*).

●  	Les hallucinations terminologiques (G3, 168 étiquettes) sont combinées avec les étiquettes d’incohérence (B5 \#\# G3, 113 occurrences). En effet, le système n’hallucine pas seulement, il hallucine différemment à chaque occurrence d’un même terme.

●  	Le phénomène d’uniformisation (B3, B4, 110 étiquettes) efface des distinctions terminologiques introduites en langue source (probablement dû au manque d’équivalents en français par rapport à l’anglais).

●  	Nous identifions cinq profils de dysfonctionnement qui caractérisent le comportement du système face à la variation : stabilité du terme de base / instabilité des variantes ; instabilité avec hallucination à plusieurs reprises ; décrochages intermittents ; erreur reproduite sur une variante spécifique ; fluctuation de registre.

voir Synthese_protocoledetravail.docx.pdf pour les image:
[image1] 
[image2] 
[image3] 
[image4] 
[image5] 
[image6] 
[image7]
[image8]