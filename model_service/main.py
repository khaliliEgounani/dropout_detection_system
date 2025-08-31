from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
from imblearn.over_sampling import SMOTE
import xgboost as xgb
import lightgbm as lgb
import joblib
import logging
from typing import List, Dict, Any, Optional
import json
from datetime import datetime
import os
import shap
import matplotlib.pyplot as plt
import io
import base64

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Automatisation de l'entraînement au démarrage
DATASET_PATH = './sample_dataset.csv'
DEFAULT_MODEL_TYPE = 'random_forest'

def auto_train_from_csv():
    if not os.path.exists(DATASET_PATH):
        logger.warning(f"Dataset {DATASET_PATH} non trouvé, entraînement automatique ignoré.")
        return
    try:
        df = pd.read_csv(DATASET_PATH)
        
        # Identifier la colonne cible
        target_column = "dropout_risk"
        if target_column not in df.columns:
            logger.warning("Aucune colonne cible trouvée dans le dataset.")
            return
            
        # Prétraitement des données
        data = df.copy()
        if 'student_id' in data.columns:
            data = data.drop('student_id', axis=1)
            
        y = data[target_column]
        X = data.drop(target_column, axis=1)
        
        # Remove any columns that are not in the training data
        expected_columns = ['age', 'gender', 'grade_level', 'attendance_rate', 'gpa', 'absences',
                           'parent_education', 'socioeconomic_status', 'extracurricular_activities',
                           'study_hours_per_week', 'previous_failures', 'family_support',
                           'internet_access', 'transportation']
        X = X[expected_columns]
        
        # Nettoyer les valeurs manquantes
        categorical_columns = X.select_dtypes(include=['object']).columns
        for col in categorical_columns:
            mode_value = X[col].mode()
            if not mode_value.empty:
                X[col].fillna(mode_value[0], inplace=True)
            else:
                X[col].fillna('unknown', inplace=True)
        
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
        
        # Séparation des données
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42, stratify=y)
        
        # Handle class imbalance with SMOTE
        smote = SMOTE(random_state=42)
        X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)
        
        # Entraînement du modèle
        model = models[DEFAULT_MODEL_TYPE]
        model.fit(X_train_balanced, y_train_balanced)
        
        # Évaluation
        y_pred = model.predict(X_test)
        accuracy = float(accuracy_score(y_test, y_pred))
        
        trained_models[DEFAULT_MODEL_TYPE] = {
            "model": model,
            "feature_names": list(X.columns),
            "trained_at": datetime.now().isoformat(),
            "performance": {
                "accuracy": accuracy
            }
        }
        
        # Sauvegarde des composants de prétraitement
        preprocessing_components[DEFAULT_MODEL_TYPE] = {
            "scaler": scaler,
            "label_encoders": label_encoders
        }
        
        # Sauvegarde du modèle et des préprocesseurs
        model_path = f"/shared/models/{DEFAULT_MODEL_TYPE}_model.pkl"
        scaler_path = f"/shared/models/{DEFAULT_MODEL_TYPE}_scaler.pkl"
        encoders_path = f"/shared/models/{DEFAULT_MODEL_TYPE}_encoders.pkl"
        
        os.makedirs("/shared/models", exist_ok=True)
        joblib.dump(model, model_path)
        joblib.dump(scaler, scaler_path)
        joblib.dump(label_encoders, encoders_path)
        
        logger.info(f"Modèle {DEFAULT_MODEL_TYPE} entraîné automatiquement depuis {DATASET_PATH}.")
    except Exception as e:
        logger.error(f"Erreur lors de l'entraînement automatique: {str(e)}")

app = FastAPI(title="Model Service", description="Machine Learning models for dropout prediction")

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

auto_train_from_csv()

