# TP 11 - Bilan
Parcours mobile : React Native (Expo)     Appareil : navigateur (Edge, taille telephone 390 x 664)
Sorties completes : TP11_sorties.txt      Captures : captures/

## Contrat (etape 3)
| Champ envoye | Type    | Bornes          |   | Champ renvoye  | Type    |
|--------------|---------|-----------------|---|----------------|---------|
| montant      | decimal | > 0, <= 1000000 |   | fraude         | booleen |
| anciennete   | entier  | 0 a 600         |   | probabilite    | decimal |
| freq_24h     | entier  | 0 a 500         |   | version_modele | texte   |
| nuit         | entier  | 0 ou 1          |   | id_requete     | texte   |

Codes : 200 succes, 401 cle absente ou fausse, 422 donnees refusees, 429 trop de requetes.

## Flask et Django (etapes 4 a 9)
| Test         | Flask v1                    | Flask v2                    | Django                           |
|--------------|-----------------------------|-----------------------------|----------------------------------|
| Mme Benali   | Fraude probable, 0.8899     | Fraude probable, 0.8899     | Fraude probable, 0,8899, c98550d8|
| montant = -5 | Transaction normale, 0.0011 | Valeur hors bornes : montant| Refuse, >= 0.01                  |
| API arretee  | (sans objet)                | (sans objet)                | Service de prediction indisponible|

## Plan de tests (etape 17)
| # | Test               | Message attendu                         | Obtenu                                  | Capture                |
|---|--------------------|-----------------------------------------|-----------------------------------------|------------------------|
| 1 | Mme Benali         | verdict, 0.8899, version, reference     | conforme, ref. d4990171                 | mobile_test1_benali    |
| 2 | montant = -5       | Donnees saisies invalides.              | conforme                                | mobile_etat4_erreur    |
| 3 | mauvaise cle       | Application non autorisee.              | conforme                                | mobile_test3_cle       |
| 4 | conteneur arrete   | Pas de connexion / Service indisponible | conforme (mobile et Django)             | mobile_test4_arrete, django_test4 |
| 5 | API muette         | Le service ne repond pas, reessayez.    | conforme, apres 8,2 s                   | mobile_test5_attente, mobile_test5_muette |
| 6 | sans CORS (web)    | Pas de connexion au service.            | conforme, console "blocked by CORS policy" | mobile_test6_cors   |
| 7 | Django, montant -5 | refuse, aucune ligne dans le journal    | conforme (9 lignes POST avant et apres) | django_test7           |
| 8 | mode avion (tel.)  | Pas de connexion au service.            | conforme, SIMULE hors ligne dans le navigateur (pas de telephone) | mobile_test8_horsligne |

## Trace (etape 16)
Reference application : d4990171   Reference Django : 9073b5eb
Lignes du journal (docker logs fraude-tp11) :
2026-12-24 14:32:16,100 INFO prediction id=d4990171 version=1.0.0 proba=0.8899 duree_ms=36.7
2026-12-24 14:32:18,658 INFO prediction id=9073b5eb version=1.0.0 proba=0.8899 duree_ms=81.7
