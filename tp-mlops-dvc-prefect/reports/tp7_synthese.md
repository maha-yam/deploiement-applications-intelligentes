# TP 7 — Automatiser les workflows MLOps : synthese

Outils : Prefect 3.9.1 (serveur local http://127.0.0.1:4200), Node-RED (http://127.0.0.1:1880), MLflow 3.17, DVC 3.67.

## Resultats obtenus

| Etape | Resultat |
|---|---|
| 2 - Workflow Prefect | `reentrainement-fraude` : 4 taches, `F1 0.8636 >= 0.82 : modele accepte`, `Completed()` |
| 3 - Regle de qualite | `max_depth: 2` -> `ValueError: F1 0.2013 < seuil 0.82 : modele refuse`, flow `Failed` ; relance avec `max_depth: 12` -> `Stage 'entrainer' is cached`, F1 0.8636, `Completed()` |
| 4 - Planification | work pool `pool-tp` (process), deploiement `reentrainement-fraude/hebdomadaire`, cron `0 6 * * 1` (lundi 6 h), worker demarre |
| 5 - Execution manuelle | run du deploiement execute par le worker -> `Completed()` |
| 7 - Flux Node-RED 1 | clic sur l'inject -> POST `/api/deployments/<id>/create_flow_run` -> run cree (`Scheduled`), execute par le worker -> `Completed()` |
| 8 - Flux Node-RED 2 | service en marche : `{"predictions":[1]}` -> "Transaction suspecte : 8500 MAD la nuit" toutes les 10 s ; service arrete : incident horodate dans `reports/alertes.log` |
| 9 - Versionnement | `flow_mlops.py` et `nodered/flows.json` commites dans Git |

## Tableau comparatif

| Critere | Prefect (orchestrateur) | Node-RED (automatisation low-code) | Chaine CI (GitHub Actions, GitLab CI) |
|---|---|---|---|
| Ce qui declenche l'execution | Planification cron (lundi 6 h), lancement manuel (UI *Quick run*, CLI), appel API | Evenements : bouton (inject), minuterie (toutes les 10 s), erreur (catch), requete HTTP, message MQTT... | Un evenement Git : push, pull/merge request, tag (eventuellement cron) |
| Qui peut la modifier | Developpeurs / data engineers : le workflow est du code Python (`flow_mlops.py`) | Toute personne ayant acces a l'editeur web, a la souris (profil metier, ops) | Developpeurs via un fichier YAML dans le depot, avec revue de code |
| En cas d'echec | Reessais automatiques (2 sur `rejouer_pipeline`), etat `Failed` en rouge dans l'UI, tache fautive et journaux identifies, aucun modele promu | Noeud `catch` : l'erreur est routee vers un flux d'alerte (debug, fichier `alertes.log`, mail, Slack...) ; sinon l'erreur est seulement visible dans l'editeur | Le job echoue, le commit / la PR est marque en rouge, la fusion peut etre bloquee, notification au developpeur |
| Comment on la versionne | Naturellement : fichier `.py` dans Git | Export manuel JSON (`nodered/flows.json`) a commiter ; le flux vivant est dans Node-RED | Naturellement : `.github/workflows/*.yml` / `.gitlab-ci.yml` dans le depot |
| Type de tache adapte | Traitements recurrents ecrits en Python, multi-etapes, observables : reentrainement, ETL, scoring batch | Brancher les traitements sur des evenements sans code : boutons, surveillance, alertes, integrations entre services | Valider le CODE a chaque modification : tests, lint, build, verification du pipeline, deploiement |

**Conclusion** : Prefect execute et surveille des *traitements* recurrents ecrits en Python ; Node-RED branche ces traitements sur des *evenements* (un bouton, une minuterie, une erreur) sans code ; une chaine CI valide le *code* a chaque modification. Les trois sont complementaires.

## Reponses aux questions

**1. Roles.** L'orchestrateur (Prefect) enchaine et execute des taches de traitement (donnees, entrainement, validation), gere les dependances, reessais, planification et l'historique des executions. L'outil low-code (Node-RED) relie des evenements a des actions (bouton -> API, minuterie -> appel du modele, erreur -> alerte) sans ecrire de code, il fait la "colle" entre systemes. La chaine CI se declenche sur une modification du code et verifie que ce code est correct (tests, qualite, build) avant qu'il soit fusionne ou deploye. Prefect s'occupe des *donnees/modeles*, la CI du *code*, Node-RED des *evenements*.

**2. Echec un lundi a 6 h.** Le run passe en etat `Failed` dans l'UI Prefect (onglet Runs, en rouge). Sans notification, l'equipe ne l'apprend qu'en ouvrant l'interface ; il faut donc configurer une alerte (Automations Prefect : "flow run Failed" -> mail/Slack/webhook). L'equipe doit y trouver : quelle tache a echoue, le message d'erreur et les journaux (ex. `F1 0.79 < seuil 0.82` ou erreur DVC), les parametres/version des donnees utilises, le fait qu'aucun modele n'a ete promu et que la production tourne toujours avec l'ancien modele. Node-RED peut aider : un flux planifie interroge l'API Prefect (`/api/flow_runs/filter` sur l'etat Failed) ou recoit un webhook d'une Automation Prefect, et envoie une alerte (mail, Teams, SMS), ecrit dans un journal d'incidents, voire propose un bouton "relancer".

