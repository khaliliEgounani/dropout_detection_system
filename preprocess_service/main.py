from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
import logging
from typing import List, Dict, Any, Optional
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Preprocess Service", description="Data preprocessing for dropout prediction")

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class StudentData(BaseModel):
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
    internet_access: Optional[bool] = None
    transportation: Optional[str] = None

class PreprocessRequest(BaseModel):
    students: List[StudentData]
    target_column: Optional[str] = "dropout_risk"

class PreprocessResponse(BaseModel):
    processed_data: List[Dict[str, Any]]
    feature_names: List[str]
    preprocessing_info: Dict[str, Any]
    status: str

# Global preprocessing components
scaler = StandardScaler()
label_encoders = {}
imputer = SimpleImputer(strategy='median')

@app.get("/")
def read_root():
    return {"message": "Preprocess Service is running", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "preprocess-service"}

@app.post("/preprocess", response_model=PreprocessResponse)
def preprocess_data(request: PreprocessRequest):
    """
    Preprocess student data for machine learning model training/prediction
    """
    try:
        logger.info(f"Preprocessing {len(request.students)} student records")
        
        # Convert to DataFrame
        df = pd.DataFrame([student.dict() for student in request.students])
        
        if df.empty:
            raise HTTPException(status_code=400, detail="No data provided")
        
        # Store original columns
        original_columns = df.columns.tolist()
        
        # Handle missing values
        df = handle_missing_values(df)
        
        # Feature engineering
        df = create_features(df)
        
        # Encode categorical variables
        df = encode_categorical_features(df)
        
        # Scale numerical features
        df = scale_numerical_features(df)
        
        # Prepare response
        processed_records = df.to_dict('records')
        feature_names = df.columns.tolist()
        
        preprocessing_info = {
            "original_features": len(original_columns),
            "processed_features": len(feature_names),
            "records_processed": len(processed_records),
            "missing_values_handled": True,
            "categorical_encoding": "label_encoding",
            "numerical_scaling": "standard_scaling"
        }
        
        logger.info(f"Successfully preprocessed data: {preprocessing_info}")
        
        return PreprocessResponse(
            processed_data=processed_records,
            feature_names=feature_names,
            preprocessing_info=preprocessing_info,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Preprocessing error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Preprocessing failed: {str(e)}")

def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Handle missing values in the dataset"""
    # Fill missing categorical values with mode
    categorical_columns = df.select_dtypes(include=['object']).columns
    for col in categorical_columns:
        if df[col].isnull().any():
            mode_value = df[col].mode().iloc[0] if not df[col].mode().empty else 'unknown'
            df[col].fillna(mode_value, inplace=True)
    
    # Fill missing numerical values with median
    numerical_columns = df.select_dtypes(include=[np.number]).columns
    for col in numerical_columns:
        if df[col].isnull().any():
            median_value = df[col].median()
            df[col].fillna(median_value, inplace=True)
    
    return df

def create_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create new features from existing data"""
    # Risk score based on multiple factors
    if 'attendance_rate' in df.columns and 'gpa' in df.columns:
        df['academic_risk_score'] = (
            (1 - df['attendance_rate'] / 100) * 0.4 +
            (1 - df['gpa'] / 4.0) * 0.6
        )
    
    # Age group categorization
    if 'age' in df.columns:
        df['age_group'] = pd.cut(df['age'],
                                bins=[0, 14, 16, 18, 25],
                                labels=['young', 'mid_teen', 'late_teen', 'adult'])
    
    # Study intensity
    if 'study_hours_per_week' in df.columns:
        df['study_intensity'] = pd.cut(df['study_hours_per_week'],
                                     bins=[0, 5, 15, 25, 100],
                                     labels=['low', 'medium', 'high', 'very_high'])
    
    # Family support score
    if 'parent_education' in df.columns and 'family_support' in df.columns:
        education_score = df['parent_education'].map({
            'none': 0, 'primary': 1, 'secondary': 2, 'higher': 3
        }).fillna(1)
        
        support_score = df['family_support'].map({
            'low': 0, 'medium': 1, 'high': 2
        }).fillna(1)
        
        df['family_support_score'] = education_score + support_score
    
    return df

def encode_categorical_features(df: pd.DataFrame) -> pd.DataFrame:
    """Encode categorical features using label encoding"""
    categorical_columns = df.select_dtypes(include=['object', 'category']).columns
    
    for col in categorical_columns:
        if col not in label_encoders:
            label_encoders[col] = LabelEncoder()
            df[col] = label_encoders[col].fit_transform(df[col].astype(str))
        else:
            # Handle unseen categories
            unique_values = set(df[col].unique())
            known_values = set(label_encoders[col].classes_)
            new_values = unique_values - known_values
            
            if new_values:
                # Add new categories to the encoder
                all_values = list(known_values) + list(new_values)
                label_encoders[col].classes_ = np.array(all_values)
            
            df[col] = label_encoders[col].transform(df[col].astype(str))
    
    return df

def scale_numerical_features(df: pd.DataFrame) -> pd.DataFrame:
    """Scale numerical features using standard scaling"""
    numerical_columns = df.select_dtypes(include=[np.number]).columns
    
    if len(numerical_columns) > 0:
        df[numerical_columns] = scaler.fit_transform(df[numerical_columns])
    
    return df

@app.get("/preprocessing-info")
def get_preprocessing_info():
    """Get information about current preprocessing configuration"""
    return {
        "scalers": {
            "numerical": "StandardScaler",
            "features_scaled": scaler.n_features_in_ if hasattr(scaler, 'n_features_in_') else 0
        },
        "encoders": {
            "categorical_features": len(label_encoders),
            "encoding_method": "LabelEncoder"
        },
        "feature_engineering": [
            "academic_risk_score",
            "age_group",
            "study_intensity",
            "family_support_score"
        ]
    }

@app.post("/reset-preprocessing")
def reset_preprocessing():
    """Reset all preprocessing components"""
    global scaler, label_encoders, imputer
    scaler = StandardScaler()
    label_encoders = {}
    imputer = SimpleImputer(strategy='median')
    
    return {"message": "Preprocessing components reset successfully"}