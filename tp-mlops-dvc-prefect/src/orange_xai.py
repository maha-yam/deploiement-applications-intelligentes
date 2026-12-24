# Etape 12 sans interface : meme chaine que le workflow Orange (File -> Data Sampler -> Random Forest -> Explain)
# A lancer avec le Python d'Orange : & "$env:LOCALAPPDATA\Programs\Orange\python.exe" src\orange_xai.py
import numpy as np
import Orange
from Orange.data import Domain, DiscreteVariable, ContinuousVariable, Table
from Orange.classification import RandomForestLearner
from sklearn.model_selection import StratifiedShuffleSplit
from orangecontrib.explain.explainer import compute_shap_values
from orangecontrib.explain.inspection import permutation_feature_importance
from Orange.evaluation import AUC

import pandas as pd
dom = Domain([ContinuousVariable('montant'), ContinuousVariable('anciennete'),
              ContinuousVariable('freq_24h'), DiscreteVariable('nuit', values=('0', '1'))],
             DiscreteVariable('fraude', values=('0', '1')))      # fraude en target / categorical
def table(df):
    X = df[['montant', 'anciennete', 'freq_24h', 'nuit']].values.astype(float)
    Y = df['fraude'].values.astype(float) if 'fraude' in df else np.full(len(df), np.nan)
    return Table.from_numpy(dom, X, Y)
d = table(pd.read_csv('data/transactions.csv'))
# Data Sampler : 75 %, replicable, stratified (meme logique que le widget)
sss = StratifiedShuffleSplit(n_splits=1, train_size=0.75, random_state=42)
itr, ite = next(sss.split(d.X, d.Y))
sample, remaining = d[itr], d[ite]
rf = RandomForestLearner(n_estimators=100, random_state=0)(sample)  # Replicable training
cas = table(pd.read_csv('data/benali.csv'))
p = rf(cas, rf.Probs)[0, 1]
sv, _, _, base = compute_shap_values(rf, cas, sample)   # Explain Prediction (background = Data Sample)
cols = [a.name for a in rf.domain.attributes]
print(f'Explain Prediction (Mme Benali) : prediction {p:.2f} ; valeur de base {base[1]:.2f}')
for n, v in sorted(zip(cols, sv[1][0]), key=lambda t: -abs(t[1])):
    print(f'  {n:12s} {v:+.3f}')
imp = permutation_feature_importance(rf, remaining, AUC(), n_repeats=5)
imp = imp[0] if isinstance(imp, tuple) else imp
names = [a.name for a in remaining.domain.attributes]
print('Feature Importance (baisse d\'AUC, 5 permutations) :')
print('  ' + ' > '.join(f'{n} {v:.3f}' for n, v in sorted(zip(names, imp.mean(1)), key=lambda t: -t[1])))
