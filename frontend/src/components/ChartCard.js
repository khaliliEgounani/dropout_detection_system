import React, { useEffect, useRef } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  Filler
} from 'chart.js';
import { Line, Doughnut } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  Filler
);

const ChartCard = ({ title, type, data, options, delay = 0, buttons = [] }) => {
  const chartRef = useRef();

  useEffect(() => {
    const timer = setTimeout(() => {
      if (chartRef.current) {
        chartRef.current.update('active');
      }
    }, (delay + 0.5) * 1000);

    return () => clearTimeout(timer);
  }, [delay]);

  const renderChart = () => {
    if (type === 'line') {
      return <Line ref={chartRef} data={data} options={options} />;
    } else if (type === 'doughnut') {
      return <Doughnut ref={chartRef} data={data} options={options} />;
    }
    return null;
  };

  return (
    <div 
      className="glass-card rounded-xl p-6 fade-in"
      style={{ animationDelay: `${delay}s` }}
    >
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold gradient-text">{title}</h2>
        {buttons.length > 0 && (
          <div className="flex space-x-2">
            {buttons.map((button, index) => (
              <button
                key={index}
                className={`px-3 py-1 text-xs rounded transition-colors ${
                  button.active 
                    ? 'btn-primary text-white' 
                    : 'bg-gray-100 hover:bg-gray-200'
                }`}
              >
                {button.text}
              </button>
            ))}
          </div>
        )}
      </div>
      <div className="chart-container">
        {renderChart()}
      </div>
    </div>
  );
};

export default ChartCard;