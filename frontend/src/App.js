import React, { useState, useEffect } from 'react';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import Dashboard from './components/Dashboard';
import AuthContainer from './components/AuthContainer';
import StudentsManagement from './components/StudentsManagement';
import UserManagement from './components/UserManagement';
import LandingPage from './components/LandingPage';

// Composant pour gérer la navigation conditionnelle
const ConditionalRedirect = () => {
  const { isAuthenticated, user } = useAuth();
  const location = useLocation();

  console.log('ConditionalRedirect - isAuthenticated:', isAuthenticated, 'user:', user, 'pathname:', location.pathname);

  // Si l'utilisateur est déjà authentifié et essaie d'accéder à la page d'accueil, rediriger vers le tableau de bord
  if (isAuthenticated && (location.pathname === '/' || location.pathname === '/landing')) {
    console.log('Redirecting authenticated user to dashboard');
    return <Navigate to="/dashboard" replace />;
  }

  // Si l'utilisateur n'est pas authentifié et essaie d'accéder à une page protégée, rediriger vers l'authentification
  if (!isAuthenticated && location.pathname.startsWith('/dashboard')) {
    console.log('Redirecting unauthenticated user to auth');
    return <Navigate to="/auth" replace />;
  }

  return null;
};

// Composant principal de l'application
const AppContent = () => {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [sidebarActive, setSidebarActive] = useState(false);
  const [isMobile, setIsMobile] = useState(false);
  const [currentPage, setCurrentPage] = useState('dashboard');
  const { user, loading, isAuthenticated } = useAuth();

  useEffect(() => {
    const checkScreenSize = () => {
      const mobile = window.innerWidth <= 768;
      setIsMobile(mobile);
      if (mobile) {
        setSidebarCollapsed(false);
        setSidebarActive(false);
      }
    };

    checkScreenSize();
    window.addEventListener('resize', checkScreenSize);
    return () => window.removeEventListener('resize', checkScreenSize);
  }, []);

  const toggleSidebar = () => {
    if (isMobile) {
      setSidebarActive(!sidebarActive);
    } else {
      setSidebarCollapsed(!sidebarCollapsed);
    }
  };

  const closeMobileSidebar = () => {
    if (isMobile) {
      setSidebarActive(false);
    }
  };

  const handleNavigation = (page) => {
    setCurrentPage(page);
    if (isMobile) {
      setSidebarActive(false);
    }
  };

  // Afficher un loader pendant la vérification de l'authentification
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900">
        <div className="text-center">
          <i className="fas fa-spinner fa-spin text-4xl text-white mb-4"></i>
          <p className="text-white">Chargement...</p>
        </div>
      </div>
    );
  }

  // Rendu du contenu principal
  const renderContent = () => {
    switch (currentPage) {
      case 'dashboard':
        return <Dashboard />;
      case 'students':
        return <StudentsManagement />;
      case 'statistics':
        return (
          <div className="p-6">
            <h1 className="text-2xl font-bold text-gray-900 mb-6">Statistiques</h1>
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-gray-600">Page des statistiques en cours de développement...</p>
            </div>
          </div>
        );
      case 'alerts':
        return (
          <div className="p-6">
            <h1 className="text-2xl font-bold text-gray-900 mb-6">Alertes</h1>
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-gray-600">Page des alertes en cours de développement...</p>
            </div>
          </div>
        );
      case 'settings':
        return (
          <div className="p-6">
            <h1 className="text-2xl font-bold text-gray-900 mb-6">Paramètres</h1>
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-gray-600">Page des paramètres en cours de développement...</p>
            </div>
          </div>
        );
      case 'admin':
        return <UserManagement />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="flex h-screen overflow-hidden">
      {isAuthenticated && (
        <Sidebar 
          collapsed={sidebarCollapsed}
          active={sidebarActive}
          isMobile={isMobile}
          onToggle={toggleSidebar}
          onClose={closeMobileSidebar}
          currentPage={currentPage}
          onNavigation={handleNavigation}
          user={user}
        />
      )}
      
      <div className={`content flex-1 overflow-auto ${sidebarCollapsed && !isMobile ? 'expanded' : ''}`}>
        {isAuthenticated && (
          <Header
            onToggleSidebar={toggleSidebar}
            isMobile={isMobile}
            user={user}
          />
        )}
        {isAuthenticated ? renderContent() : null}
      </div>
    </div>
  );
};

// Composant racine avec le provider d'authentification et le routeur
function App() {
  return (
    <Router>
      <AuthProvider>
        <ConditionalRedirect />
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/landing" element={<LandingPage />} />
          <Route path="/auth/*" element={<AuthContainer />} />
          <Route path="/dashboard/*" element={<AppContent />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </Router>
  );
}

export default App;