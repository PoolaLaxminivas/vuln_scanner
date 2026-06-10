import React, { useEffect, useState } from 'react';
import { dashboardAPI } from '../api/axiosConfig';
import { toast } from 'react-toastify';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import './Dashboard.css';

const Dashboard = () => {
  const [metrics, setMetrics] = useState(null);
  const [trend, setTrend] = useState([]);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const [metricsRes, trendRes] = await Promise.all([
          dashboardAPI.getMetrics(),
          dashboardAPI.getTrend({ days: 14 })
        ]);
        setMetrics(metricsRes.data);
        setTrend(trendRes.data);
      } catch (err) {
        toast.error('Failed to load dashboard data');
      }
    };
    fetchDashboard();
  }, []);

  if (!metrics) return <div>Loading dashboard...</div>;

  return (
    <div className="dashboard">
      <h1>Security Dashboard</h1>
      
      <div className="metrics-grid">
        <div className="metric-card">
          <h3>Total Assets</h3>
          <p className="value">{metrics.total_assets_scanned}</p>
        </div>
        <div className="metric-card">
          <h3>Vulnerabilities</h3>
          <p className="value text-red">{metrics.vulnerabilities_found}</p>
        </div>
        <div className="metric-card">
          <h3>Critical Issues</h3>
          <p className="value text-red">{metrics.critical_issues}</p>
        </div>
        <div className="metric-card">
          <h3>Avg CVSS</h3>
          <p className="value text-orange">{metrics.cvss_average_score}</p>
        </div>
      </div>

      <div className="charts-section">
        <div className="card chart-container">
          <h3>Vulnerability Trend (Last 14 Days)</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="date" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: '#374151' }} />
              <Line type="monotone" dataKey="vulns_found" stroke="#ef4444" name="Vulnerabilities Found" />
              <Line type="monotone" dataKey="resolved" stroke="#10b981" name="Resolved" />
              <Line type="monotone" dataKey="scans" stroke="#3b82f6" name="Scans Run" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
