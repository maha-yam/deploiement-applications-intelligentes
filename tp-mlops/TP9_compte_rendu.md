# TP 9 — Conteneuriser un modèle avec Docker et le déployer sur Kubernetes

Toutes les sorties brutes sont dans `TP9_sorties.txt`.

## Mesures obtenues

| Étape | Mesure |
|---|---|
| 7 — Docker | `{"fraude":true,"probabilite":0.8899,"version":"1.0"}` ; requête incomplète → HTTP 422 |
| 8 — Conteneur | scikit-learn 1.9.1 dans le conteneur ; 152 MiB de mémoire, 0,36 % CPU |
| 9 — Bon ordre, après modification du code | **1,1 s** (`pip install` CACHED) |
| 9 — Mauvais ordre, après modification du code | **63,2 s** (`pip install` refait : 38,2 s) |
| 10 — save / load | fichier .tar de 150 Mo ; ID `61b3bb3ba893` identique avant et après |
| 14 — Kubernetes | `{"fraude":true,"probabilite":0.8899,"version":"1.0","hote":"fraude-api-7b597b698c-gkdz2"}` |
| 15 — Répartition (2 pods) | 68 requêtes, 0 erreur : 40 / 28 |
| 16 — 4 pods | 4 pods servent, 0 erreur : 8 / 7 / 8 / 6 |
| 17 — Auto-réparation | pod `gkdz2` supprimé → `btvlv` recréé automatiquement |
| 18 — Mise à jour 1.0 → 2.0 | v1.0 et v2.0 répondent ensemble, puis bascule ; 2 erreurs sur ~440 requêtes |
| 19 — Version 2.1 en panne | pod en Error/CrashLoopBackOff, client : uniquement v2.0 ; 2 erreurs isolées sur ~514 ; `rollout undo` → révision 4 |

Remarque sur les erreurs des étapes 18 et 19 : la machine est limitée (Docker dispose de 3,7 Go). Les erreurs isolées sont des réponses qui ont dépassé le délai de 2 s du client au moment où un pod démarrait et chargeait le modèle. Elles ne viennent pas de la version 2.1, qui n'a reçu aucune requête.

## Réponses aux questions

**1. Image et conteneur.** Une image est un modèle figé en lecture seule (`python:3.12-slim`, `fraude-api:1.0`). Un conteneur est une instance en cours d'exécution de cette image. À l'étape 1, la même image a lancé plusieurs conteneurs. Le conteneur `essai` restait visible dans `docker ps -a` après son arrêt, alors que l'image restait dans `docker images` même après `docker rm`. Après une modification de `api/main.py`, il faut reconstruire l'image (`docker build`), supprimer l'ancien conteneur, puis en lancer un nouveau à partir de la nouvelle image. Le code est copié dans l'image au moment du build.

**2. Pourquoi `==` ?** Pour figer les versions et obtenir exactement le même environnement à chaque construction. Sans version, pip installerait la dernière version de scikit-learn. Un modèle picklé avec la 1.9.1 pourrait alors refuser de se charger (erreur ou avertissement `InconsistentVersionWarning`) ou donner une prédiction différente de 0,8899.

**3. Durées de l'étape 9.** Bon ordre : 1,1 s. Mauvais ordre : 63,2 s. Chaque instruction du Dockerfile produit une couche, et Docker réutilise une couche en cache tant que l'instruction et ses fichiers d'entrée n'ont pas changé. Dès qu'une couche change, toutes les suivantes sont refaites. Dans le bon ordre, `requirements.txt` n'a pas changé, donc la couche `pip install` est reprise du cache et seules les copies du code sont refaites. Dans le mauvais ordre, `COPY . .` contient `main.py`, qui a changé : la couche est invalidée et `pip install` est entièrement refait.

**4. RUN, CMD, `--host 0.0.0.0` et EXPOSE.** `RUN` s'exécute pendant la construction et son résultat est enregistré dans une couche de l'image (installation des bibliothèques). `CMD` est la commande lancée au démarrage de chaque conteneur (uvicorn). `--host 0.0.0.0` fait écouter le serveur sur toutes les interfaces réseau du conteneur. Avec 127.0.0.1, il n'accepterait que les connexions venant de l'intérieur du conteneur. `EXPOSE 8000` ne suffit pas : c'est une simple documentation. C'est `-p 8000:8000` dans `docker run` qui publie le port sur la machine.

**5. Deployment, Service et étiquette.** Le Deployment décrit l'état souhaité (2 pods à partir de l'image `fraude-api:1.0`) et le maintient : il recrée les pods manquants et gère les mises à jour progressives et les retours arrière. Le Service donne une adresse stable (`http://fraude-api`) et répartit les requêtes entre les pods prêts. L'étiquette `app: fraude-api` relie les deux : le Deployment marque ses pods avec cette étiquette et le Service sélectionne les pods qui la portent. Avec `selector: app: fraude`, le Service ne trouverait aucun pod. Il n'aurait aucun endpoint et toutes les requêtes échoueraient (connexion refusée ou délai dépassé), alors que les pods tourneraient normalement.

**6. 0/1 avant 1/1.** Le conteneur démarre (Running), mais le pod n'est déclaré prêt que lorsque la `readinessProbe` reçoit une réponse de `/health`. Uvicorn et le chargement du modèle prennent quelques secondes, d'où les avertissements « Readiness probe failed: connection refused ». Sans readinessProbe, le pod 2.1 aurait été considéré comme prêt dès son lancement. Le Service lui aurait envoyé une partie du trafic, et ces requêtes auraient échoué, car le service plantait au chargement du modèle.

**7. Erreurs à l'étape 18 et rôle de preStop.** Le client a compté 2 erreurs sur environ 440 requêtes. Elles s'expliquent par la lenteur de la machine au démarrage du nouveau pod, et non par la coupure d'un pod (le TP de référence mesure 0 sur 538). `preStop: sleep 5` retarde l'arrêt du conteneur de 5 s. Pendant ce temps, Kubernetes retire le pod des endpoints du Service et le pod finit de traiter les requêtes en cours. Sans cette ligne, le processus est tué alors que des requêtes lui sont encore envoyées (le TP de référence mesure 7 erreurs sur 533).

**8. Tableau avantage / mesure obtenue**

| Avantage | Mesure obtenue |
|---|---|
| Cohérence | 0,8899 sur la machine (TP 8), dans Docker (étape 7) et dans Kubernetes (étape 14) ; scikit-learn 1.9.1 partout |
| Portabilité | Image sauvegardée dans un .tar de 150 Mo puis rechargée avec le même ID `61b3bb3ba893` ; la même image a tourné dans Docker puis dans kind |
| Évolutivité | 2 pods → 4 pods avec une seule commande ; requêtes réparties (40/28, puis 8/7/8/6) sans erreur ; pod supprimé recréé automatiquement en quelques secondes |
