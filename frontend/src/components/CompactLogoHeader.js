import React from 'react';

const CompactLogoHeader = ({ className = '' }) => {
  return (
    <div className={`flex items-center space-x-4 ${className}`}>
      {/* Logo du Ministère */}
      <div className="flex items-center">
        <img 
          src="/images/ministere-education.png" 
          alt="Ministère de l'Éducation" 
          className="h-12 w-auto"
        />
      </div>
      
      {/* Logo NAJAH */}
      <div className="flex items-center">
        <img 
          src="/images/najah-logo.png" 
          alt="Plateforme NAJAH" 
          className="h-12 w-auto"
        />
      </div>
      
      {/* Titre et slogan */}
      <div className="flex flex-col">
        <h1 className="text-xl font-semibold text-gray-900">
          Système de Détection Précoce de l'Abandon Scolaire
        </h1>
        <p className="text-sm text-blue-600 font-medium italic">
          Suivre pour prévenir, accompagner pour réussir
        </p>
        <p className="text-xs text-gray-500">
          EduTrack - {new Date().toLocaleDateString('fr-FR', { 
            weekday: 'long', 
            year: 'numeric', 
            month: 'long', 
            day: 'numeric' 
          })}
        </p>
      </div>
    </div>
  );
};

export default CompactLogoHeader;
