# Système de Détection d'Abandon Scolaire - Frontend React

## Structure des Composants

Cette application React est organisée en composants modulaires et réutilisables :

### Hiérarchie des Composants

```
App
├── Sidebar
├── Header
└── Dashboard
    ├── StatCard (x4)
    ├── ChartCard (x2)
    ├── AlertsCard
    └── StudentsTable
```

### Description des Composants

#### `App.js`
- Composant principal de l'application
- Gère l'état global (sidebar collapsed/active, responsive)
- Coordonne la communication entre les composants

#### `Sidebar.js`
- Navigation latérale avec menu principal et administration
- Support du mode collapsed et mobile
- Profil utilisateur intégré

#### `Header.js`
- Barre de navigation supérieure
- Boutons de notification et aide
- Bouton menu mobile

#### `Dashboard.js`
- Composant principal du tableau de bord
- Organise la disposition des cartes statistiques et graphiques
- Gère les données des graphiques

#### `StatCard.js`
- Carte statistique réutilisable
- Props : icon, title, value, color, delay
- Animations et effets hover

#### `ChartCard.js`
- Conteneur pour les graphiques Chart.js
- Support des graphiques en ligne et donut
- Boutons de filtrage intégrés

#### `AlertsCard.js`
- Liste des alertes récentes
- Différents types d'alertes avec icônes colorées
- Lien vers la vue complète

#### `StudentsTable.js`
- Tableau des élèves à risque
- Avatars, niveaux de risque, actions
- Bouton d'export intégré

## Technologies Utilisées

- **React 18** - Framework principal
- **Chart.js + react-chartjs-2** - Graphiques interactifs
- **Tailwind CSS** - Styles et responsive design
- **Webpack** - Bundling et développement
- **Babel** - Transpilation JavaScript

## Fonctionnalités

### Responsive Design
- Sidebar collapsible sur desktop
- Menu mobile avec overlay
- Adaptation automatique des composants

### Animations
- Animations d'entrée avec délais échelonnés
- Effets hover sur les cartes et boutons
- Transitions fluides

### Interactivité
- Graphiques interactifs avec Chart.js
- Boutons de filtrage des données
- Navigation responsive

## Installation et Démarrage

```bash
# Installation des dépendances
npm install

# Démarrage en mode développement
npm start

# Build de production
npm run build
```

## Structure des Fichiers

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── Sidebar.js
│   │   ├── Header.js
│   │   ├── Dashboard.js
│   │   ├── StatCard.js
│   │   ├── ChartCard.js
│   │   ├── AlertsCard.js
│   │   └── StudentsTable.js
│   ├── styles/
│   │   └── main.css
│   ├── App.js
│   └── index.js
├── package.json
├── webpack.config.js
└── README.md
```

## Personnalisation

### Couleurs et Thème
Les couleurs sont définies dans `src/styles/main.css` avec des variables CSS :
- `--primary-gradient` : Dégradé principal
- `--glass-bg` : Arrière-plan glass morphism
- `--shadow-soft` : Ombres douces

### Données
Les données sont actuellement statiques dans les composants. Pour une intégration backend :
1. Créer des services API dans `src/services/`
2. Utiliser des hooks personnalisés pour la gestion d'état
3. Implémenter le loading et la gestion d'erreurs

## Évolutions Possibles

- Intégration avec l'API backend
- Système de routing (React Router)
- Gestion d'état globale (Redux/Context)
- Tests unitaires (Jest/React Testing Library)
- Internationalisation (i18n)