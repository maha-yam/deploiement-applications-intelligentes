# TP 6 - Creer et deployer un modele via une plateforme AutoML

Environnement : Windows, Java 17 (Temurin 17.0.20.1), Python 3.14, H2O-3 3.46.0.12,
MLflow 3.18.0, FLAML 2.7.0, LightGBM 4.7.0. Experience MLflow : `tp6-automl-deploiement`.

## Tableau comparatif

| Critere              | Manuel (TP 3) | H2O AutoML         | FLAML          |
|----------------------|---------------|--------------------|----------------|
| F1 sur le jeu test   | 0.8669        | 0.8613             | 0.8359         |
| Modele retenu        | foret 300     | Stacked Ensemble   | LightGBM       |
| Latence mediane      | non mesuree   | 67 a 101 ms        | 9 a 13 ms      |
| Latence p95          | non mesuree   | 91 a 522 ms        | 16 a 34 ms     |
| Taille du modele     | 7.8 Mo        | 5.2 Mo (MLflow)    | 43 Ko (pkl)    |
| Dependances en prod  | Python        | Python + Java      | Python         |
|                      |               | + serveur H2O      |                |
| Explicabilite        | moyenne       | faible             | bonne          |
|                      | (300 arbres,  | (meta-modele sur   | (un seul       |
|                      | importances)  | 10 modeles)        | boosting,      |
|                      |               |                    | importances)   |

Les valeurs du TP 3 sont celles de l'enonce (le modele du TP 3 n'est pas servi dans ce TP).
Latences : trois series de 50 appels par port, sur le meme poste.

## Ecarts par rapport a l'enonce

