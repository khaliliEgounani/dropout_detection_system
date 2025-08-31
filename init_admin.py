#!/usr/bin/env python3
"""
Script d'initialisation de l'administrateur par défaut
"""

import requests
import json
import time
import sys

def init_admin():
    """Initialise l'administrateur par défaut"""
    
    # Configuration
    AUTH_SERVICE_URL = "http://localhost:8001"
    MAX_RETRIES = 30
    RETRY_DELAY = 2
    
    print("🚀 Initialisation de l'administrateur par défaut...")
    print(f"📡 URL du service d'authentification: {AUTH_SERVICE_URL}")
    
    # Attendre que le service soit disponible
    print("⏳ Attente que le service d'authentification soit disponible...")
    
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(f"{AUTH_SERVICE_URL}/health", timeout=5)
            if response.status_code == 200:
                print("✅ Service d'authentification disponible")
                break
        except requests.exceptions.RequestException:
            if attempt < MAX_RETRIES - 1:
                print(f"⏳ Tentative {attempt + 1}/{MAX_RETRIES} - Service non disponible, nouvelle tentative dans {RETRY_DELAY}s...")
                time.sleep(RETRY_DELAY)
            else:
                print("❌ Impossible de se connecter au service d'authentification")
                return False
    
    # Créer l'administrateur par défaut
    print("👤 Création de l'administrateur par défaut...")
    
    try:
        response = requests.post(
            f"{AUTH_SERVICE_URL}/api/auth/init-admin",
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Administrateur créé avec succès!")
            print(f"   👤 Nom d'utilisateur: {result.get('username', 'admin')}")
            print(f"   🔑 Mot de passe: {result.get('password', 'admin123')}")
            print(f"   📧 Email: admin@school.edu")
            print(f"   🏷️  Rôle: Administrateur")
            return True
        else:
            print(f"❌ Erreur lors de la création de l'administrateur: {response.status_code}")
            print(f"   📄 Réponse: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur de connexion: {e}")
        return False

def create_sample_users():
    """Crée des utilisateurs d'exemple pour les tests"""
    
    AUTH_SERVICE_URL = "http://localhost:8001"
    
    sample_users = [
        {
            "username": "enseignant1",
            "email": "enseignant1@school.edu",
            "password": "password123",
            "role": "Enseignant"
        },
        {
            "username": "conseiller1", 
            "email": "conseiller1@school.edu",
            "password": "password123",
            "role": "Conseiller"
        },
        {
            "username": "enseignant2",
            "email": "enseignant2@school.edu", 
            "password": "password123",
            "role": "Enseignant"
        }
    ]
    
    print("\n👥 Création d'utilisateurs d'exemple...")
    
    for user in sample_users:
        try:
            response = requests.post(
                f"{AUTH_SERVICE_URL}/api/auth/register",
                headers={"Content-Type": "application/json"},
                json=user,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ {user['username']} ({user['role']}) créé avec succès")
            else:
                print(f"⚠️  {user['username']}: {response.json().get('detail', 'Erreur inconnue')}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Erreur lors de la création de {user['username']}: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("🎓 EduTrack - Initialisation du système")
    print("=" * 60)
    
    # Initialiser l'administrateur
    if init_admin():
        print("\n" + "=" * 60)
        
        # Demander si on veut créer des utilisateurs d'exemple
        try:
            create_samples = input("Voulez-vous créer des utilisateurs d'exemple ? (o/n): ").lower().strip()
            if create_samples in ['o', 'oui', 'y', 'yes']:
                create_sample_users()
        except KeyboardInterrupt:
            print("\n\n👋 Initialisation terminée")
            sys.exit(0)
        
        print("\n🎉 Initialisation terminée avec succès!")
        print("\n📋 Comptes disponibles:")
        print("   👤 admin / admin123 (Administrateur)")
        print("   👤 enseignant1 / password123 (Enseignant)")
        print("   👤 conseiller1 / password123 (Conseiller)")
        print("   👤 enseignant2 / password123 (Enseignant)")
        
    else:
        print("\n❌ Échec de l'initialisation")
        sys.exit(1)
