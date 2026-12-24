# Etape 12 (controle) : meme calcul que le widget Explain Prediction d'Orange, en script.
import numpy as np
from Orange.data import Table, Domain, DiscreteVariable, ContinuousVariable
from Orange.classification import RandomForestLearner
from orangecontrib.explain.explainer import compute_shap_values

# fraude et nuit en categorielles, comme dans le widget Select Columns / Edit Domain
dom = Domain([ContinuousVariable('montant'), ContinuousVariable('anciennete'),
              ContinuousVariable('freq_24h'), DiscreteVariable('nuit', values=('0', '1'))],
             DiscreteVariable('fraude', values=('0', '1')))
import pandas as pd
df = pd.read_csv('data/transactions.csv')
X = np.c_[df[['montant', 'anciennete', 'freq_24h']].values, df['nuit'].values]
data = Table.from_numpy(dom, X, df['fraude'].values)
modele = RandomForestLearner(n_estimators=100, random_state=0)(data)
b = Table.from_numpy(dom, np.array([[1800.0, 30, 4, 1]]), np.array([np.nan]))
print('P(fraude) Mme Benali :', round(float(modele(b, modele.Probs)[0, 1]), 2))
shap, *_rest, base = compute_shap_values(modele, b, data)
print('base P(fraude) :', round(float(base[1]), 2))
print('contributions (montant, anciennete, freq_24h, nuit=0, nuit=1) :', np.round(shap[1][0], 2))
