# TP 8 — Appliquer des techniques XAI : compte rendu

Sorties brutes de toutes les étapes : `reports/tp8_sorties.txt`. Graphiques : `reports/*.png`.

> Prérequis recréé : `models/model.pkl` n'existait pas, il a été recréé par `src/train_foret.py`
> (forêt 300 arbres, profondeur 12, random_state 42). On obtient F1 0,8636, précision 0,8769 et rappel 0,8507,
> les mêmes valeurs que le TP 3. Fichier `reports/metrics.json` écrit.

## Points de contrôle (partie A) : tous conformes au cours

| Étape | Attendu | Obtenu |
|---|---|---|
| 1 P(fraude) Mme Benali | 0,8899 | 0,8899 ✔ |
| 1 permutation montant / freq / anc. / nuit | 0,591 / 0,265 / 0,263 / 0,193 | identique ✔ |
| 2 PDP montant / ancienneté | 0,004→0,447 / 0,033→0,239 | identique ✔ |
| 3 SHAP base + nuit + montant + anc. + freq | 0,1153 +0,3677 +0,3555 +0,0798 −0,0284 = 0,8899 | identique ✔ |
| 4 SHAP global montant | 0,1155 | 0,1155 ✔ |
| 5 LIME (10 lignes) | tableau du cours | identique ✔ |
| 6 contrefactuels | 0,098 / ≤530 MAD / ≥92 mois | identique ✔ |
| 7 fuite | F1 0,9323, statut_enquete 0,754 | identique ✔ |
| 8 logistique log / arbre prof. 3 | 0,8593 / 0,5737, feuille 13, P 0,983 | identique ✔ |
| 9 EBM | F1 0,8538, P 0,984 | F1 0,8538, P 0,984 ✔ (scores 5,68 / 4,36 / −7,71 : écart d'arrondi de 0,01 lié à la version d'interpret) |
| 9 monotonie / substitut | 0,8390 → 0,8527 ; 92,1 % / 56,9 % | identique ✔ |
| 10 Fairlearn | FPR A 1,08 % / B 2,13 % | identique ✔ |

## Phrase destinée à Mme Benali (étape 3)

> « Votre paiement de 1 800 MAD a été mis en attente surtout parce qu'il a été fait **la nuit** et que son
> **montant est élevé** par rapport à vos habitudes ; il sera débloqué après une simple vérification. »

**Contrefactuel proposé** : « Le même paiement effectué **de jour** n'aurait pas été bloqué » (P passe de 0,89 à 0,098).
Autre option : fractionner en paiements de **530 MAD au plus** (P = 0,415).

## Stabilité de LIME (étape 5)

| Voisinage | montant | nuit | ancienneté | freq_24h |
|---|---|---|---|---|
| 500 voisins, 5 graines | +0,384 … +0,499 | +0,189 … +0,245 | **−0,007 … +0,060 (change de signe)** | −0,035 … −0,018 |
| 2 000 voisins, 5 graines | +0,429 … +0,483 | +0,180 … +0,236 | +0,020 … +0,034 | **−0,037 … +0,012 (change de signe)** |

## Équité par groupe (étape 10)

| groupe | taux d'alerte | fausses alertes | rappel | taux réel de fraude |
|---|---|---|---|---|
| A | 7,83 % | 1,08 % | 84,62 % | 8,07 % |
| B | 15,06 % | 2,13 % | 85,51 % | 15,51 % |
| écart | 7,23 pts | 1,05 pt | 0,89 pt | |

## Partie B

**Étape 13, H2O.** Sous Windows, H2O ne dispose pas de XGBoost (« AutoML: XGBoost is not available; skipping it. »,
comme au TP 6). Le script explique donc le meilleur **GBM** de la recherche (`GBM_1_AutoML_2_...`), qui est
lui aussi à base d'arbres et fournit des contributions SHAP exactes.

| variable | scaled_importance |
|---|---|
| montant | 1,000 |
| freq_24h | 0,399 |
| anciennete | 0,340 |
| nuit | 0,279 |

Mme Benali (log-cote) : montant +4,407, nuit +3,648, ancienneté +1,327, freq_24h −0,128, BiasTerm −5,846.
Vérification : −5,846 + 4,407 + 1,327 − 0,128 + 3,648 = 3,408, et 1/(1+e^−3,408) = **0,968**, ce qui correspond à la P(fraude) renvoyée par H2O.
Graphique : `reports/h2o_shap.png`.

