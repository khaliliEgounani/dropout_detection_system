import React from 'react';

const StatCard = ({ icon, title, value, color, delay = 0 }) => {
  const colorClasses = {
    blue: 'bg-blue-100 text-blue-600',
    red: 'bg-red-100 text-red-600',
    green: 'bg-green-100 text-green-600',
    yellow: 'bg-yellow-100 text-yellow-600'
  };

  const textColorClasses = {
    blue: 'gradient-text',
    red: 'text-red-600',
    green: 'text-green-600',
    yellow: 'text-yellow-600'
  };

  return (
    <div 
      className="glass-card stat-card rounded-xl p-6 fade-in"
      style={{ animationDelay: `${delay}s` }}
    >
      <div className="flex items-center">
        <div className={`stat-icon p-3 rounded-full ${colorClasses[color]} mr-4`}>
          <i className={`${icon} text-xl`}></i>
        </div>
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          <h3 className={`text-2xl font-bold ${textColorClasses[color]}`}>{value}</h3>
        </div>
      </div>
    </div>
  );
};

export default StatCard;