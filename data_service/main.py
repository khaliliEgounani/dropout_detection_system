from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Date, Float, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from typing import Optional, List
from datetime import datetime
import os
import requests
import logging

# Configuration de la base de données
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:pass@db:5432/dropout_db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Définition du modèle de table pour les étudiants (complet)
class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    age = Column(Integer)
    gender = Column(String)
    grade_level = Column(String)
    attendance_rate = Column(Float)
    gpa = Column(Float)
    absences = Column(Integer)
    parent_education = Column(String)
    socioeconomic_status = Column(String)
    extracurricular_activities = Column(Integer)
    study_hours_per_week = Column(Float)
    previous_failures = Column(Integer)
    family_support = Column(String)
    internet_access = Column(String)
    transportation = Column(String)
    health_issues = Column(String)
    behavioral_issues = Column(String)
    academic_goals = Column(Text)
    dropout_risk = Column(Float)
    last_updated = Column(String)

# Créer les tables si elles n'existent pas
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models pour la validation des données d'entrée
class StudentCreate(BaseModel):
    name: str
    age: int
    gender: Optional[str] = None
    grade_level: str
    attendance_rate: Optional[float] = None
    gpa: Optional[float] = None
    absences: Optional[int] = 0
    parent_education: Optional[str] = None
    socioeconomic_status: Optional[str] = None
    extracurricular_activities: Optional[int] = 0
    study_hours_per_week: Optional[float] = None
    previous_failures: Optional[int] = 0
    family_support: Optional[str] = None
    internet_access: Optional[str] = None
    transportation: Optional[str] = None
    health_issues: Optional[str] = None
    behavioral_issues: Optional[str] = None
    academic_goals: Optional[str] = None
    dropout_risk: Optional[float] = None

class StudentUpdate(BaseModel):
    name: Optional[str] = None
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
    dropout_risk: Optional[float] = None

class StudentResponse(StudentCreate):
    id: int
    last_updated: Optional[str] = None
    class Config:
        from_attributes = True # ou orm_mode = True pour Pydantic < v2

class StudentFilter(BaseModel):
    grade_level: Optional[str] = None
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    min_gpa: Optional[float] = None
    max_gpa: Optional[float] = None
    min_attendance: Optional[float] = None
    max_attendance: Optional[float] = None
    risk_threshold: Optional[float] = None
    gender: Optional[str] = None

@app.on_event("startup")
async def startup_event():
    print("Data Service started and connected to DB.")

@app.get("/")
def read_root():
    return {"message": "Data Service is running", "version": "1.0.0"}

@app.post("/students/", response_model=StudentResponse)
def create_student(student: StudentCreate):
    db = SessionLocal()
    try:
        # Create student with all fields
        db_student = Student(
            name=student.name,
            age=student.age,
            gender=student.gender,
            grade_level=student.grade_level,
            attendance_rate=student.attendance_rate,
            gpa=student.gpa,
            absences=student.absences,
            parent_education=student.parent_education,
            socioeconomic_status=student.socioeconomic_status,
            extracurricular_activities=student.extracurricular_activities,
            study_hours_per_week=student.study_hours_per_week,
            previous_failures=student.previous_failures,
            family_support=student.family_support,
            internet_access=student.internet_access,
            transportation=student.transportation,
            health_issues=student.health_issues,
            behavioral_issues=student.behavioral_issues,
            academic_goals=student.academic_goals,
            dropout_risk=student.dropout_risk,
            last_updated=datetime.now().isoformat()
        )
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        
        # Update student's dropout risk based on prediction
        student_data = {
            "student_id": db_student.id,
            "age": db_student.age,
            "gender": db_student.gender,
            "grade_level": db_student.grade_level,
            "attendance_rate": db_student.attendance_rate,
            "gpa": db_student.gpa,
            "absences": db_student.absences,
            "parent_education": db_student.parent_education,
            "socioeconomic_status": db_student.socioeconomic_status,
            "extracurricular_activities": db_student.extracurricular_activities,
            "study_hours_per_week": db_student.study_hours_per_week,
            "previous_failures": db_student.previous_failures,
            "family_support": db_student.family_support,
            "internet_access": db_student.internet_access,
            "transportation": db_student.transportation
        }
        update_student_risk(db_student.id, student_data)
        
        # Refresh the student data to get the updated risk
        db.refresh(db_student)
        return db_student
    finally:
        db.close()

@app.get("/students/{student_id}", response_model=StudentResponse)
def read_student(student_id: int):
    db = SessionLocal()
    student = db.query(Student).filter(Student.id == student_id).first()
    db.close()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@app.get("/students/", response_model=list[StudentResponse])
def read_all_students():
    db = SessionLocal()
    students = db.query(Student).all()
    db.close()
    return students

@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, student: StudentUpdate):
    db = SessionLocal()
    try:
        db_student = db.query(Student).filter(Student.id == student_id).first()
        if db_student is None:
            raise HTTPException(status_code=404, detail="Student not found")

        # Update only provided fields
        update_data = student.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_student, key, value)
        
        # Update timestamp
        db_student.last_updated = datetime.now().isoformat()

        db.commit()
        db.refresh(db_student)
        
        # Update student's dropout risk based on prediction
        student_data = {
            "student_id": db_student.id,
            "age": db_student.age,
            "gender": db_student.gender,
            "grade_level": db_student.grade_level,
            "attendance_rate": db_student.attendance_rate,
            "gpa": db_student.gpa,
            "absences": db_student.absences,
            "parent_education": db_student.parent_education,
            "socioeconomic_status": db_student.socioeconomic_status,
            "extracurricular_activities": db_student.extracurricular_activities,
            "study_hours_per_week": db_student.study_hours_per_week,
            "previous_failures": db_student.previous_failures,
            "family_support": db_student.family_support,
            "internet_access": db_student.internet_access,
            "transportation": db_student.transportation
        }
        update_student_risk(db_student.id, student_data)
        
        # Refresh the student data to get the updated risk
        db.refresh(db_student)
        return db_student
    finally:
        db.close()

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    db = SessionLocal()
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if db_student is None:
        db.close()
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(db_student)
    db.commit()
    db.close()
    return {"message": "Student deleted successfully"}

def get_student_prediction(student_data):
    """
    Call the model service to get a dropout prediction for a student
    """
    try:
        # Prepare the data for the model service
        model_service_url = "http://model_service:8000"
        model_payload = {
            "students": [student_data],
            "model_type": "random_forest"
        }
        
        # Make the request to the model service
        model_response = requests.post(f"{model_service_url}/predict", json=model_payload, timeout=30)
        model_response.raise_for_status()
        
        # Parse the model response
        model_result = model_response.json()
        if model_result.get("predictions") and len(model_result["predictions"]) > 0:
            return model_result["predictions"][0].get("dropout_risk")
        return None
    except Exception as e:
        logging.error(f"Error getting prediction for student: {str(e)}")
        return None

def update_student_risk(student_id, student_data):
    """
    Update a student's dropout risk based on model prediction
    """
    db = SessionLocal()
    try:
        db_student = db.query(Student).filter(Student.id == student_id).first()
        if db_student is None:
            return
        
        # Get prediction from model service
        dropout_risk = get_student_prediction(student_data)
        
        # Update the student's dropout risk if we got a prediction
        if dropout_risk is not None:
            db_student.dropout_risk = dropout_risk
            db_student.last_updated = datetime.now().isoformat()
            db.commit()
            db.refresh(db_student)
    except Exception as e:
        logging.error(f"Error updating student risk: {str(e)}")
    finally:
        db.close()