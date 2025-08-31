# Script PowerShell pour initialiser l'administrateur par défaut
# EduTrack - Système de Détection Précoce de l'Abandon Scolaire

param(
    [switch]$CreateSampleUsers
)

function Write-Status {
    param([string]$Message, [string]$Type = "INFO")
    
    $timestamp = Get-Date -Format "HH:mm:ss"
    switch ($Type) {
        "SUCCESS" { Write-Host "[$timestamp] SUCCESS: $Message" -ForegroundColor Green }
        "ERROR"   { Write-Host "[$timestamp] ERROR: $Message" -ForegroundColor Red }
        "WARN"    { Write-Host "[$timestamp] WARN: $Message" -ForegroundColor Yellow }
        default   { Write-Host "[$timestamp] INFO: $Message" -ForegroundColor Blue }
    }
}

function Test-ServiceHealth {
    param([string]$Url)
    
    try {
        $response = Invoke-WebRequest -Uri $Url -TimeoutSec 5 -ErrorAction Stop
        return $response.StatusCode -eq 200
    }
    catch {
        return $false
    }
}

function Wait-ForService {
    param([string]$Url, [int]$MaxAttempts = 30)
    
    Write-Status "Attente que le service d'authentification soit disponible..."
    
    for ($attempt = 1; $attempt -le $MaxAttempts; $attempt++) {
        if (Test-ServiceHealth $Url) {
            Write-Status "Service d'authentification disponible" "SUCCESS"
            return $true
        }
        
        if ($attempt -lt $MaxAttempts) {
            Write-Host "   Tentative $attempt/$MaxAttempts - Service non disponible, nouvelle tentative dans 2s..." -ForegroundColor Yellow
            Start-Sleep -Seconds 2
        }
    }
    
    Write-Status "Impossible de se connecter au service d'authentification" "ERROR"
    return $false
}

function Init-Admin {
    $AUTH_SERVICE_URL = "http://localhost:8001"
    
    Write-Status "Initialisation de l'administrateur par défaut..."
    Write-Host "   URL du service d'authentification: $AUTH_SERVICE_URL" -ForegroundColor Cyan
    
    # Attendre que le service soit disponible
    if (-not (Wait-ForService "$AUTH_SERVICE_URL/health")) {
        return $false
    }
    
    # Créer l'administrateur par défaut
    Write-Status "Création de l'administrateur par défaut..."
    
    try {
        $response = Invoke-RestMethod -Uri "$AUTH_SERVICE_URL/api/auth/init-admin" -Method POST -ContentType "application/json" -TimeoutSec 10
        
        Write-Status "Administrateur créé avec succès!" "SUCCESS"
        Write-Host "   Nom d'utilisateur: $($response.username)" -ForegroundColor White
        Write-Host "   Mot de passe: $($response.password)" -ForegroundColor White
        Write-Host "   Email: admin@school.edu" -ForegroundColor White
        Write-Host "   Role: Administrateur" -ForegroundColor White
        
        return $true
    }
    catch {
        Write-Status "Erreur lors de la création de l'administrateur: $($_.Exception.Message)" "ERROR"
        return $false
    }
}

function New-SampleUsers {
    $AUTH_SERVICE_URL = "http://localhost:8001"
    
    $sampleUsers = @(
        @{
            username = "enseignant1"
            email = "enseignant1@school.edu"
            password = "password123"
            role = "Enseignant"
        },
        @{
            username = "conseiller1"
            email = "conseiller1@school.edu"
            password = "password123"
            role = "Conseiller"
        },
        @{
            username = "enseignant2"
            email = "enseignant2@school.edu"
            password = "password123"
            role = "Enseignant"
        }
    )
    
    Write-Status "Création d'utilisateurs d'exemple..."
    
    foreach ($user in $sampleUsers) {
        try {
            $body = $user | ConvertTo-Json
            $response = Invoke-RestMethod -Uri "$AUTH_SERVICE_URL/api/auth/register" -Method POST -Body $body -ContentType "application/json" -TimeoutSec 10
            
            Write-Status "$($user.username) ($($user.role)) créé avec succès" "SUCCESS"
        }
        catch {
            Write-Status "$($user.username): Erreur lors de la création" "WARN"
        }
    }
}

# Script principal
Write-Host ""
Write-Host "EduTrack - Initialisation du système" -ForegroundColor Magenta
Write-Host "============================================================" -ForegroundColor Magenta
Write-Host ""

# Initialiser l'administrateur
if (Init-Admin) {
    Write-Host ""
    Write-Host "============================================================" -ForegroundColor Magenta
    
    # Créer des utilisateurs d'exemple si demandé
    if ($CreateSampleUsers) {
        New-SampleUsers
    }
    else {
        $createSamples = Read-Host "Voulez-vous créer des utilisateurs d'exemple ? (o/n)"
        if ($createSamples -match "^[oy]$") {
            New-SampleUsers
        }
    }
    
    Write-Host ""
    Write-Status "Initialisation terminée avec succès!" "SUCCESS"
    Write-Host ""
    Write-Host "Comptes disponibles:" -ForegroundColor Cyan
    Write-Host "   admin / admin123 (Administrateur)" -ForegroundColor White
    Write-Host "   enseignant1 / password123 (Enseignant)" -ForegroundColor White
    Write-Host "   conseiller1 / password123 (Conseiller)" -ForegroundColor White
    Write-Host "   enseignant2 / password123 (Enseignant)" -ForegroundColor White
    Write-Host ""
    Write-Host "Accès à l'application: http://localhost:8000" -ForegroundColor Green
}
else {
    Write-Host ""
    Write-Status "Echec de l'initialisation" "ERROR"
    exit 1
}
