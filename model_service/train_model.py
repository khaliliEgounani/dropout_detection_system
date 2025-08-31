import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
from sklearn.metrics import classification_report, accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.metrics import confusion_matrix, roc_curve
from imblearn.over_sampling import SMOTE
import xgboost as xgb
import lightgbm as lgb
import joblib
import json

# Charger le dataset
DATA_PATH = '../dataset.csv'
df = pd.read_csv(DATA_PATH)

def preprocess_data(df):
    """Prétraitement des données"""
    # Copie du dataframe pour ne pas modifier l'original
    data = df.copy()
    
    # Suppression de la colonne student_id si elle existe
    if 'student_id' in data.columns:
        data = data.drop('student_id', axis=1)
    
    # Identifier la colonne cible
    # Dans le dataset, la colonne cible pourrait être 'dropout_risk' ou 'Status'
    target_column = None
    for col in data.columns:
        if col.lower() in ['dropout_risk', 'status', 'target', 'abandon']:
            target_column = col
            break
    
    if target_column is None:
        raise ValueError("Aucune colonne cible trouvée dans le dataset")
    
    # Séparer les features et la cible
    y = data[target_column]
    X = data.drop(target_column, axis=1)
    
    # Nettoyer les valeurs manquantes
    # Pour les variables catégorielles, remplacer par la valeur la plus fréquente
    categorical_columns = X.select_dtypes(include=['object']).columns
    for col in categorical_columns:
        mode_value = X[col].mode()
        if not mode_value.empty:
            X[col].fillna(mode_value[0], inplace=True)
        else:
            X[col].fillna('unknown', inplace=True)
    
    # Pour les variables numériques, remplacer par la médiane
    numerical_columns = X.select_dtypes(include=[np.number]).columns
    for col in numerical_columns:
        X[col].fillna(X[col].median(), inplace=True)
    
    # Encodage des variables catégorielles
    label_encoders = {}
    for col in categorical_columns:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        label_encoders[col] = le
    
    # Normalisation des variables numériques
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled = pd.DataFrame(X_scaled, columns=X.columns)
    
    return X_scaled, y, label_encoders, scaler

# Prétraitement des données
X, y, label_encoders, scaler = preprocess_data(df)

# Séparation des données
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# Handle class imbalance with SMOTE
smote = SMOTE(random_state=42)
X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)

# Définir les modèles à tester
models = {
    "random_forest": RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced'),
    "xgboost": xgb.XGBClassifier(random_state=42, use_label_encoder=False, eval_metric='mlogloss'),
    "lightgbm": lgb.LGBMClassifier(random_state=42, class_weight='balanced')
}

# Entraîner et évaluer chaque modèle
model_results = {}
best_model = None
best_score = 0

for name, model in models.items():
    print(f"\nEntraînement du modèle {name}...")
    
    # Entraînement du modèle
    model.fit(X_train_balanced, y_train_balanced)
    
    # Évaluation
    y_pred = model.predict(X_test)
    print(classification_report(y_test, y_pred))
    
    # Calcul des métriques détaillées
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted')
    recall = recall_score(y_test, y_pred, average='weighted')
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    # Calcul ROC-AUC pour multiclasse
    try:
        y_pred_proba = model.predict_proba(X_test)
        roc_auc = roc_auc_score(y_test, y_pred_proba, multi_class='ovr')
    except:
        roc_auc = None
    
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1-score: {f1:.4f}")
    if roc_auc is not None:
        print(f"ROC-AUC: {roc_auc:.4f}")
    
    # Stocker les résultats
    model_results[name] = {
        "model": model,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "roc_auc": roc_auc
    }
    
    # Sélectionner le meilleur modèle basé sur le F1-score
    if f1 > best_score:
        best_score = f1
        best_model = name

print(f"\nMeilleur modèle: {best_model} avec F1-score: {best_score:.4f}")

# Sauvegarde du meilleur modèle et des préprocesseurs
best_model_obj = model_results[best_model]["model"]
joblib.dump(best_model_obj, f'/shared/models/{best_model}_model.pkl')
joblib.dump(scaler, '/shared/models/scaler.pkl')
joblib.dump(label_encoders, '/shared/models/label_encoders.pkl')

print(f'Meilleur modèle ({best_model}) et préprocesseurs sauvegardés dans /shared/models/')
