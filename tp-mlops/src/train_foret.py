# Recree le modele du TP 3 (prerequis du TP 8) : foret 300 arbres, profondeur 12
import json, joblib, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
df = pd.read_csv('data/transactions.csv')
X, y = df.drop(columns='fraude'), df['fraude']
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
m = RandomForestClassifier(n_estimators=300, max_depth=12, random_state=42).fit(Xtr, ytr)
p = m.predict(Xte)
met = {'f1': round(f1_score(yte, p), 4), 'precision': round(precision_score(yte, p), 4),
       'recall': round(recall_score(yte, p), 4)}
joblib.dump(m, 'models/model.pkl')
json.dump(met, open('reports/metrics.json', 'w'))
print('models/model.pkl ecrit :', met)
