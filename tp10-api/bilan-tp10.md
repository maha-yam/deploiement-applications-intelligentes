# TP 10 - Bilan

Sorties completes : TP10_sorties.txt

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane   | p95       |
|---------------------------------|-------|-----------|-----------|
| Modele charge une seule fois    | 15    | 63.4 ms   | 97.3 ms   |
| Modele recharge a chaque appel  | 6     | 156.3 ms  | 251.9 ms  |
| 1 processus, 20 clients         | 14    | 1325.0 ms | 2195.1 ms |
| 2 processus, 20 clients         | 20    | 247.3 ms  | 2553.7 ms |

Remarques :
- URL en 127.0.0.1 et non localhost : sous Windows, localhost essaie d'abord IPv6 (::1),
  ce qui ajoute environ 2 s par requete (2063 ms contre 8 ms) et fausse la mesure.
- Debits variables (8 Go de RAM, Docker et navigateur ouverts). Une premiere serie, pendant
  le demarrage de Docker, donnait 30 req/s (1 processus) et 32 req/s (2 processus). Les series
  alternees suivantes montrent toutes un gain avec 2 processus. La derniere est retenue.

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon                          | Version securisee                  |
|----------------------|--------------------|------------------------------------|------------------------------------|
| 1 HTTPS              | espion             | cle admin et dossier lus en clair  | octets chiffres seulement          |
| 2 Cle d'API          | dictionnaire       | cle trouvee en 11 essais           | 14 essais, 14 x 401                |
| 3 Secrets            | docker history     | k3y-ex3mple-2026 visible           | aucune ligne, variable absente     |
| 4 Validation         | entrees piegees    | 3 x 200 absurdes, 3 x 500          | 6 x 422                            |
| 5 Limite de debit    | 100 requetes       | 100 x 200                          | 60 x 200, 40 x 429                 |
| 6 Erreurs discretes  | montant = abc      | 500, trace de 5291 caracteres      | 422, 151 caracteres, sans trace    |
| 7 Sans privileges    | touch dans models/ | root, fichier pirate cree          | app, Permission denied             |
| 8 Journal            | lecture des logs   | cle et donnees client presentes    | id, version, proba, duree          |

(Colonne Brouillon de la ligne 3 : image Dockerfile.mauvais. Faille 6 corrigee ensuite dans
brouillon.py avec debug=False : la reponse passe a 21 caracteres, "Internal Server Error".)
