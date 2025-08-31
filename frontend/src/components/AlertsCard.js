import React from 'react';

const AlertsCard = ({ delay = 0 }) => {
  const alerts = [
    {
      type: 'danger',
      icon: 'fas fa-exclamation-circle',
      title: 'Absences répétées',
      description: 'Jean Dupont - 3 absences non justifiées cette semaine',
      time: 'Il y a 2 heures',
      bgColor: 'bg-red-100',
      textColor: 'text-red-600'
    },
    {
      type: 'warning',
      icon: 'fas fa-exclamation-triangle',
      title: 'Baisse de performance',
      description: 'Sophie Martin - Chute de 30% des notes en mathématiques',
      time: 'Aujourd\'hui, 09:45',
      bgColor: 'bg-yellow-100',
      textColor: 'text-yellow-600'
    },
    {
      type: 'info',
      icon: 'fas fa-user-minus',
      title: 'Risque d\'abandon',
      description: 'Lucas Bernard - N\'a pas assisté aux cours depuis 8 jours',
      time: 'Hier, 16:30',
      bgColor: 'bg-orange-100',
      textColor: 'text-orange-600'
    },
    {
      type: 'info',
      icon: 'fas fa-info-circle',
      title: 'Problème familial',
      description: 'Emma Leroy - Situation familiale difficile signalée',
      time: 'Hier, 14:15',
      bgColor: 'bg-blue-100',
      textColor: 'text-blue-600'
    }
  ];

  return (
    <div 
      className="glass-card rounded-xl fade-in"
      style={{ animationDelay: `${delay}s` }}
    >
      <div className="p-4 border-b border-gray-100">
        <h2 className="text-lg font-semibold gradient-text">Alertes récentes</h2>
      </div>
      <div className="divide-y divide-gray-100">
        {alerts.map((alert, index) => (
          <div key={index} className="alert-item p-4 cursor-pointer">
            <div className="flex items-start">
              <div className={`p-2 rounded-full ${alert.bgColor} ${alert.textColor} mr-3`}>
                <i className={alert.icon}></i>
              </div>
              <div>
                <p className="font-medium">{alert.title}</p>
                <p className="text-sm text-gray-500">{alert.description}</p>
                <p className="text-xs text-gray-400 mt-1">{alert.time}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
      <div className="p-4 text-center border-t border-gray-100">
        <a href="#" className="text-blue-600 text-sm font-medium hover:text-blue-800 transition-colors">
          Voir toutes les alertes
        </a>
      </div>
    </div>
  );
};

export default AlertsCard;