- **XGBoost absent** : H2O ne fournit pas XGBoost sous Windows (event log :
  « AutoML: XGBoost is not available; skipping it »). Le classement contient donc des GBM
  a la place des XGBoost, et le meilleur modele simple est `GBM_1` (et non `XGBoost_2`).
  Le leader reste `StackedEnsemble_AllModels`, F1 test = 0.8613 (0.8464 dans l'enonce).
- **Reproductibilite verifiee** : la recherche a ete relancee (script `src/h2o_explorer.py`)
  et a donne exactement les memes AUC et logloss pour les 12 modeles.
- **Rapport de latence** : sur ce poste, H2O est environ 7 a 10 fois plus lent que FLAML
  (mediane), et non 50 fois ; l'ordre de grandeur (dizaines de ms contre quelques ms) est le meme.

## Etape 3 - Lecture des resultats (H2O Flow / API)

- Classement : 12 modeles (10 modeles de base + 2 ensembles), tries par AUC.
- Event log : « 5-fold cross-validation will be used », « Build control seed: 42 ».
- Importance des variables de `GBM_1` : montant (1.00), freq_24h (0.40), anciennete (0.34), nuit (0.28).
- Matrices de confusion de `GBM_1` :
  - TRAINING : 410 fraudes reconnues sur 434, 50 fausses alertes sur 3 316 (erreur 2.0 %).
  - CROSS VALIDATION : 357 fraudes reconnues sur 434, 78 fausses alertes sur 3 316 (erreur 4.1 %).
  - La matrice d'apprentissage est la plus optimiste : le modele est evalue sur des lignes
    qu'il a vues pendant l'entrainement. La validation croisee evalue chaque ligne avec un
    modele qui ne l'a pas vue : c'est elle qui estime la performance reelle.

## Etape 7 - Panne controlee

- H2O arrete puis relance, service 8100 toujours actif : reponse **400**
  `H2OKeyNotFoundArgumentException: Error: Object 'StackedEnsemble_AllModels_1_AutoML_1_20261105_142504'
  not found in function: predict for argument: model`.
- Apres redemarrage de `mlflow models serve` sur 8100 : le modele est recharge dans le nouveau
  serveur H2O, le client repond de nouveau 200.
- Service FLAML (8101) appele pendant que H2O etait arrete : 200, `{'predictions': [1]}`,
  mediane 9.5 ms. Il ne depend pas de H2O.

## Commentaire

Les trois approches ont des F1 proches (0.836 a 0.867). L'ecart de qualite est faible, alors que
les ecarts en production sont importants : FLAML est 7 a 10 fois plus rapide, 120 fois plus
leger, ne depend que de Python et survit au redemarrage d'H2O. Le Stacked Ensemble H2O gagne
quelques millimes d'AUC au prix d'un serveur Java a maintenir et d'une explicabilite faible.

## Questions du compte rendu

**1. Stacked Ensemble.** C'est un modele qui combine les predictions de plusieurs modeles de base
(ici les 10 modeles de l'AutoML : GBM, GLM, DRF, XRT) a l'aide d'un meta-modele (un GLM) entraine
sur leurs predictions en validation croisee. Pour expliquer a un client pourquoi sa carte a ete
bloquee, il faut remonter a travers le meta-modele puis dans dix modeles differents : il n'y a pas
d'importance de variables unique ni de regle lisible. L'explication est plus difficile et plus
couteuse (SHAP sur l'ensemble), ce qui pose probleme pour une decision qui doit etre justifiee.

**2. max_models, seed, sans Deep Learning.** Pour rendre la recherche reproductible : un budget en
nombre de modeles et une graine donnent les memes modeles a chaque execution (verifie ici : deux
recherches, memes scores). Deep Learning est exclu car il n'est pas reproductible par defaut
(calcul multi-thread). Avec `max_runtime_secs=60`, le nombre de modeles entraines depend de la
vitesse et de la charge du poste : deux executions, deux classements et deux scores ; on perd la
reproductibilite et la possibilite de comparer ou de reconstruire le modele.

**3. Ecart de latence.** Le service H2O ne calcule pas lui-meme : a chaque appel, MLflow convertit
le JSON en H2OFrame, l'envoie par HTTP au serveur Java H2O, qui fait passer la ligne dans les
10 modeles puis le meta-modele, et renvoie le resultat qui est reconverti en pandas. Le modele
FLAML est un seul LightGBM charge dans le meme processus Python : la prediction est un appel de
fonction en memoire. Pour autoriser un paiement en temps reel, je choisirais FLAML (latence de
l'ordre de 10 ms, p95 stable, pas de dependance externe).

**4. « Object ... not found ».** Le modele n'est pas dans le service MLflow : il vit dans la memoire
du serveur H2O, un composant separe et a etat. Le service 8100 n'est qu'un relais ; si H2O redemarre,
il continue de repondre (le processus est vivant) mais toutes les predictions echouent. Detection
automatique (TP 7) : un controle de sante qui envoie periodiquement une transaction de test a
`/invocations` (et pas seulement `/ping`, qui reste OK) et alerte si le code n'est pas 200 ;
surveiller aussi le taux d'erreurs 4xx/5xx et la disponibilite du port 54321, et redemarrer
automatiquement le service (ou l'orchestrer avec H2O dans le meme deploiement).

**5. Modele a deployer.** Je deploierais le modele FLAML (LightGBM), meme si la foret du TP 3 a le
meilleur F1 (ecart de 0.03). Criteres : latence (quelques ms), taille (43 Ko contre 7.8 Mo),
dependances (Python seul), robustesse (pas de serveur externe), explicabilite (un seul modele
avec importances de variables), reproductibilite (budget en essais + graine). Avant la mise en
production, on verifierait que l'ecart de F1 est acceptable pour le metier, par exemple en
ajustant le seuil de decision pour retrouver le rappel souhaite.

**6. Reconstruire le modele H2O dans deux ans.** Le script `src/h2o_automl.py`, les donnees
exactes versionnees avec DVC (`data/transactions.csv`) et le decoupage (`random_state=42`),
les parametres de l'AutoML (`max_models=10`, `seed=42`, `exclude_algos=['DeepLearning']`,
`sort_metric='AUC'`), la version exacte d'H2O (3.46.0.12) et de Java (17), les versions des
paquets Python (`pip freeze`), le systeme d'exploitation (XGBoost n'est pas disponible sous
Windows, ce qui change le classement) et le run MLflow avec son artefact. Le format binaire H2O
n'etant lisible que par la meme version d'H2O, et l'export MOJO etant refuse en version open
source, l'environnement complet doit etre conserve (idealement une image Docker).
