from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Float, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import requests
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Dashboard Service", description="Service de dashboard et gestion des données")

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:pass@db:5432/dropout_db")
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8000")
MODEL_SERVICE_URL = os.getenv("MODEL_SERVICE_URL", "http://model-service:8000")
DATA_SERVICE_URL = os.getenv("DATA_SERVICE_URL", "http://data-service:8000")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modèles de base de données
class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, unique=True, index=True, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, nullable=True)
    age = Column(Integer, nullable=True)
    gender = Column(String, nullable=True)
    grade = Column(String, nullable=True)
    school = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, nullable=False)
    prediction_date = Column(DateTime, default=datetime.utcnow)
    dropout_probability = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)  # Faible, Moyen, Élevé
    confidence_score = Column(Float, nullable=True)
    features_used = Column(Text, nullable=True)  # JSON string
    created_by = Column(String, nullable=True)

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, nullable=False)
    alert_type = Column(String, nullable=False)  # Prédiction, Comportement, Performance
    severity = Column(String, nullable=False)  # Faible, Moyen, Élevé, Critique
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(String, nullable=True)

# Créer les tables
Base.metadata.create_all(bind=engine)

# Modèles Pydantic
class StudentCreate(BaseModel):
    student_id: str
    first_name: str
    last_name: str
    email: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    grade: Optional[str] = None
    school: Optional[str] = None

class StudentUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    grade: Optional[str] = None
    school: Optional[str] = None

class StudentResponse(BaseModel):
    id: int
    student_id: str
    first_name: str
    last_name: str
    email: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    grade: Optional[str] = None
    school: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class PredictionResponse(BaseModel):
    id: int
    student_id: str
    prediction_date: datetime
    dropout_probability: float
    risk_level: str
    confidence_score: Optional[float] = None
    features_used: Optional[str] = None
    created_by: Optional[str] = None
    
    class Config:
        from_attributes = True

class AlertResponse(BaseModel):
    id: int
    student_id: str
    alert_type: str
    severity: str
    message: str
    created_at: datetime
    is_resolved: bool
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None
    
    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    total_students: int
    high_risk_students: int
    medium_risk_students: int
    low_risk_students: int
    active_alerts: int
    predictions_this_month: int
    dropout_rate: float

# Utilitaires
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def verify_token(token: str) -> Dict[str, Any]:
    """Vérifier le token JWT avec le service d'authentification"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{AUTH_SERVICE_URL}/api/auth/me", headers=headers)
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=401, detail="Invalid token")
    except requests.RequestException as e:
        logger.error(f"Auth service error: {str(e)}")
        raise HTTPException(status_code=500, detail="Authentication service unavailable")

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    """Obtenir l'utilisateur actuel"""
    return verify_token(credentials.credentials)

# Endpoints du Dashboard
@app.get("/")
def read_root():
    return {"message": "Dashboard Service is running", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "dashboard-service"}

