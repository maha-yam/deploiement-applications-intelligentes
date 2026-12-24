# TP 5 : tableau comparatif

| Approche | F1 classe 1 | Temps humain (estimé) | Temps machine | Coût | Explicabilité | Export |
|---|---|---|---|---|---|---|
| Manuel (TP 3) | 0,8669 | environ 2 h | environ 1 min | 0 MAD | bonne (importances, SHAP) | MLflow |
| FLAML 60 s | 0,8359 | 5 min | 1 min | 0 MAD | bonne (un seul modèle) | MLflow |
| FLAML 120 s | 0,8636 | 5 min | 2 min | 0 MAD | bonne (un seul modèle) | MLflow |
| Orange, Gradient Boosting | 0,837 | 30 min | quelques secondes | 0 MAD | bonne (vues intégrées) | .pkcls |
| KNIME, Gradient Boosting | 0,844 | 45 min | quelques secondes | 0 MAD | moyenne | .knwf |
| KNIME, composant AutoML | non exécuté | | | 0 MAD | | Workflow Writer |

- **Manuel** : pour un modèle critique, quand il faut maîtriser et justifier chaque réglage.
- **FLAML** : pour obtenir vite un bon modèle en Python, déjà intégrable dans un pipeline.
- **Orange** : pour la formation, l'exploration et les premières maquettes.
- **KNIME** : pour des analystes métier qui construisent des traitements complets sans code.
- Les écarts de un ou deux centièmes de F1 ne sont pas significatifs : les découpages diffèrent.