**Étape 14, Prefect** (serveur sur http://127.0.0.1:4200) :
- modèle du TP 3 : `montant 0.586, freq_24h 0.283, anciennete 0.264, nuit 0.194`, puis « explications plausibles :
  montant en tête (44 %) ». Flow `Completed` (vert).
- modèle avec fuite : `statut_enquete 0.754, ...`, puis `ValueError: variables non autorisees : ['statut_enquete']`.
  Flow `Failed` (rouge).

**Étape 12, Orange** (Orange 3.40 + add-on Explain 0.6.11). Workflow : File (`transactions.csv`, fraude en cible,
nuit catégorielle) → Random Forest (100 arbres) → Explain Prediction avec `data/benali.csv`. Contrôle par script avec
le même moteur que le widget (`src/orange_explain.py`, lancé avec le Python d'Orange) :

| | attendu | obtenu |
|---|---|---|
| P(fraude) | 0,91 | 0,92 |
| base | 0,11 | 0,09 |
| montant | +0,38 | +0,39 |
| nuit (=0 / =1) | +0,18 / +0,17 | +0,18 / +0,19 |
| ancienneté / freq_24h | | +0,08 / −0,02 |

Les petits écarts viennent de la graine de la forêt et de l'échantillon de fond tiré par le widget (explication approchée).
Le diagnostic est identique : **montant et nuit**.

## Étape 15 : synthèse, même dossier, cinq outils

| Outil | P Mme Benali | 2 causes principales | Forme | Exacte / approchée | Code |
|---|---|---|---|---|---|
| Forêt + SHAP (Python) | 0,890 | nuit +0,37, montant +0,36 | probabilité (additive) | exacte (TreeExplainer) | Python, ~10 lignes |
| Forêt + LIME (Python) | 0,890 | montant +0,45, nuit +0,21 | règles + poids locaux | approchée, instable | Python, ~15 lignes |
| EBM (InterpretML) | 0,984 | montant +5,68, nuit +4,36 | log-cote (additive) | exacte (le modèle *est* l'explication) | Python, ~5 lignes |
| Orange, Explain | 0,91 | montant +0,38, nuit +0,36 (0,18 + 0,17) | probabilité (SHAP) | approchée (échantillon de fond) | aucun code |
| H2O GBM (XGBoost absent sous Windows) | 0,968 | montant +4,41, nuit +3,65 | log-cote (TreeSHAP) | exacte | Python, plateforme |

## Réponses aux questions

**1. Phrase et contrefactuel.** La phrase et le contrefactuel sont donnés plus haut. On ne dit pas « ayez 92 mois d'ancienneté »
parce que la cliente ne peut pas agir sur ce levier : il faudrait attendre plus de 5 ans. En plus, la phrase sonne comme
un reproche sur une caractéristique personnelle, et 92 mois est seulement le seuil de bascule du modèle, pas une règle
métier défendable. Un bon contrefactuel doit être réaliste, actionnable et proche de la situation réelle. Payer de jour
remplit ces trois conditions ; baisser le montant à 530 MAD est faisable, mais change davantage la situation.

**2. Classements.** Montant arrive en tête pour les trois méthodes. Ensuite l'ordre varie : MDI donne ancienneté > freq > nuit,
la permutation donne freq ≈ ancienneté > nuit, et SHAP global donne ancienneté ≈ nuit ≈ freq. L'écart sur nuit
(MDI 0,093 contre permutation 0,193) vient de la nature de la variable. Nuit est binaire : elle n'offre qu'un seul
seuil de coupure, alors que les variables continues en offrent beaucoup. Le MDI, calculé sur l'apprentissage, favorise
les variables à nombreuses valeurs. La permutation mesure au contraire la perte réelle de F1 sur le test quand on
mélange nuit, et cette perte est forte. Nuit est donc sous-estimée par le MDI.

**3. LIME.** Montant (+0,38 à +0,50) et nuit (+0,18 à +0,25) sont stables en signe et en ordre de grandeur. Avec 500 voisins,
l'ancienneté change de signe (−0,007 / +0,060) ; avec 2 000 voisins, c'est freq_24h (−0,037 / +0,012). Règle à adopter :
ne communiquer au client qu'une contribution dont le signe est stable sur plusieurs graines et plusieurs tailles de
voisinage, et qui est confirmée par une méthode exacte (SHAP). Les contributions instables restent en interne.

**4. Fuite.** C'est l'importance par permutation qui a révélé la fuite : statut_enquete vaut 0,754, contre 0,285 pour le montant.
Une variable inconnue au moment du paiement dominait le modèle. Un F1 de 0,93 aurait dû alerter, car il dépasse
nettement celui de tous les modèles honnêtes (0,84 à 0,86) alors que le bruit des étiquettes est le même. Un gain aussi
brutal, obtenu en ajoutant une seule colonne, signale presque toujours une information venue du futur.

**5. Production.** Je mettrais en production la **régression logistique avec log(montant)**, ou à défaut l'EBM. L'écart de F1 est faible
(0,8593 contre 0,8636, soit 0,4 point, environ une fraude sur 1 250 transactions). En échange, le modèle est exactement lisible :
chaque coefficient est un multiplicateur de cote (×0,928 par mois d'ancienneté, ×4,76 par transaction en 24 h). Il est
monotone, ne présente pas la remontée artificielle du risque vers 45 mois, et reste facile à auditer. Ces qualités comptent
dès qu'on bloque des paiements : obligation de motiver la décision (loi 09-08), revue humaine, contestation possible par le client.

**6. Équité.** Le groupe n'est pas une entrée du modèle, mais il est corrélé à l'ancienneté : B est surreprésenté chez les clients
de moins de 24 mois. L'ancienneté joue donc le rôle de **variable proxy**. Les clients récents ont un score plus élevé, ce qui
fait aussi monter le score des honnêtes du groupe B (FPR 2,13 % contre 1,08 %). Retirer la variable sensible ne suffit
donc pas. Métrique choisie : **l'écart de taux de fausses alertes** (égalité des FPR, une composante de l'equalized odds).
Une fausse alerte est le préjudice subi par un client honnête : paiement bloqué, démarches. L'écart de taux d'alerte
(parité démographique) ne convient pas ici, parce que les taux réels de fraude diffèrent (8 % contre 15,5 %) : l'égaliser
obligerait à ignorer des fraudes réelles.

**7. Comparer des outils.** Il faut ramener les explications sur la même échelle et la même définition avant de comparer :
- additionner les colonnes issues d'une même variable (nuit=0 + nuit=1 dans Orange) ;
- convertir les log-cotes (EBM, H2O) en probabilité, ou comparer seulement les **rangs** et les **signes** ;
- préciser pour chaque explication le modèle expliqué (forêt 300 arbres, forêt 100 arbres, GBM, EBM), la valeur de
  référence (base, BiasTerm, intercept) et le caractère exact ou approché.

Sur ce dossier, les cinq outils s'accordent sur le diagnostic : **montant et nuit**. Les valeurs absolues, elles, ne se comparent pas.

**8. Colonne renommée.** Le garde-fou 1 repose sur une liste blanche de noms. Si la colonne fautive s'appelait `montant_verifie`, elle
passerait seulement si on l'ajoutait par erreur à la liste ; avec la liste actuelle, elle serait d'ailleurs refusée. En
revanche, un renommage d'une colonne autorisée échapperait au garde-fou 1. C'est le **garde-fou 2** qui la détecte encore :
part de la variable en tête = 0,754 / (0,754 + 0,285 + 0,056 + 0,046 + 0,045) = 0,754 / 1,186 ≈ **64 % > 60 %**, donc le
modèle est refusé. Pour comparaison, le bon modèle donne 0,586 / 1,327 = 44 %. Un saut anormal du F1 par rapport au modèle
de production serait un troisième garde-fou utile.

**9. Reconstituer la décision dans six mois.** Il faut conserver :
- la version du modèle (`models/model.pkl`, Registry MLflow) ;
- la version des données (DVC, TP 4) et le code versionné dans Git (`src/xai_*.py`, graine, découpage random_state 42) ;
- le dossier d'entrée exact (1 800 MAD, 30 mois, 4 transactions, nuit) ;
- l'explication SHAP journalisée (`explications/shap_benali.png` dans le run MLflow `xai-foret-v1`, expérience `tp8-explicabilite`) ;
- la fiche modèle `MODEL_CARD.md` journalisée avec le run ;
- les métriques d'équité, le tag de revue et les logs du flux Prefect (contrôle d'explicabilité réussi).
