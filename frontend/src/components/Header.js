import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';

const Header = ({ onToggleSidebar, isMobile, user }) => {
  const [showUserMenu, setShowUserMenu] = useState(false);
  const { logout } = useAuth();

  const handleLogout = async () => {
    try {
      await logout();
      setShowUserMenu(false);
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const getRoleDisplayName = (role) => {
    switch (role) {
      case 'Administrateur':
        return 'Administrateur';
      case 'Directeur':
        return 'Directeur';
      case 'Éducateur':
        return 'Éducateur';
      default:
        return 'Utilisateur';
    }
  };

  const getRoleColor = (role) => {
    switch (role) {
      case 'Administrateur':
        return 'bg-red-100 text-red-800';
      case 'Directeur':
        return 'bg-yellow-100 text-yellow-800';
      case 'Éducateur':
        return 'bg-blue-100 text-blue-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <header className="bg-gradient-to-r from-blue-900 to-blue-800 shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-20">
          {/* Section gauche - Logos et slogan */}
          <div className="flex items-center space-x-6">
            {/* Bouton menu mobile */}
            <button
              onClick={onToggleSidebar}
              className="text-white hover:text-blue-200 focus:outline-none focus:text-blue-200 transition-colors lg:hidden"
            >
              <i className="fas fa-bars text-xl"></i>
            </button>
            
            {/* Logo Najah */}
            <div className="flex items-center space-x-3">
              <img
                src="/images/najah-logo.png"
                alt="Logo Najah"
                className="h-12 w-auto"
              />
              <div className="hidden md:block">
                <h1 className="text-white text-lg font-bold">Système de Détection du Décrochage</h1>
                <p className="text-blue-200 text-sm italic">"Suivre pour prévenir, accompagner pour réussir"</p>
              </div>
            </div>
          </div>

          {/* Section droite - Logo ministère et menu utilisateur */}
          <div className="flex items-center space-x-4">
            {/* Logo Ministère de l'Éducation */}
            <div className="hidden lg:flex items-center space-x-3">
              <div className="text-right">
                <p className="text-white text-xs font-medium">Ministère de l'Éducation</p>
                <p className="text-blue-200 text-xs">Maroc</p>
              </div>
              <img
                src="/images/ministere-education.png"
                alt="Logo Ministère de l'Éducation"
                className="h-10 w-auto"
              />
            </div>

            {/* Séparateur vertical */}
            <div className="hidden lg:block w-px h-8 bg-blue-600"></div>

            {/* Notifications */}
            <button className="relative p-2 text-white hover:text-blue-200 focus:outline-none transition-colors">
              <i className="fas fa-bell text-xl"></i>
              <span className="absolute top-1 right-1 block h-2 w-2 rounded-full bg-red-400"></span>
            </button>

            {/* Menu utilisateur */}
            <div className="relative">
              <button
                onClick={() => setShowUserMenu(!showUserMenu)}
                className="flex items-center space-x-3 text-white hover:text-blue-200 focus:outline-none transition-colors"
              >
                <div className="h-8 w-8 rounded-full bg-blue-600 flex items-center justify-center">
                  <i className="fas fa-user text-white text-sm"></i>
                </div>
                <div className="hidden md:block text-left">
                  <p className="text-sm font-medium">{user?.username || 'Utilisateur'}</p>
                  <p className="text-xs text-blue-200">{getRoleDisplayName(user?.role)}</p>
                </div>
                <i className="fas fa-chevron-down text-xs"></i>
              </button>

              {showUserMenu && (
                <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg py-1 z-50 border border-gray-200">
                  <div className="px-4 py-2 border-b border-gray-100">
                    <p className="text-sm font-medium text-gray-900">{user?.username}</p>
                    <p className="text-xs text-gray-500">{user?.email}</p>
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full mt-1 ${getRoleColor(user?.role)}`}>
                      {getRoleDisplayName(user?.role)}
                    </span>
                  </div>
                  
                  <a
                    href="#"
                    className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                  >
                    <i className="fas fa-user mr-2"></i>
                    Mon profil
                  </a>
                  
                  <a
                    href="#"
                    className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 transition-colors"
                  >
                    <i className="fas fa-cog mr-2"></i>
                    Paramètres
                  </a>
                  
                  <div className="border-t border-gray-100">
                    <button
                      onClick={handleLogout}
                      className="block w-full text-left px-4 py-2 text-sm text-red-700 hover:bg-red-50 transition-colors"
                    >
                      <i className="fas fa-sign-out-alt mr-2"></i>
                      Se déconnecter
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Fermer le menu utilisateur quand on clique ailleurs */}
      {showUserMenu && (
        <div
          className="fixed inset-0 z-40"
          onClick={() => setShowUserMenu(false)}
        ></div>
      )}
    </header>
  );
};

export default Header;