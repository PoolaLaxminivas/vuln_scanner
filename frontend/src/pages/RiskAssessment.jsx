import React, { useEffect, useState } from 'react';
import { riskAPI } from '../api/axiosConfig';
import { toast } from 'react-toastify';

const RiskAssessment = () => {
  const [summary, setSummary] = useState(null);
  const [heatmap, setHeatmap] = useState([]);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [sumRes, heatRes] = await Promise.all([
        riskAPI.getSummary(),
        riskAPI.getHeatmap()
      ]);
      setSummary(sumRes.data);
      setHeatmap(heatRes.data);
    } catch (err) {
      toast.error('Failed to load risk data');
    }
  };

  if (!summary) return <div>Loading...</div>;

  return (
    <div>
      <h1>Risk Assessment</h1>
      
      <div style={{ display: 'flex', gap: '1.5rem', marginBottom: '2rem' }}>
        <div className="card" style={{ flex: 1, textAlign: 'center' }}>
          <h3>Total Vulnerabilities</h3>
          <p style={{ fontSize: '2rem', fontWeight: 'bold' }}>{summary.total_vulnerabilities}</p>
        </div>
        <div className="card" style={{ flex: 1, textAlign: 'center' }}>
          <h3>Average CVSS</h3>
          <p style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--color-orange)' }}>{summary.avg_cvss}</p>
        </div>
        <div className="card" style={{ flex: 1, textAlign: 'center' }}>
          <h3>Remediation Rate</h3>
          <p style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--color-green)' }}>{summary.remediation_rate}%</p>
        </div>
      </div>

      <h2>Asset Heatmap</h2>
      <div className="card table-container">
        <table>
          <thead>
            <tr>
              <th>Asset</th>
              <th>Critical</th>
              <th>High</th>
              <th>Medium</th>
              <th>Low</th>
              <th>Info</th>
            </tr>
          </thead>
          <tbody>
            {heatmap.map((h, i) => (
              <tr key={i}>
                <td>{h.asset_name}</td>
                <td style={{ backgroundColor: h.critical > 0 ? 'rgba(239, 68, 68, 0.2)' : 'transparent', color: h.critical > 0 ? 'var(--color-red)' : 'inherit', fontWeight: 'bold' }}>{h.critical}</td>
                <td style={{ backgroundColor: h.high > 0 ? 'rgba(249, 115, 22, 0.2)' : 'transparent', color: h.high > 0 ? 'var(--color-orange)' : 'inherit' }}>{h.high}</td>
                <td style={{ backgroundColor: h.medium > 0 ? 'rgba(234, 179, 8, 0.2)' : 'transparent', color: h.medium > 0 ? 'var(--color-yellow)' : 'inherit' }}>{h.medium}</td>
                <td style={{ backgroundColor: h.low > 0 ? 'rgba(59, 130, 246, 0.2)' : 'transparent', color: h.low > 0 ? 'var(--color-blue)' : 'inherit' }}>{h.low}</td>
                <td>{h.info}</td>
              </tr>
            ))}
            {heatmap.length === 0 && (
              <tr>
                <td colSpan="6" style={{ textAlign: 'center' }}>No asset data available</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default RiskAssessment;
