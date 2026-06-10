import React, { useEffect, useState } from 'react';
import { scanningAPI, assetsAPI, discoveryAPI } from '../api/axiosConfig';
import { toast } from 'react-toastify';
import './Table.css';

const Scans = () => {
  const [scans, setScans] = useState([]);
  const [assets, setAssets] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [scanConfig, setScanConfig] = useState({ asset_id: '', scan_tool: 'nmap', scan_type: 'basic' });

  useEffect(() => {
    fetchScans();
    fetchAssets();
  }, []);

  const fetchScans = async () => {
    try {
      const res = await scanningAPI.getAllScans();
      setScans(res.data);
    } catch (err) {
      toast.error('Failed to load scans');
    }
  };

  const fetchAssets = async () => {
    try {
      const res = await assetsAPI.list();
      setAssets(res.data);
      if (res.data.length > 0) {
        setScanConfig(prev => ({ ...prev, asset_id: res.data[0].id }));
      }
    } catch (err) {}
  };

  const handleLaunchScan = async (e) => {
    e.preventDefault();
    try {
      if (scanConfig.scan_tool === 'nmap') {
        await discoveryAPI.startScan({ asset_id: scanConfig.asset_id, scan_type: scanConfig.scan_type });
      } else if (scanConfig.scan_tool === 'web') {
        await scanningAPI.webScan(scanConfig.asset_id);
      } else if (scanConfig.scan_tool === 'nikto') {
        await scanningAPI.niktoScan(scanConfig.asset_id);
      } else if (scanConfig.scan_tool === 'ssl') {
        await scanningAPI.sslScan(scanConfig.asset_id);
      }
      
      toast.success('Scan launched successfully');
      setShowModal(false);
      setTimeout(fetchScans, 1000);
    } catch (err) {
      toast.error('Failed to launch scan');
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
        <h1>Scans</h1>
        <button className="btn-primary" onClick={() => setShowModal(true)}>Launch Scan</button>
      </div>

      <div className="card table-container" style={{ marginTop: '1.5rem' }}>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Asset ID</th>
              <th>Type</th>
              <th>Status</th>
              <th>Started</th>
              <th>Completed</th>
            </tr>
          </thead>
          <tbody>
            {scans.map(s => (
              <tr key={s.id}>
                <td>{s.id}</td>
                <td>{s.asset_id}</td>
                <td>{s.scan_type}</td>
                <td>
                  <span className={`status-badge ${s.status}`}>{s.status}</span>
                </td>
                <td>{s.started_at ? new Date(s.started_at).toLocaleString() : '-'}</td>
                <td>{s.completed_at ? new Date(s.completed_at).toLocaleString() : '-'}</td>
              </tr>
            ))}
            {scans.length === 0 && (
              <tr>
                <td colSpan="6" style={{ textAlign: 'center' }}>No scans found</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="modal-backdrop">
          <div className="card modal">
            <h2>Launch New Scan</h2>
            <form onSubmit={handleLaunchScan}>
              <div className="form-group">
                <label>Target Asset</label>
                <select value={scanConfig.asset_id} onChange={e => setScanConfig({...scanConfig, asset_id: e.target.value})}>
                  {assets.map(a => <option key={a.id} value={a.id}>{a.name} ({a.ip_address || a.domain})</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Scan Tool</label>
                <select value={scanConfig.scan_tool} onChange={e => setScanConfig({...scanConfig, scan_tool: e.target.value})}>
                  <option value="nmap">Nmap (Network/Ports)</option>
                  <option value="web">Web Header/Headers</option>
                  <option value="nikto">Nikto Web Scanner</option>
                  <option value="ssl">SSL Scanner</option>
                </select>
              </div>
              {scanConfig.scan_tool === 'nmap' && (
                <div className="form-group">
                  <label>Nmap Profile</label>
                  <select value={scanConfig.scan_type} onChange={e => setScanConfig({...scanConfig, scan_type: e.target.value})}>
                    <option value="basic">Basic (Fast)</option>
                    <option value="full">Full Port (All 65535)</option>
                    <option value="service">Service/Version Detection</option>
                    <option value="os">OS Detection</option>
                    <option value="stealth">Stealth (SYN)</option>
                  </select>
                </div>
              )}
              <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
                <button type="submit" className="btn-primary" style={{ flex: 1 }}>Launch</button>
                <button type="button" className="btn-secondary" style={{ flex: 1 }} onClick={() => setShowModal(false)}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Scans;
