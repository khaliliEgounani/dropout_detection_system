# Model Service

Le service de modélisation est un microservice FastAPI qui fournit des capacités de prédiction d'abandon scolaire basées sur l'intelligence artificielle. Il utilise plusieurs algorithmes d'apprentissage automatique pour prédire le risque d'abandon des élèves et fournit des explications via SHAP.

## Fonctionnalités

- Prétraitement des données (nettoyage, encodage, normalisation)
- Gestion de l'asymétrie des classes (SMOTE)
- Modèles d'apprentissage automatique multiples (Random Forest, XGBoost, LightGBM)
- Évaluation détaillée des modèles (Accuracy, Precision, Recall, F1-score, ROC-AUC)
- Explications des prédictions avec SHAP
- API RESTful pour l'entraînement et la prédiction

## Endpoints API

### GET /health
Vérifie l'état du service.

### POST /train
Entraîne un modèle d'apprentissage automatique avec les données fournies.

#### Paramètres
- `training_data`: Liste des données d'entraînement
- `target_column`: Nom de la colonne cible (par défaut: "dropout_risk")
- `model_type`: Type de modèle à utiliser (par défaut: "random_forest")
- `test_size`: Proportion des données à utiliser pour les tests (par défaut: 0.2)

#### Réponse
- `model_performance`: Métriques de performance du modèle
- `feature_importance`: Importance des caractéristiques
- `model_info`: Informations sur le modèle

### POST /predict
Prédit le risque d'abandon pour les élèves donnés.

#### Paramètres
- `students`: Liste des données des élèves
- `model_type`: Type de modèle à utiliser (par défaut: "random_forest")

#### Réponse
- `predictions`: Liste des prédictions pour chaque élève
- `model_info`: Informations sur le modèle utilisé
- `shap_values`: Valeurs SHAP pour expliquer les prédictions

### POST /explain
Génère des prédictions avec des explications SHAP pour les élèves donnés.

#### Paramètres
- `students`: Liste des données des élèves
- `model_type`: Type de modèle à utiliser (par défaut: "random_forest")

#### Réponse
- `predictions`: Liste des prédictions pour chaque élève
- `model_info`: Informations sur le modèle utilisé
- `shap_values`: Valeurs SHAP pour expliquer les prédictions

## Modèles pris en charge

- `random_forest`: Random Forest Classifier
- `xgboost`: XGBoost Classifier
- `lightgbm`: LightGBM Classifier
- `gradient_boosting`: Gradient Boosting Classifier
- `logistic_regression`: Logistic Regression

## Prétraitement des données

Le service effectue automatiquement le prétraitement des données:

1. Nettoyage des valeurs manquantes
2. Encodage des variables catégorielles
3. Normalisation des variables numériques
4. Gestion de l'asymétrie des classes avec SMOTE

## Installation

```bash
pip install -r requirements.txt
```

## Démarrage

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Docker

Le service est containerisé avec Docker. Pour construire et exécuter:

```bash
docker build -t model_service .
docker run -p 8000:8000 model_service
```

## Modèles sauvegardés

Les modèles entraînés sont sauvegardés dans le répertoire `/shared/models/` avec les composants de prétraitement associés.