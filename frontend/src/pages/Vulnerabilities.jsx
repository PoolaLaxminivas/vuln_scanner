import React, { useEffect, useState } from 'react';
import { toast } from 'react-toastify';
import api from '../api/axiosConfig';
import './Table.css';

const Vulnerabilities = () => {
  const [vulns, setVulns] = useState([]);

  useEffect(() => {
    fetchVulns();
  }, []);

  const fetchVulns = async () => {
    try {
      const res = await api.get('/risk/top-vulnerabilities?limit=50');
      setVulns(res.data);
    } catch (err) {
      toast.error('Failed to load vulnerabilities');
    }
  };

  const severityColor = (sev) => {
    switch (sev) {
      case 'critical': return 'text-red';
      case 'high': return 'text-orange';
      case 'medium': return 'text-yellow';
      case 'low': return 'text-blue';
      default: return 'text-secondary';
    }
  };

  return (
    <div>
      <h1>Vulnerabilities</h1>
      <div className="card table-container" style={{ marginTop: '1.5rem' }}>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Title</th>
              <th>Severity</th>
              <th>CVSS</th>
              <th>Status</th>
              <th>Scan ID</th>
            </tr>
          </thead>
          <tbody>
            {vulns.map(v => (
              <tr key={v.id}>
                <td>{v.id}</td>
                <td>{v.title}</td>
                <td className={severityColor(v.severity)} style={{ fontWeight: 'bold', textTransform: 'capitalize' }}>
                  {v.severity}
                </td>
                <td>{v.cvss_score}</td>
                <td><span className={`status-badge ${v.status === 'open' ? 'pending' : 'completed'}`}>{v.status}</span></td>
                <td>{v.scan_id}</td>
              </tr>
            ))}
            {vulns.length === 0 && (
              <tr>
                <td colSpan="6" style={{ textAlign: 'center' }}>No vulnerabilities found</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Vulnerabilities;
