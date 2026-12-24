# Equivalent en code de l'etape 3 (H2O Flow) : relance la meme recherche, sans MLflow,
# et affiche event log, importance des variables et matrices de confusion.
import h2o, pandas as pd
from h2o.automl import H2OAutoML
from sklearn.model_selection import train_test_split
h2o.init(url='http://127.0.0.1:54321')
df = pd.read_csv('data/transactions.csv')
tr, te = train_test_split(df, test_size=0.25, random_state=42)
htr = h2o.H2OFrame(tr, destination_frame='fraude_train')
htr['fraude'] = htr['fraude'].asfactor()
aml = H2OAutoML(max_models=10, seed=42, exclude_algos=['DeepLearning'], sort_metric='AUC')
aml.train(y='fraude', training_frame=htr)
print('projet AutoML :', aml.project_name)
lb = aml.leaderboard.as_data_frame()
print('nombre de modeles :', len(lb))
print(lb[['model_id', 'auc', 'logloss']].to_string(index=False))
ev = aml.event_log.as_data_frame()
msg = ev['message'].astype(str)
print('\n--- EVENT LOG (extraits) ---')
print('\n'.join(msg[msg.str.contains('fold|seed|XGBoost', case=False)].tolist()))
simple = [m for m in lb['model_id'] if not m.startswith('StackedEnsemble')][0]
m = h2o.get_model(simple)
print('\n--- meilleur modele simple :', simple)
print(m.varimp(use_pandas=True)[['variable', 'scaled_importance']].to_string(index=False))
print('\nTRAINING METRICS'); print(m.confusion_matrix(train=True))
print('CROSS VALIDATION METRICS'); print(m.confusion_matrix(xval=True))
