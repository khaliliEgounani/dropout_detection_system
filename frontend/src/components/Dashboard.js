import React, { useState, useEffect } from 'react';
import StatCard from './StatCard';
import ChartCard from './ChartCard';
import AlertsCard from './AlertsCard';
import StudentsTable from './StudentsTable';
import apiService from '../services/api';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const dashboardStats = await apiService.getDashboardStats();
      setStats(dashboardStats);
    } catch (error) {
      setError('Erreur lors du chargement des données du tableau de bord');
      console.error('Dashboard data error:', error);
    } finally {
      setLoading(false);
    }
  };

  // Chart data for abandon trend (données simulées pour l'instant)
  const abandonTrendData = {
    labels: ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin', 'Juil', 'Août', 'Sep', 'Oct', 'Nov', 'Déc'],
    datasets: [{
      label: 'Cas d\'abandon',
      data: [12, 19, 15, 8, 10, 5, 3, 7, 14, 16, 18, 22],
      borderColor: '#667eea',
      backgroundColor: 'rgba(102, 126, 234, 0.1)',
      tension: 0.4,
      fill: true,
      pointBackgroundColor: '#667eea',
      pointBorderColor: '#ffffff',
      pointBorderWidth: 2,
      pointRadius: 6,
      pointHoverRadius: 8,
      borderWidth: 3
    }]
  };

  const abandonTrendOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: {
      duration: 2000,
      easing: 'easeInOutQuart'
    },
    interaction: {
      intersect: false,
      mode: 'index'
    },
    plugins: {
      legend: {
        display: false
      },
      tooltip: {
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        titleColor: '#374151',
        bodyColor: '#6B7280',
        borderColor: '#E5E7EB',
        borderWidth: 1,
        cornerRadius: 8,
        displayColors: false
      }
    },
    scales: {
      x: {
        grid: {
          display: false
        },
        ticks: {
          color: '#9CA3AF'
        }
      },
      y: {
        beginAtZero: true,
        grid: {
          color: 'rgba(156, 163, 175, 0.1)'
        },
        ticks: {
          color: '#9CA3AF'
        }
      }
    }
  };

  // Chart data for level distribution (basé sur les vraies données)
  const getLevelDistributionData = () => {
    if (!stats?.levelDistribution) {
      return {
        labels: ['Primaire', 'Collège', 'Lycée'],
        datasets: [{
          data: [35, 40, 25],
          backgroundColor: [
            '#667eea',
            '#764ba2',
            '#f093fb'
          ],
          borderWidth: 0,
          hoverOffset: 10
        }]
      };
    }

    const labels = Object.keys(stats.levelDistribution);
    const data = Object.values(stats.levelDistribution);
    const colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe'];

    return {
      labels,
      datasets: [{
        data,
        backgroundColor: colors.slice(0, labels.length),
        borderWidth: 0,
        hoverOffset: 10
      }]
    };
  };

  const levelDistributionOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: {
      animateRotate: true,
      animateScale: true,
      duration: 2000,
      easing: 'easeInOutQuart'
    },
    plugins: {
      legend: {
        position: 'right',
        labels: {
          usePointStyle: true,
          padding: 20,
          color: '#374151'
        }
      },
      tooltip: {
        backgroundColor: 'rgba(255, 255, 255, 0.95)',
        titleColor: '#374151',
        bodyColor: '#6B7280',
        borderColor: '#E5E7EB',
        borderWidth: 1,
        cornerRadius: 8
      }
    },
    cutout: '70%'
  };

  const trendButtons = [
    { text: 'Année', active: false },
    { text: 'Mois', active: true },
    { text: 'Semaine', active: false }
  ];

  const levelButtons = [
    { text: 'Tous', active: false },
    { text: 'Secondaire', active: true },
    { text: 'Primaire', active: false }
  ];

  if (loading) {
    return (
      <main className="p-6">
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <i className="fas fa-spinner fa-spin text-3xl text-indigo-600 mb-4"></i>
            <p className="text-gray-600">Chargement du tableau de bord...</p>
          </div>
        </div>
      </main>
    );
  }

  if (error) {
    return (
      <main className="p-6">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
          <div className="flex">
            <i className="fas fa-exclamation-circle text-red-400 mt-1 mr-3"></i>
            <div>
              <p className="text-red-800">{error}</p>
              <button
                onClick={loadDashboardData}
                className="mt-2 text-sm text-red-600 hover:text-red-800 underline"
              >
                Réessayer
              </button>
            </div>
          </div>
        </div>
      </main>
    );
  }

  return (
    <main className="p-6">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        <StatCard
          icon="fas fa-users"
          title="Élèves inscrits"
          value={stats?.totalStudents?.toString() || "0"}
          color="blue"
          delay={0}
        />
        <StatCard
          icon="fas fa-exclamation-triangle"
          title="Risque d'abandon"
          value={stats?.highRiskStudents?.toString() || "0"}
          color="red"
          delay={0.1}
        />
        <StatCard
          icon="fas fa-check-circle"
          title="Interventions réussies"
          value={stats?.mediumRiskStudents?.toString() || "0"}
          color="green"
          delay={0.2}
        />
        <StatCard
          icon="fas fa-chart-line"
          title="Taux d'abandon"
          value={stats?.dropoutRate || "0%"}
          color="yellow"
          delay={0.3}
        />
      </div>
      
      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <ChartCard
          title="Tendance d'abandon par mois"
          type="line"
          data={abandonTrendData}
          options={abandonTrendOptions}
          delay={0.4}
          buttons={trendButtons}
        />
        <ChartCard
          title="Répartition par niveau"
          type="doughnut"
          data={getLevelDistributionData()}
          options={levelDistributionOptions}
          delay={0.5}
          buttons={levelButtons}
        />
      </div>
      
      {/* Recent Alerts and Students */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <AlertsCard delay={0.6} />
        <StudentsTable delay={0.7} />
      </div>
    </main>
  );
};

export default Dashboard;