**3. Reessais.** La tache `rejouer_pipeline` peut echouer pour des causes *transitoires* (fichier verrouille, disque/reseau momentanement indisponible, remote DVC injoignable) : un nouvel essai a de bonnes chances de reussir. La validation est *deterministe* : si le F1 est sous le seuil, il le restera au 2e et 3e essai ; reessayer ne ferait que retarder l'echec, et pourrait masquer un vrai probleme de qualite. Un echec de validation est une decision, pas une panne.

**4. Risques du bouton.** N'importe qui peut lancer des reentrainements en rafale (cout CPU/GPU, saturation du worker, files d'attente), a un mauvais moment (pendant une mise en production), sans tracabilite de qui l'a fait ; l'editeur Node-RED sans mot de passe permet aussi de modifier le flux ou l'URL ; l'API Prefect locale n'est pas authentifiee. Protections : authentification sur l'editeur et le dashboard Node-RED (`adminAuth`, `httpNodeAuth`), API Prefect protegee (cle API / authentification, reseau restreint), boite de confirmation, limitation de frequence (noeud `delay` en rate limit, ou concurrence limitee du work pool a 1), journalisation de l'auteur du clic, et surtout la regle de qualite qui empeche toute promotion d'un modele mauvais (la promotion en production reste une decision validee).

**5. Incident "otherwise".** Quand le service du modele etait arrete, le noeud http request a, en plus de l'erreur captee par le `catch`, transmis un message dont le payload etait le texte de l'erreur. Ce message ne contenait pas `predictions[0] == 1`, il est donc tombe dans la branche *otherwise*, qui etait cablee sur "Transaction normale" : la panne s'affichait comme un cas normal. En remplacant *otherwise* par `== 0`, un message inattendu ne correspond a aucune regle et n'est pas classe a tort. Lecon : en surveillance, ne jamais faire du cas "par defaut" un cas "tout va bien" ; tester explicitement le cas nominal **et** les cas de panne ; un etat inconnu doit etre traite comme une anomalie (fail-safe), car une surveillance qui rassure a tort est pire que pas de surveillance.

**6. Interface graphique vs fichier versionne.** Avantages : accessible a des non-developpeurs, rapide a construire et a modifier, visuel (on comprend le flux d'un coup d'oeil), debug en direct dans la barre Debug. Risques : modifications en direct sans revue ni historique, "qui a change quoi et quand ?" inconnu, ecart entre ce qui tourne et ce qui est dans Git, difficile a tester automatiquement, configuration dispersee (URL, ID de deploiement en dur). L'export JSON ne regle pas tout : il est manuel (oubli frequent), le JSON est verbeux et les diffs (coordonnees x/y, identifiants) sont peu lisibles en revue, les identifiants d'environnement (ID du deploiement Prefect, chemins Windows) y sont figes, les secrets (credentials) ne sont pas exportes, et rien ne garantit que la version deployee correspond a la version commitee. Il faut le completer par le mode *Projects* de Node-RED (Git integre), des variables d'environnement et un deploiement de `flows.json` automatise.

**7. Autre declencheur.** L'arrivee de nouvelles donnees (nouveau fichier / nouvelle version de `data/transactions.csv` suivie par DVC : changement de hash du `.dvc`), ou une derive (data drift / concept drift) detectee sur les donnees en production, ou une baisse de performance mesuree quand les vraies etiquettes arrivent (F1 en production sous le seuil). Detection : un flux Node-RED (ou une tache Prefect planifiee) surveille le dossier / le hash DVC, ou calcule regulierement un indicateur de derive (test de Kolmogorov-Smirnov, PSI sur `montant`, `freq_24h`, proportion de fraudes predites par rapport a la reference) et, au-dela d'un seuil, appelle l'API Prefect `create_flow_run` comme le flux 1.