# Pydantic models
class StudentFeatures(BaseModel):
    student_id: int
    age: Optional[int] = None
    gender: Optional[str] = None
    grade_level: Optional[str] = None
    attendance_rate: Optional[float] = None
    gpa: Optional[float] = None
    absences: Optional[int] = None
    parent_education: Optional[str] = None
    socioeconomic_status: Optional[str] = None
    extracurricular_activities: Optional[int] = None
    study_hours_per_week: Optional[float] = None
    previous_failures: Optional[int] = None
    family_support: Optional[str] = None
    internet_access: Optional[str] = None
    transportation: Optional[str] = None
    health_issues: Optional[str] = None
    behavioral_issues: Optional[str] = None
    academic_goals: Optional[str] = None

class PredictionRequest(BaseModel):
    students: List[StudentFeatures]
    model_type: Optional[str] = "random_forest"

class TrainingRequest(BaseModel):
    training_data: List[Dict[str, Any]]
    target_column: str = "dropout_risk"
    model_type: Optional[str] = "random_forest"
    test_size: Optional[float] = 0.2

class PredictionResponse(BaseModel):
    predictions: List[Dict[str, Any]]
    model_info: Dict[str, Any]
    shap_values: Optional[List[Dict[str, Any]]] = None
    status: str

class TrainingResponse(BaseModel):
    model_performance: Dict[str, float]
    feature_importance: Dict[str, float]
    model_info: Dict[str, Any]
    status: str

# Global models storage
models = {
    "random_forest": RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced'),
    "xgboost": xgb.XGBClassifier(random_state=42, use_label_encoder=False, eval_metric='mlogloss'),
    "lightgbm": lgb.LGBMClassifier(random_state=42, class_weight='balanced'),
    "gradient_boosting": GradientBoostingClassifier(n_estimators=100, random_state=42),
    "logistic_regression": LogisticRegression(random_state=42, max_iter=1000, class_weight='balanced')
}

trained_models = {}
model_performance = {}
preprocessing_components = {}

@app.get("/")
def read_root():
    return {"message": "Model Service is running", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "model-service"}

