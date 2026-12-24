# Fiche modele - detection-fraude (foret du TP 3)
## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.
## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.
## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4.
## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.
## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.
## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.
## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.
## Limites connues
- Donnees synthetiques (graine 7), 4 variables seulement : performances non transposables telles quelles a des donnees reelles.
- Environ 15 % des fraudes du jeu de test ne sont pas detectees (rappel 0.85) ; environ 12 % des alertes sont fausses (precision 0.88).
- Seuil de decision fixe a 0.5, non calibre sur le cout metier d'une fausse alerte par rapport a une fraude manquee.
- Effet non monotone de l'anciennete appris par les modeles d'ensemble (remontee du risque vers 45 mois) : artefact, pas une regle metier.
- L'anciennete agit comme variable proxy : les clients recents (groupe B) recoivent deux fois plus de fausses alertes (2,13 % contre 1,08 %).
- Explications LIME instables pour les variables secondaires (anciennete, freq_24h changent de signe selon la graine) : seules montant et nuit sont communicables au client.
- Le contrefactuel sur l'anciennete (92 mois) n'est pas actionnable ; seuls le moment du paiement et le montant le sont.
- Aucune variable connue apres la decision (ex. statut_enquete) ne doit entrer dans le modele : controle automatique en place dans le flux Prefect `controle-explicabilite` (src/flow_xai.py : liste blanche + part max 60 %).
- Derive possible des montants et des comportements dans le temps : a surveiller (TP 7).
## Revue
Auteurs : ... - revue prevue dans 6 mois.
