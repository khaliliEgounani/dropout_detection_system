import React from 'react';
import { useAuth } from '../contexts/AuthContext';

const Sidebar = ({ collapsed, active, isMobile, onToggle, onClose, currentPage, onNavigation, user }) => {
  const { logout, isAdmin, isTeacher, isCounselor } = useAuth();

  // Menus de base pour tous les utilisateurs
  const baseItems = [
    { icon: 'fas fa-tachometer-alt', text: 'Tableau de bord', page: 'dashboard' }
  ];

  // Menus spécifiques aux enseignants
  const teacherItems = [
    { icon: 'fas fa-users', text: 'Élèves', page: 'students' },
    { icon: 'fas fa-exclamation-triangle', text: 'Alertes', page: 'alerts' }
  ];

  // Menus spécifiques aux conseillers
  const counselorItems = [
    { icon: 'fas fa-chart-line', text: 'Statistiques', page: 'statistics' },
    { icon: 'fas fa-users', text: 'Élèves', page: 'students' }
  ];

  // Menus d'administration (admin uniquement)
  const adminItems = [
    { icon: 'fas fa-cog', text: 'Paramètres', page: 'settings' },
    { icon: 'fas fa-user-shield', text: 'Administration', page: 'admin' }
  ];

  // Construire la liste des menus selon le rôle
  const getNavigationItems = () => {
    let items = [...baseItems];
    
    if (isAdmin) {
      // Pour l'admin, on définit explicitement les menus sans duplication
      const adminMenuItems = [
        { icon: 'fas fa-users', text: 'Élèves', page: 'students' },
        { icon: 'fas fa-exclamation-triangle', text: 'Alertes', page: 'alerts' },
        { icon: 'fas fa-chart-line', text: 'Statistiques', page: 'statistics' },
        { icon: 'fas fa-cog', text: 'Paramètres', page: 'settings' },
        { icon: 'fas fa-user-shield', text: 'Administration', page: 'admin' }
      ];
      items = [...items, ...adminMenuItems];
    } else if (isTeacher) {
      items = [...items, ...teacherItems];
    } else if (isCounselor) {
      items = [...items, ...counselorItems];
    }
    
    return items;
  };

  const navigationItems = getNavigationItems();
  
  // Debug: afficher les informations pour comprendre le problème
  console.log('Debug Sidebar:', {
    isAdmin,
    isTeacher,
    isCounselor,
    userRole: user?.role,
    navigationItems: navigationItems.map(item => ({ text: item.text, page: item.page }))
  });

  const handleNavClick = (e, page) => {
    e.preventDefault();
    onNavigation(page);
    if (isMobile) {
      onClose();
    }
  };

  const handleLogout = async () => {
    try {
      await logout();
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const getRoleDisplayName = (role) => {
    switch (role) {
      case 'Administrateur':
        return 'Administrateur';
      case 'Enseignant':
        return 'Enseignant';
      case 'Conseiller':
        return 'Conseiller';
      default:
        return 'Utilisateur';
    }
  };

  const getRoleColor = (role) => {
    switch (role) {
      case 'Administrateur':
        return 'text-red-300';
      case 'Enseignant':
        return 'text-blue-300';
      case 'Conseiller':
        return 'text-green-300';
      default:
        return 'text-indigo-300';
    }
  };

  return (
    <div className={`sidebar sidebar-glass text-white w-64 flex-shrink-0 flex-col ${
      collapsed ? 'collapsed' : ''
    } ${active ? 'active' : ''}`}>
      <div className="flex items-center justify-between p-4 border-b border-indigo-700">
        <div className="flex items-center">
          <i className="fas fa-graduation-cap text-2xl mr-3"></i>
          <span className="logo-text text-xl font-bold">EduTrack</span>
        </div>
        <button 
          className="sidebar-toggle text-white focus:outline-none"
          onClick={onToggle}
        >
          <i className="fas fa-bars"></i>
        </button>
      </div>
      
      <div className="flex-1 overflow-y-auto">
        <nav className="mt-6">
          <div className="px-4 py-3 bg-indigo-900">
            <span className="text-sm font-semibold text-indigo-300">MENU PRINCIPAL</span>
          </div>
          
          {navigationItems.map((item, index) => (
            <a 
              key={index}
              href="#"
              className={`nav-item flex items-center px-4 py-3 text-white transition ${
                currentPage === item.page ? 'bg-indigo-700 border-r-2 border-white' : 'hover:bg-indigo-800'
              }`}
              onClick={(e) => handleNavClick(e, item.page)}
            >
              <i className={`${item.icon} mr-3`}></i>
              <span className="nav-text">{item.text}</span>
            </a>
          ))}
        </nav>
      </div>
      
      <div className="p-4 border-t border-indigo-700">
        <div className="flex items-center mb-3">
          <img 
            src="https://randomuser.me/api/portraits/women/44.jpg" 
            alt="Profile" 
            className="w-10 h-10 rounded-full"
          />
          <div className="ml-3">
            <p className="text-sm font-medium">{user?.username || 'Utilisateur'}</p>
            <p className={`text-xs ${getRoleColor(user?.role)}`}>
              {getRoleDisplayName(user?.role)}
            </p>
          </div>
        </div>
        
        <button
          onClick={handleLogout}
          className="w-full flex items-center px-3 py-2 text-sm text-indigo-300 hover:text-white hover:bg-indigo-700 rounded transition-colors"
        >
          <i className="fas fa-sign-out-alt mr-2"></i>
          Se déconnecter
        </button>
      </div>
    </div>
  );
};

export default Sidebar;