@app.post("/train", response_model=TrainingResponse)
def train_model(request: TrainingRequest):
    """
    Train a machine learning model for dropout prediction
    """
    try:
        logger.info(f"Training {request.model_type} model with {len(request.training_data)} samples")
        
        # Convert to DataFrame
        df = pd.DataFrame(request.training_data)
        
        if df.empty:
            raise HTTPException(status_code=400, detail="No training data provided")
        
        if request.target_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Target column '{request.target_column}' not found")
        
        # Prepare features and target
        X = df.drop(columns=[request.target_column, 'student_id'], errors='ignore')
        y = df[request.target_column]
        
        # Remove any columns that are not in the training data
        expected_columns = ['age', 'gender', 'grade_level', 'attendance_rate', 'gpa', 'absences',
                           'parent_education', 'socioeconomic_status', 'extracurricular_activities',
                           'study_hours_per_week', 'previous_failures', 'family_support',
                           'internet_access', 'transportation']
        # Filter X to only include expected columns that are present in the dataframe
        X = X[[col for col in expected_columns if col in X.columns]]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=request.test_size, random_state=42, stratify=y
        )
        
        # Get model
        if request.model_type not in models:
            raise HTTPException(status_code=400, detail=f"Model type '{request.model_type}' not supported")
        
        model = models[request.model_type]
        
        # Preprocessing
        # Handle categorical columns
        categorical_columns = X.select_dtypes(include=['object']).columns
        label_encoders = {}
        for col in categorical_columns:
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col].astype(str))
            label_encoders[col] = le
        
        # Handle numerical columns
        numerical_columns = X.select_dtypes(include=[np.number]).columns
        for col in numerical_columns:
            X[col].fillna(X[col].median(), inplace=True)
        
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        X_scaled = pd.DataFrame(X_scaled, columns=X.columns)
        
        # Update X to use scaled features
        X = X_scaled
        
        # Split data (using scaled features)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=request.test_size, random_state=42, stratify=y
        )
        
        # Handle class imbalance with SMOTE
        smote = SMOTE(random_state=42)
        X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)
        
        # Train model
        model.fit(X_train_balanced, y_train_balanced)
        
        # Make predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test) if hasattr(model, 'predict_proba') else None
        
        # Calculate metrics
        performance = {
            "accuracy": float(accuracy_score(y_test, y_pred)),
            "precision": float(precision_score(y_test, y_pred, average='weighted')),
            "recall": float(recall_score(y_test, y_pred, average='weighted')),
            "f1_score": float(f1_score(y_test, y_pred, average='weighted')),
            "training_samples": len(X_train_balanced),
            "test_samples": len(X_test)
        }
        
        # Calculate ROC-AUC for multiclass
        if y_pred_proba is not None:
            try:
                performance["roc_auc"] = float(roc_auc_score(y_test, y_pred_proba, multi_class='ovr'))
            except:
                # If ROC-AUC fails, set to None
                performance["roc_auc"] = None
        
        # Feature importance
        feature_importance = {}
        if hasattr(model, 'feature_importances_'):
            feature_importance = dict(zip(X.columns, model.feature_importances_.astype(float)))
        elif hasattr(model, 'coef_'):
            feature_importance = dict(zip(X.columns, np.abs(model.coef_[0]).astype(float)))
        
        # Store trained model
        trained_models[request.model_type] = {
            "model": model,
            "feature_names": list(X.columns),
            "trained_at": datetime.now().isoformat(),
            "performance": performance
        }
        
        model_performance[request.model_type] = performance
        
        # Save model and preprocessing components to shared directory
        model_path = f"/shared/models/{request.model_type}_model.pkl"
        scaler_path = f"/shared/models/{request.model_type}_scaler.pkl"
        encoders_path = f"/shared/models/{request.model_type}_encoders.pkl"
        
        os.makedirs("/shared/models", exist_ok=True)
        joblib.dump(model, model_path)
        joblib.dump(scaler, scaler_path)
        joblib.dump(label_encoders, encoders_path)
        
        # Store preprocessing components in memory
        preprocessing_components[request.model_type] = {
            "scaler": scaler,
            "label_encoders": label_encoders
        }
        
        model_info = {
            "model_type": request.model_type,
            "feature_count": len(X.columns),
            "trained_at": datetime.now().isoformat(),
            "model_path": model_path
        }
        
        logger.info(f"Model training completed. Accuracy: {performance['accuracy']:.3f}")
        
        return TrainingResponse(
            model_performance=performance,
            feature_importance=feature_importance,
            model_info=model_info,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Training error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")

@app.post("/predict", response_model=PredictionResponse)
def predict_dropout(request: PredictionRequest):
    """
    Predict dropout risk for students
    """
    try:
        logger.info(f"Making predictions for {len(request.students)} students using {request.model_type}")
        
        # Check if model is trained
        if request.model_type not in trained_models:
            raise HTTPException(status_code=400, detail=f"Model '{request.model_type}' not trained yet")
        
        model_info = trained_models[request.model_type]
        model = model_info["model"]
        feature_names = model_info["feature_names"]
        
        # Convert to DataFrame
        df = pd.DataFrame([student.dict() for student in request.students])
        
        # Prepare features (ensure same order as training)
        # Only use features that were available during training
        expected_columns = ['age', 'gender', 'grade_level', 'attendance_rate', 'gpa', 'absences',
                           'parent_education', 'socioeconomic_status', 'extracurricular_activities',
                           'study_hours_per_week', 'previous_failures', 'family_support',
                           'internet_access', 'transportation']
        # Filter the dataframe to only include expected columns
        df_filtered = df[expected_columns]
        X = df_filtered[feature_names].fillna(0)  # Fill missing values with 0
        
        # Apply preprocessing if available
        if request.model_type in preprocessing_components:
            scaler = preprocessing_components[request.model_type]["scaler"]
            label_encoders = preprocessing_components[request.model_type]["label_encoders"]
            
            # Encode categorical variables
            for col, le in label_encoders.items():
                if col in X.columns:
                    X[col] = le.transform(X[col].astype(str))
            
            # Scale numerical variables
            X = pd.DataFrame(scaler.transform(X), columns=X.columns)
        
        # Make predictions
        predictions = model.predict(X)
        probabilities = model.predict_proba(X) if hasattr(model, 'predict_proba') else None
        
        # Prepare response
        prediction_results = []
        for i, student in enumerate(request.students):
            result = {
                "student_id": student.student_id,
                "dropout_risk": int(predictions[i]),
                "risk_probability": float(probabilities[i][1]) if probabilities is not None else None,
                "risk_level": get_risk_level(probabilities[i][1] if probabilities is not None else predictions[i])
            }
            prediction_results.append(result)
        
        model_response_info = {
            "model_type": request.model_type,
            "model_performance": model_performance.get(request.model_type, {}),
            "prediction_timestamp": datetime.now().isoformat(),
            "students_processed": len(prediction_results)
        }
        
        logger.info(f"Predictions completed for {len(prediction_results)} students")
        
        # Generate SHAP values for the predictions
        shap_values_list = []
        try:
            # Create SHAP explainer
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(X)
            
            # Convert SHAP values to a list of dictionaries
            for i, student in enumerate(request.students):
                shap_dict = {}
                if isinstance(shap_values, list):
                    # For multiclass, take the first class
                    shap_vals = shap_values[0][i] if len(shap_values) > 0 else shap_values[i]
                else:
                    shap_vals = shap_values[i]
                
                for j, feature in enumerate(feature_names):
                    shap_dict[feature] = float(shap_vals[j]) if j < len(shap_vals) else 0.0
                
                shap_values_list.append({
                    "student_id": student.student_id,
                    "shap_values": shap_dict
                })
        except Exception as e:
            logger.warning(f"SHAP explanation generation failed: {str(e)}")
            shap_values_list = []
        
        return PredictionResponse(
            predictions=prediction_results,
            model_info=model_response_info,
            shap_values=shap_values_list,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

def get_risk_level(probability: float) -> str:
    """Convert probability to risk level"""
    if probability >= 0.8:
        return "very_high"
    elif probability >= 0.6:
        return "high"
    elif probability >= 0.4:
        return "medium"
    elif probability >= 0.2:
        return "low"
    else:
        return "very_low"

@app.get("/models")
def get_available_models():
    """Get information about available models"""
    available_models = {}
    for model_type, model_info in trained_models.items():
        available_models[model_type] = {
            "trained": True,
            "performance": model_info["performance"],
            "trained_at": model_info["trained_at"],
            "feature_count": len(model_info["feature_names"])
        }
    
    # Add untrained models
    for model_type in models.keys():
        if model_type not in available_models:
            available_models[model_type] = {
                "trained": False,
                "performance": None,
                "trained_at": None,
                "feature_count": 0
            }
    
    return {
        "models": available_models,
        "supported_types": list(models.keys())
    }

@app.post("/explain", response_model=PredictionResponse)
def explain_predictions(request: PredictionRequest):
    """
    Generate predictions with SHAP explanations for students
    """
    try:
        logger.info(f"Generating explanations for {len(request.students)} students using {request.model_type}")
        
        # Check if model is trained
        if request.model_type not in trained_models:
            raise HTTPException(status_code=400, detail=f"Model '{request.model_type}' not trained yet")
        
        model_info = trained_models[request.model_type]
        model = model_info["model"]
        feature_names = model_info["feature_names"]
        
        # Convert to DataFrame
        df = pd.DataFrame([student.dict() for student in request.students])
        
        # Prepare features (ensure same order as training)
        # Only use features that were available during training
        expected_columns = ['age', 'gender', 'grade_level', 'attendance_rate', 'gpa', 'absences',
                           'parent_education', 'socioeconomic_status', 'extracurricular_activities',
                           'study_hours_per_week', 'previous_failures', 'family_support',
                           'internet_access', 'transportation']
        # Filter the dataframe to only include expected columns
        df_filtered = df[expected_columns]
        X = df_filtered[feature_names].fillna(0)  # Fill missing values with 0
        
        # Apply preprocessing if available
        if request.model_type in preprocessing_components:
            scaler = preprocessing_components[request.model_type]["scaler"]
            label_encoders = preprocessing_components[request.model_type]["label_encoders"]
            
            # Encode categorical variables
            for col, le in label_encoders.items():
                if col in X.columns:
                    X[col] = le.transform(X[col].astype(str))
            
            # Scale numerical variables
            X = pd.DataFrame(scaler.transform(X), columns=X.columns)
        
        # Make predictions
        predictions = model.predict(X)
        probabilities = model.predict_proba(X) if hasattr(model, 'predict_proba') else None
        
        # Prepare response
        prediction_results = []
        for i, student in enumerate(request.students):
            result = {
                "student_id": student.student_id,
                "dropout_risk": int(predictions[i]),
                "risk_probability": float(probabilities[i][1]) if probabilities is not None else None,
                "risk_level": get_risk_level(probabilities[i][1] if probabilities is not None else predictions[i])
            }
            prediction_results.append(result)
        
        model_response_info = {
            "model_type": request.model_type,
            "model_performance": model_performance.get(request.model_type, {}),
            "prediction_timestamp": datetime.now().isoformat(),
            "students_processed": len(prediction_results)
        }
        
        # Generate SHAP values for the predictions
        shap_values_list = []
        try:
            # Create SHAP explainer
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(X)
            
            # Convert SHAP values to a list of dictionaries
            for i, student in enumerate(request.students):
                shap_dict = {}
                if isinstance(shap_values, list):
                    # For multiclass, take the first class
                    shap_vals = shap_values[0][i] if len(shap_values) > 0 else shap_values[i]
                else:
                    shap_vals = shap_values[i]
                
                for j, feature in enumerate(feature_names):
                    shap_dict[feature] = float(shap_vals[j]) if j < len(shap_vals) else 0.0
                
                shap_values_list.append({
                    "student_id": student.student_id,
                    "shap_values": shap_dict
                })
        except Exception as e:
            logger.warning(f"SHAP explanation generation failed: {str(e)}")
            shap_values_list = []
        
        logger.info(f"Explanations completed for {len(prediction_results)} students")
        
        return PredictionResponse(
            predictions=prediction_results,
            model_info=model_response_info,
            shap_values=shap_values_list,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Explanation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Explanation failed: {str(e)}")

@app.get("/model/{model_type}/performance")
def get_model_performance(model_type: str):
    """Get performance metrics for a specific model"""
    if model_type not in trained_models:
        raise HTTPException(status_code=404, detail=f"Model '{model_type}' not found or not trained")
    
    return {
        "model_type": model_type,
        "performance": trained_models[model_type]["performance"],
        "trained_at": trained_models[model_type]["trained_at"],
        "feature_names": trained_models[model_type]["feature_names"]
    }

@app.post("/model/{model_type}/load")
def load_model(model_type: str):
    """Load a previously saved model from disk"""
    try:
        model_path = f"/shared/models/{model_type}_model.pkl"
        scaler_path = f"/shared/models/{model_type}_scaler.pkl"
        encoders_path = f"/shared/models/{model_type}_encoders.pkl"
        
        if not os.path.exists(model_path):
            raise HTTPException(status_code=404, detail=f"Model file not found: {model_path}")
        
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)
        label_encoders = joblib.load(encoders_path)
        
        # Store in memory
        trained_models[model_type] = {
            "model": model,
            "feature_names": [],  # Would need to be saved separately
            "trained_at": datetime.now().isoformat(),
            "performance": {}
        }
        
        # Store preprocessing components in memory
        preprocessing_components[model_type] = {
            "scaler": scaler,
            "label_encoders": label_encoders
        }
        
        return {"message": f"Model '{model_type}' loaded successfully", "model_path": model_path}
        
    except Exception as e:
        logger.error(f"Model loading error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to load model: {str(e)}")

@app.delete("/model/{model_type}")
def delete_model(model_type: str):
    """Delete a trained model"""
    if model_type not in trained_models:
        raise HTTPException(status_code=404, detail=f"Model '{model_type}' not found")
    
    del trained_models[model_type]
    if model_type in model_performance:
        del model_performance[model_type]
    
    # Also delete from disk
    model_path = f"/shared/models/{model_type}_model.pkl"
    if os.path.exists(model_path):
        os.remove(model_path)
    
    return {"message": f"Model '{model_type}' deleted successfully"}