@app.get("/api/dashboard/stats", response_model=DashboardStats)
def get_dashboard_stats(
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtenir les statistiques du dashboard"""
    try:
        # Compter les étudiants
        total_students = db.query(Student).count()
        
        # Compter les prédictions par niveau de risque
        high_risk = db.query(Prediction).filter(Prediction.risk_level == "Élevé").count()
        medium_risk = db.query(Prediction).filter(Prediction.risk_level == "Moyen").count()
        low_risk = db.query(Prediction).filter(Prediction.risk_level == "Faible").count()
        
        # Compter les alertes actives
        active_alerts = db.query(Alert).filter(Alert.is_resolved == False).count()
        
        # Prédictions ce mois-ci
        this_month = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        predictions_this_month = db.query(Prediction).filter(
            Prediction.prediction_date >= this_month
        ).count()
        
        # Calculer le taux de décrochage (exemple)
        dropout_rate = (high_risk / total_students * 100) if total_students > 0 else 0
        
        return DashboardStats(
            total_students=total_students,
            high_risk_students=high_risk,
            medium_risk_students=medium_risk,
            low_risk_students=low_risk,
            active_alerts=active_alerts,
            predictions_this_month=predictions_this_month,
            dropout_rate=dropout_rate
        )
        
    except Exception as e:
        logger.error(f"Stats error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get dashboard stats")

@app.get("/api/dashboard/students", response_model=List[StudentResponse])
def get_students(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lister les étudiants avec pagination et recherche"""
    try:
        query = db.query(Student)
        
        if search:
            query = query.filter(
                (Student.first_name.ilike(f"%{search}%")) |
                (Student.last_name.ilike(f"%{search}%")) |
                (Student.student_id.ilike(f"%{search}%"))
            )
        
        students = query.offset(skip).limit(limit).all()
        return students
        
    except Exception as e:
        logger.error(f"Students list error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get students")

@app.get("/api/dashboard/students/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: str,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtenir un étudiant par ID"""
    try:
        student = db.query(Student).filter(Student.student_id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        return student
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Student get error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get student")

@app.post("/api/dashboard/students", response_model=StudentResponse)
def create_student(
    student: StudentCreate,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Créer un nouvel étudiant"""
    try:
        # Vérifier si l'étudiant existe déjà
        existing_student = db.query(Student).filter(Student.student_id == student.student_id).first()
        if existing_student:
            raise HTTPException(status_code=400, detail="Student ID already exists")
        
        db_student = Student(**student.dict())
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        
        logger.info(f"Student created: {student.student_id} by {current_user.get('username')}")
        return db_student
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Student creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create student")

@app.put("/api/dashboard/students/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: str,
    student_update: StudentUpdate,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mettre à jour un étudiant"""
    try:
        db_student = db.query(Student).filter(Student.student_id == student_id).first()
        if not db_student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Mettre à jour les champs fournis
        update_data = student_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_student, key, value)
        
        db_student.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_student)
        
        logger.info(f"Student updated: {student_id} by {current_user.get('username')}")
        return db_student
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Student update error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update student")

@app.delete("/api/dashboard/students/{student_id}")
def delete_student(
    student_id: str,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Supprimer un étudiant"""
    try:
        db_student = db.query(Student).filter(Student.student_id == student_id).first()
        if not db_student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        db.delete(db_student)
        db.commit()
        
        logger.info(f"Student deleted: {student_id} by {current_user.get('username')}")
        return {"message": "Student deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Student deletion error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete student")

@app.get("/api/dashboard/predictions", response_model=List[PredictionResponse])
def get_predictions(
    skip: int = 0,
    limit: int = 100,
    student_id: Optional[str] = None,
    risk_level: Optional[str] = None,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lister les prédictions avec filtres"""
    try:
        query = db.query(Prediction)
        
        if student_id:
            query = query.filter(Prediction.student_id == student_id)
        
        if risk_level:
            query = query.filter(Prediction.risk_level == risk_level)
        
        predictions = query.order_by(Prediction.prediction_date.desc()).offset(skip).limit(limit).all()
        return predictions
        
    except Exception as e:
        logger.error(f"Predictions list error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get predictions")

@app.post("/api/dashboard/predictions/{student_id}")
def create_prediction(
    student_id: str,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Créer une nouvelle prédiction pour un étudiant"""
    try:
        # Vérifier que l'étudiant existe
        student = db.query(Student).filter(Student.student_id == student_id).first()
        if not student:
            raise HTTPException(status_code=404, detail="Student not found")
        
        # Appeler le service de modèle pour la prédiction
        try:
            model_response = requests.post(
                f"{MODEL_SERVICE_URL}/api/predict",
                json={"student_id": student_id}
            )
            
            if model_response.status_code == 200:
                prediction_data = model_response.json()
                
                # Créer la prédiction en base
                db_prediction = Prediction(
                    student_id=student_id,
                    dropout_probability=prediction_data.get("dropout_probability", 0.0),
                    risk_level=prediction_data.get("risk_level", "Faible"),
                    confidence_score=prediction_data.get("confidence_score"),
                    features_used=str(prediction_data.get("features", {})),
                    created_by=current_user.get("username")
                )
                
                db.add(db_prediction)
                db.commit()
                db.refresh(db_prediction)
                
                logger.info(f"Prediction created for student {student_id} by {current_user.get('username')}")
                return db_prediction
            else:
                raise HTTPException(status_code=500, detail="Model service error")
                
        except requests.RequestException as e:
            logger.error(f"Model service error: {str(e)}")
            raise HTTPException(status_code=500, detail="Model service unavailable")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create prediction")

@app.get("/api/dashboard/alerts", response_model=List[AlertResponse])
def get_alerts(
    skip: int = 0,
    limit: int = 100,
    student_id: Optional[str] = None,
    severity: Optional[str] = None,
    is_resolved: Optional[bool] = None,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lister les alertes avec filtres"""
    try:
        query = db.query(Alert)
        
        if student_id:
            query = query.filter(Alert.student_id == student_id)
        
        if severity:
            query = query.filter(Alert.severity == severity)
        
        if is_resolved is not None:
            query = query.filter(Alert.is_resolved == is_resolved)
        
        alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
        return alerts
        
    except Exception as e:
        logger.error(f"Alerts list error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get alerts")

@app.put("/api/dashboard/alerts/{alert_id}/resolve")
def resolve_alert(
    alert_id: int,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Marquer une alerte comme résolue"""
    try:
        db_alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not db_alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        db_alert.is_resolved = True
        db_alert.resolved_at = datetime.utcnow()
        db_alert.resolved_by = current_user.get("username")
        
        db.commit()
        db.refresh(db_alert)
        
        logger.info(f"Alert resolved: {alert_id} by {current_user.get('username')}")
        return {"message": "Alert resolved successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Alert resolution error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to resolve alert")

@app.get("/api/dashboard/reports/risk-distribution")
def get_risk_distribution(
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtenir la distribution des risques"""
    try:
        # Compter les prédictions par niveau de risque
        high_risk = db.query(Prediction).filter(Prediction.risk_level == "Élevé").count()
        medium_risk = db.query(Prediction).filter(Prediction.risk_level == "Moyen").count()
        low_risk = db.query(Prediction).filter(Prediction.risk_level == "Faible").count()
        
        total = high_risk + medium_risk + low_risk
        
        return {
            "distribution": {
                "high_risk": {"count": high_risk, "percentage": (high_risk/total*100) if total > 0 else 0},
                "medium_risk": {"count": medium_risk, "percentage": (medium_risk/total*100) if total > 0 else 0},
                "low_risk": {"count": low_risk, "percentage": (low_risk/total*100) if total > 0 else 0}
            },
            "total_predictions": total
        }
        
    except Exception as e:
        logger.error(f"Risk distribution error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get risk distribution")

@app.get("/api/dashboard/reports/monthly-predictions")
def get_monthly_predictions(
    year: int,
    current_user: Dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Obtenir les prédictions par mois pour une année donnée"""
    try:
        monthly_data = []
        
        for month in range(1, 13):
            start_date = datetime(year, month, 1)
            if month == 12:
                end_date = datetime(year + 1, 1, 1)
            else:
                end_date = datetime(year, month + 1, 1)
            
            count = db.query(Prediction).filter(
                Prediction.prediction_date >= start_date,
                Prediction.prediction_date < end_date
            ).count()
            
            monthly_data.append({
                "month": month,
                "month_name": start_date.strftime("%B"),
                "predictions_count": count
            })
        
        return {"year": year, "monthly_data": monthly_data}
        
    except Exception as e:
        logger.error(f"Monthly predictions error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get monthly predictions")
