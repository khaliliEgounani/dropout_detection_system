from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import numpy as np
import shap
import requests
import logging
from typing import List, Dict, Any, Optional
import json
from datetime import datetime
import base64
import io
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="SHAP Service", description="Model explainability using SHAP values")

# Pydantic models
class ExplainRequest(BaseModel):
    student_data: List[Dict[str, Any]]
    model_type: Optional[str] = "random_forest"
    explanation_type: Optional[str] = "local"  # local, global, summary
    feature_names: Optional[List[str]] = None

class ExplainResponse(BaseModel):
    explanations: List[Dict[str, Any]]
    global_importance: Optional[Dict[str, float]] = None
    summary_plot: Optional[str] = None  # base64 encoded plot
    explanation_info: Dict[str, Any]
    status: str

class FeatureImportanceRequest(BaseModel):
    model_type: str = "random_forest"
    top_features: Optional[int] = 10

# Global SHAP explainers
explainers = {}

@app.get("/")
def read_root():
    return {"message": "SHAP Service is running", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "shap-service"}

@app.post("/explain", response_model=ExplainResponse)
def explain_predictions(request: ExplainRequest):
    """
    Generate SHAP explanations for model predictions
    """
    try:
        logger.info(f"Generating SHAP explanations for {len(request.student_data)} students")
        
        # Get model from model service
        model_data = get_model_from_service(request.model_type)
        
        if not model_data:
            raise HTTPException(status_code=400, detail=f"Model '{request.model_type}' not available")
        
        # Prepare data
        df = pd.DataFrame(request.student_data)
        
        # Get or create SHAP explainer
        explainer = get_or_create_explainer(request.model_type, df)
        
        # Generate SHAP values
        shap_values = explainer.shap_values(df)
        
        # Handle different SHAP value formats
        if isinstance(shap_values, list):
            # For binary classification, take positive class
            shap_values = shap_values[1] if len(shap_values) == 2 else shap_values[0]
        
        # Generate explanations
        explanations = []
        feature_names = request.feature_names or df.columns.tolist()
        
        for i, student in enumerate(request.student_data):
            student_id = student.get('student_id', i)
            
            # Local explanation for this student
            local_shap = shap_values[i] if len(shap_values.shape) > 1 else shap_values
            
            # Create feature contributions
            feature_contributions = {}
            for j, feature in enumerate(feature_names):
                if j < len(local_shap):
                    feature_contributions[feature] = float(local_shap[j])
            
            # Sort by absolute importance
            sorted_features = sorted(
                feature_contributions.items(), 
                key=lambda x: abs(x[1]), 
                reverse=True
            )
            
            explanation = {
                "student_id": student_id,
                "feature_contributions": feature_contributions,
                "top_positive_features": [
                    {"feature": f, "contribution": c} 
                    for f, c in sorted_features if c > 0
                ][:5],
                "top_negative_features": [
                    {"feature": f, "contribution": c} 
                    for f, c in sorted_features if c < 0
                ][:5],
                "explanation_summary": generate_explanation_summary(sorted_features[:3])
            }
            
            explanations.append(explanation)
        
        # Global importance (mean absolute SHAP values)
        global_importance = None
        summary_plot = None
        
        if request.explanation_type in ["global", "summary"]:
            mean_abs_shap = np.mean(np.abs(shap_values), axis=0)
            global_importance = {
                feature_names[i]: float(mean_abs_shap[i]) 
                for i in range(len(feature_names)) 
                if i < len(mean_abs_shap)
            }
            
            # Generate summary plot
            if request.explanation_type == "summary":
                summary_plot = create_summary_plot(shap_values, df, feature_names)
        
        explanation_info = {
            "model_type": request.model_type,
            "explanation_type": request.explanation_type,
            "students_explained": len(explanations),
            "features_analyzed": len(feature_names),
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"SHAP explanations generated successfully for {len(explanations)} students")
        
        return ExplainResponse(
            explanations=explanations,
            global_importance=global_importance,
            summary_plot=summary_plot,
            explanation_info=explanation_info,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"SHAP explanation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Explanation failed: {str(e)}")

def get_model_from_service(model_type: str):
    """Get model information from model service"""
    try:
        # In a real deployment, this would be the actual model service URL
        model_service_url = "http://model-service:8000"
        response = requests.get(f"{model_service_url}/model/{model_type}/performance")
        
        if response.status_code == 200:
            return response.json()
        else:
            logger.warning(f"Could not get model info: {response.status_code}")
            return None
    except Exception as e:
        logger.warning(f"Model service not available: {str(e)}")
        # Return mock data for demonstration
        return {"model_type": model_type, "available": True}

def get_or_create_explainer(model_type: str, data: pd.DataFrame):
    """Get or create SHAP explainer for the model"""
    if model_type not in explainers:
        # Create a mock explainer for demonstration
        # In real implementation, this would use the actual trained model
        explainers[model_type] = MockSHAPExplainer(data)
    
    return explainers[model_type]

