import React from 'react';

const StudentsTable = ({ delay = 0 }) => {
  const students = [
    {
      name: 'Thomas Moreau',
      avatar: 'https://randomuser.me/api/portraits/men/32.jpg',
      info: '5 absences',
      level: '4ème',
      risk: 'Élevé',
      riskColor: 'bg-red-100 text-red-800'
    },
    {
      name: 'Léa Dubois',
      avatar: 'https://randomuser.me/api/portraits/women/63.jpg',
      info: 'Baisse de notes',
      level: '1ère',
      risk: 'Moyen',
      riskColor: 'bg-yellow-100 text-yellow-800'
    },
    {
      name: 'Mohamed Ali',
      avatar: 'https://randomuser.me/api/portraits/men/75.jpg',
      info: 'Problèmes familiaux',
      level: '6ème',
      risk: 'Modéré',
      riskColor: 'bg-orange-100 text-orange-800'
    },
    {
      name: 'Camille Rousseau',
      avatar: 'https://randomuser.me/api/portraits/women/28.jpg',
      info: 'Désengagement',
      level: 'Terminale',
      risk: 'Moyen',
      riskColor: 'bg-yellow-100 text-yellow-800'
    }
  ];

  return (
    <div 
      className="glass-card rounded-xl fade-in"
      style={{ animationDelay: `${delay}s` }}
    >
      <div className="p-4 border-b border-gray-100 flex justify-between items-center">
        <h2 className="text-lg font-semibold gradient-text">Élèves à risque</h2>
        <button className="btn-primary px-3 py-1 text-white text-sm rounded">
          Exporter
        </button>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Élève
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Niveau
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Risque
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {students.map((student, index) => (
              <tr key={index} className="table-row">
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    <div className="flex-shrink-0 h-10 w-10">
                      <img 
                        className="h-10 w-10 rounded-full" 
                        src={student.avatar} 
                        alt={student.name}
                      />
                    </div>
                    <div className="ml-4">
                      <div className="text-sm font-medium text-gray-900">{student.name}</div>
                      <div className="text-sm text-gray-500">{student.info}</div>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="text-sm text-gray-900">{student.level}</div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${student.riskColor}`}>
                    {student.risk}
                  </span>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  <button className="text-blue-600 hover:text-blue-900 mr-3">Voir</button>
                  <button className="text-green-600 hover:text-green-900">Intervenir</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="p-4 text-center border-t border-gray-100">
        <a href="#" className="text-blue-600 text-sm font-medium hover:text-blue-800 transition-colors">
          Voir tous les élèves à risque
        </a>
      </div>
    </div>
  );
};

export default StudentsTable;