from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, List
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Auth Service", description="Service d'authentification et gestion des utilisateurs")

# Configuration JWT
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Configuration base de données
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:pass@db:5432/dropout_db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Configuration sécurité
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Modèles de base de données
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, default="Enseignant")  # Administrateur, Enseignant, Conseiller
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

# Créer les tables
Base.metadata.create_all(bind=engine)

# Modèles Pydantic
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: Optional[str] = "Enseignant"

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user: UserResponse

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

# Utilitaires de sécurité
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username, role=payload.get("role"))
    except JWTError:
        raise credentials_exception
    
    user = get_user_by_username(db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)):
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def require_role(required_roles: List[str]):
    def role_checker(current_user: User = Depends(get_current_active_user)):
        if current_user.role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker

# Endpoints
@app.get("/")
def read_root():
    return {"message": "Auth Service is running", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "auth-service"}

@app.post("/api/auth/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """FR-AUTH-001: Inscription d'un utilisateur"""
    try:
        # Vérifier si l'utilisateur existe déjà
        db_user = get_user_by_username(db, username=user.username)
        if db_user:
            raise HTTPException(status_code=400, detail="Username already registered")
        
        db_user = get_user_by_email(db, email=user.email)
        if db_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Valider le rôle
        valid_roles = ["Administrateur", "Enseignant", "Conseiller"]
        if user.role not in valid_roles:
            raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of: {valid_roles}")
        
        # Créer l'utilisateur
        hashed_password = get_password_hash(user.password)
        db_user = User(
            username=user.username,
            email=user.email,
            hashed_password=hashed_password,
            role=user.role
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        logger.info(f"User registered: {user.username} with role {user.role}")
        return db_user
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(status_code=500, detail="Registration failed")

@app.post("/api/auth/login", response_model=Token)
def login_user(user_credentials: UserLogin, db: Session = Depends(get_db)):
    """FR-AUTH-002: Connexion d'un utilisateur"""
    try:
        user = authenticate_user(db, user_credentials.username, user_credentials.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Mettre à jour la dernière connexion
        user.last_login = datetime.utcnow()
        db.commit()
        
        # Créer le token JWT
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username, "role": user.role}, 
            expires_delta=access_token_expires
        )
        
        logger.info(f"User logged in: {user.username}")
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": user
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail="Login failed")

@app.post("/api/auth/refresh", response_model=Token)
def refresh_token(current_user: User = Depends(get_current_active_user)):
    """Rafraîchir le token JWT"""
    try:
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": current_user.username, "role": current_user.role}, 
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": current_user
        }
        
    except Exception as e:
        logger.error(f"Token refresh error: {str(e)}")
        raise HTTPException(status_code=500, detail="Token refresh failed")

@app.get("/api/auth/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """Obtenir les informations de l'utilisateur connecté"""
    return current_user

@app.post("/api/auth/logout")
def logout_user(current_user: User = Depends(get_current_active_user)):
    """FR-AUTH-006: Déconnexion d'un utilisateur"""
    # Dans une implémentation complète, on pourrait blacklister le token
    logger.info(f"User logged out: {current_user.username}")
    return {"message": "Successfully logged out"}

# Gestion des utilisateurs (Admin uniquement)
@app.get("/api/auth/users", response_model=List[UserResponse])
def get_all_users(
    skip: int = 0, 
    limit: int = 100,
    current_user: User = Depends(require_role(["Administrateur"])),
    db: Session = Depends(get_db)
):
    """FR-AUTH-004: Lister tous les utilisateurs (Admin uniquement)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@app.get("/api/auth/users/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(require_role(["Administrateur"])),
    db: Session = Depends(get_db)
):
    """Obtenir un utilisateur par ID (Admin uniquement)"""
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/api/auth/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(require_role(["Administrateur"])),
    db: Session = Depends(get_db)
):
    """FR-AUTH-004: Modifier un utilisateur (Admin uniquement)"""
    try:
        db_user = db.query(User).filter(User.id == user_id).first()
        if db_user is None:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Mettre à jour les champs fournis
        update_data = user_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_user, key, value)
        
        db.commit()
        db.refresh(db_user)
        
        logger.info(f"User updated: {db_user.username} by {current_user.username}")
        return db_user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"User update error: {str(e)}")
        raise HTTPException(status_code=500, detail="User update failed")

@app.delete("/api/auth/users/{user_id}")
def delete_user(
    user_id: int,
    current_user: User = Depends(require_role(["Administrateur"])),
    db: Session = Depends(get_db)
):
    """FR-AUTH-004: Supprimer un utilisateur (Admin uniquement)"""
    try:
        db_user = db.query(User).filter(User.id == user_id).first()
        if db_user is None:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Empêcher la suppression de son propre compte
        if db_user.id == current_user.id:
            raise HTTPException(status_code=400, detail="Cannot delete your own account")
        
        db.delete(db_user)
        db.commit()
        
        logger.info(f"User deleted: {db_user.username} by {current_user.username}")
        return {"message": "User deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"User deletion error: {str(e)}")
        raise HTTPException(status_code=500, detail="User deletion failed")

@app.put("/api/auth/users/{user_id}/role", response_model=UserResponse)
def update_user_role(
    user_id: int,
    new_role: str,
    current_user: User = Depends(require_role(["Administrateur"])),
    db: Session = Depends(get_db)
):
    """FR-AUTH-005: Gérer les rôles des utilisateurs (Admin uniquement)"""
    try:
        valid_roles = ["Administrateur", "Enseignant", "Conseiller"]
        if new_role not in valid_roles:
            raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of: {valid_roles}")
        
        db_user = db.query(User).filter(User.id == user_id).first()
        if db_user is None:
            raise HTTPException(status_code=404, detail="User not found")
        
        old_role = db_user.role
        db_user.role = new_role
        db.commit()
        db.refresh(db_user)
        
        logger.info(f"User role updated: {db_user.username} from {old_role} to {new_role} by {current_user.username}")
        return db_user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Role update error: {str(e)}")
        raise HTTPException(status_code=500, detail="Role update failed")

@app.get("/api/auth/roles")
def get_available_roles():
    """Obtenir la liste des rôles disponibles"""
    return {
        "roles": [
            {
                "name": "Administrateur",
                "description": "Accès complet au système, gestion des utilisateurs et configuration"
            },
            {
                "name": "Enseignant", 
                "description": "Gestion des élèves, consultation des prédictions et alertes"
            },
            {
                "name": "Conseiller",
                "description": "Accès aux statistiques, rapports et accompagnement des élèves"
            }
        ]
    }

# Initialisation des données par défaut
@app.post("/api/auth/init-admin")
def create_default_admin(db: Session = Depends(get_db)):
    """Créer un administrateur par défaut si aucun n'existe"""
    try:
        # Vérifier s'il existe déjà un administrateur
        admin_exists = db.query(User).filter(User.role == "Administrateur").first()
        if admin_exists:
            return {"message": "Admin already exists"}
        
        # Créer l'administrateur par défaut
        hashed_password = get_password_hash("admin123")
        admin_user = User(
            username="admin",
            email="admin@school.edu",
            hashed_password=hashed_password,
            role="Administrateur"
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        logger.info("Default admin created")
        return {"message": "Default admin created successfully", "username": "admin", "password": "admin123"}
        
    except Exception as e:
        logger.error(f"Admin creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Admin creation failed")