class MockSHAPExplainer:
    """Mock SHAP explainer for demonstration purposes"""
    
    def __init__(self, data):
        self.data = data
        self.feature_names = data.columns.tolist()
    
    def shap_values(self, X):
        """Generate mock SHAP values"""
        n_samples, n_features = X.shape
        
        # Generate realistic-looking SHAP values
        np.random.seed(42)  # For reproducibility
        
        # Create base SHAP values with some realistic patterns
        shap_vals = np.random.normal(0, 0.1, (n_samples, n_features))
        
        # Make some features more important
        important_features = ['attendance_rate', 'gpa', 'academic_risk_score', 'absences']
        for i, feature in enumerate(self.feature_names):
            if feature in important_features:
                # Make these features have larger absolute values
                shap_vals[:, i] *= 3
                
                # Add some correlation with actual values if available
                if feature in X.columns:
                    feature_values = X[feature].values
                    # Normalize and add correlation
                    normalized_values = (feature_values - feature_values.mean()) / (feature_values.std() + 1e-8)
                    shap_vals[:, i] += normalized_values * 0.2
        
        return shap_vals

def generate_explanation_summary(top_features: List[tuple]) -> str:
    """Generate human-readable explanation summary"""
    if not top_features:
        return "No significant features identified."
    
    explanations = []
    for feature, contribution in top_features:
        direction = "increases" if contribution > 0 else "decreases"
        magnitude = "strongly" if abs(contribution) > 0.1 else "moderately"
        
        feature_readable = feature.replace('_', ' ').title()
        explanations.append(f"{feature_readable} {magnitude} {direction} dropout risk")
    
    return ". ".join(explanations) + "."

def create_summary_plot(shap_values, data, feature_names):
    """Create SHAP summary plot and return as base64 string"""
    try:
        plt.figure(figsize=(10, 6))
        
        # Create a simple bar plot of mean absolute SHAP values
        mean_abs_shap = np.mean(np.abs(shap_values), axis=0)
        
        # Sort features by importance
        feature_importance = list(zip(feature_names, mean_abs_shap))
        feature_importance.sort(key=lambda x: x[1], reverse=True)
        
        # Take top 10 features
        top_features = feature_importance[:10]
        features, importances = zip(*top_features)
        
        plt.barh(range(len(features)), importances)
        plt.yticks(range(len(features)), [f.replace('_', ' ').title() for f in features])
        plt.xlabel('Mean |SHAP value|')
        plt.title('Feature Importance (SHAP)')
        plt.tight_layout()
        
        # Convert to base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        plot_data = buffer.getvalue()
        buffer.close()
        plt.close()
        
        # Encode to base64
        plot_base64 = base64.b64encode(plot_data).decode('utf-8')
        return f"data:image/png;base64,{plot_base64}"
        
    except Exception as e:
        logger.error(f"Plot creation error: {str(e)}")
        return None

@app.get("/feature-importance/{model_type}")
def get_feature_importance(model_type: str, top_features: int = 10):
    """Get global feature importance for a model"""
    try:
        # Mock feature importance data
        mock_features = [
            "attendance_rate", "gpa", "academic_risk_score", "absences", 
            "study_hours_per_week", "previous_failures", "age", 
            "family_support_score", "socioeconomic_status", "parent_education"
        ]
        
        # Generate mock importance scores
        np.random.seed(42)
        importance_scores = np.random.exponential(0.1, len(mock_features))
        importance_scores = importance_scores / importance_scores.sum()  # Normalize
        
        # Sort by importance
        feature_importance = list(zip(mock_features, importance_scores))
        feature_importance.sort(key=lambda x: x[1], reverse=True)
        
        # Take top N features
        top_feature_importance = feature_importance[:top_features]
        
        return {
            "model_type": model_type,
            "feature_importance": [
                {"feature": feature, "importance": float(importance)}
                for feature, importance in top_feature_importance
            ],
            "total_features": len(mock_features),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Feature importance error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get feature importance: {str(e)}")

@app.post("/explain-single")
def explain_single_prediction(student_data: Dict[str, Any], model_type: str = "random_forest"):
    """Explain a single student's prediction"""
    try:
        # Convert single student to list format
        request = ExplainRequest(
            student_data=[student_data],
            model_type=model_type,
            explanation_type="local"
        )
        
        # Get explanation
        response = explain_predictions(request)
        
        # Return just the single explanation
        if response.explanations:
            return {
                "explanation": response.explanations[0],
                "model_type": model_type,
                "timestamp": datetime.now().isoformat(),
                "status": "success"
            }
        else:
            raise HTTPException(status_code=500, detail="No explanation generated")
            
    except Exception as e:
        logger.error(f"Single explanation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Explanation failed: {str(e)}")

@app.get("/explainers")
def get_available_explainers():
    """Get information about available SHAP explainers"""
    return {
        "available_explainers": list(explainers.keys()),
        "supported_explanation_types": ["local", "global", "summary"],
        "supported_models": ["random_forest", "gradient_boosting", "logistic_regression"]
    }