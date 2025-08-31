# Structure du Projet - Système de Détection d'Abandon Scolaire

## 📁 **Structure Finale du Projet**

```
dropout_detection_system/
├── 📄 docker-compose.yml          # Configuration Docker principale
├── 📄 README.md                   # Documentation principale du projet
├── 📄 init_admin.py               # Script d'initialisation de la base de données
├── 📄 init_admin.ps1              # Script PowerShell d'initialisation
├── 📁 .git/                       # Contrôle de version Git
├── 📁 frontend/                   # Application React
├── 📁 gateway/                    # Configuration Nginx
├── 📁 images/                     # Images et logos
├── 📁 model_service/              # Service de modèle IA
├── 📁 dashboard_service/           # Service de tableau de bord
├── 📁 monitoring/                 # Prometheus et Grafana
├── 📁 auth_service/               # Service d'authentification
├── 📁 shared/                     # Modèles et utilitaires partagés
├── 📁 alert_service/              # Service d'alertes
├── 📁 shap_service/               # Service d'explication IA
├── 📁 preprocess_service/         # Service de prétraitement
└── 📁 data_service/               # Service de gestion des données
```

## 🚀 **Services Principaux**

### **Frontend (React)**
- Interface utilisateur moderne
- Dashboard interactif
- Gestion des élèves et prédictions

### **Services Backend**
- **Auth Service** : Authentification et gestion des utilisateurs
- **Data Service** : CRUD des élèves et statistiques
- **Model Service** : Prédictions d'abandon IA
- **Preprocess Service** : Nettoyage et préparation des données
- **Alert Service** : Système d'alertes
- **SHAP Service** : Explication des prédictions IA

### **Infrastructure**
- **Gateway Nginx** : Point d'entrée unique (port 8000)
- **PostgreSQL** : Base de données principale
- **Monitoring** : Prometheus + Grafana

## 🔧 **Configuration des Ports**

- **Port 8000** : Point d'accès principal (Gateway + Frontend)
- **Port 8001** : Service d'authentification
- **Port 8002** : Service de données
- **Port 8003** : Service de modèle IA
- **Port 8004** : Service de prétraitement
- **Port 5432** : Base de données PostgreSQL
- **Port 9090** : Prometheus
- **Port 3001** : Grafana

## 📋 **Fichiers Supprimés (Nettoyage)**

### **Fichiers de Test**
- `test_api.html`
- `test_services.ps1`
- `test_services.sh`
- `test_system.py`

### **Fichiers de Déploiement**
- `deploy.bat`
- `deploy.sh`
- `deploy.ps1`

### **Documentation Redondante**
- `DEPENDENCIES_SUMMARY.md`
- `DEPLOYMENT_GUIDE.md`
- `CONFORMITE_CAHIER_CHARGES.md`
- `cahier_charges.md`

### **Fichiers de Données**
- `sample_dataset.csv`
- `dataset.csv`
- `reference IA BASED DROPOUT DETECTION.pdf`

### **Environnements Virtuels**
- `venv/`
- `.venv/`
- `.vscode/`

## ✅ **Avantages du Nettoyage**

1. **Structure claire** - Plus facile à naviguer
2. **Moins de confusion** - Fichiers essentiels uniquement
3. **Maintenance simplifiée** - Moins de fichiers à gérer
4. **Déploiement propre** - Configuration Docker optimisée
5. **Documentation focalisée** - README principal uniquement

## 🎯 **Utilisation**

1. **Démarrer le système** : `docker-compose up -d`
2. **Accéder à la plateforme** : `http://localhost:8000`
3. **Initialiser la base** : `./init_admin.ps1`
4. **Arrêter le système** : `docker-compose down`

## 📚 **Documentation**

- **README.md** : Guide principal d'utilisation
- **init_admin.py** : Script d'initialisation de la base de données
- **docker-compose.yml** : Configuration des services
