import React, { useEffect, useState } from 'react';
import { assetsAPI } from '../api/axiosConfig';
import { toast } from 'react-toastify';
import './Table.css';

const Assets = () => {
  const [assets, setAssets] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [newAsset, setNewAsset] = useState({ name: '', asset_type: 'server', ip_address: '', domain: '', environment: 'production' });

  useEffect(() => {
    fetchAssets();
  }, []);

  const fetchAssets = async () => {
    try {
      const res = await assetsAPI.list();
      setAssets(res.data);
    } catch (err) {
      toast.error('Failed to load assets');
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await assetsAPI.create(newAsset);
      toast.success('Asset created');
      setShowModal(false);
      fetchAssets();
    } catch (err) {
      toast.error('Failed to create asset');
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Delete this asset?')) {
      try {
        await assetsAPI.delete(id);
        toast.success('Asset deleted');
        fetchAssets();
      } catch (err) {
        toast.error('Delete failed');
      }
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
        <h1>Asset Inventory</h1>
        <button className="btn-primary" onClick={() => setShowModal(true)}>+ Add Asset</button>
      </div>

      <div className="card table-container">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Type</th>
              <th>Target</th>
              <th>Environment</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {assets.map(a => (
              <tr key={a.id}>
                <td>{a.id}</td>
                <td>{a.name}</td>
                <td>{a.asset_type}</td>
                <td>{a.ip_address || a.domain}</td>
                <td>{a.environment}</td>
                <td>
                  <button className="btn-danger sm" onClick={() => handleDelete(a.id)}>Delete</button>
                </td>
              </tr>
            ))}
            {assets.length === 0 && (
              <tr>
                <td colSpan="6" style={{ textAlign: 'center' }}>No assets found</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="modal-backdrop">
          <div className="card modal">
            <h2>Add Asset</h2>
            <form onSubmit={handleCreate}>
              <div className="form-group">
                <label>Name</label>
                <input required value={newAsset.name} onChange={e => setNewAsset({...newAsset, name: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Type</label>
                <select value={newAsset.asset_type} onChange={e => setNewAsset({...newAsset, asset_type: e.target.value})}>
                  <option value="server">Server</option>
                  <option value="web_app">Web App</option>
                  <option value="api">API</option>
                  <option value="network_device">Network Device</option>
                  <option value="cloud_resource">Cloud Resource</option>
                </select>
              </div>
              <div className="form-group">
                <label>IP Address</label>
                <input value={newAsset.ip_address} onChange={e => setNewAsset({...newAsset, ip_address: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Domain</label>
                <input value={newAsset.domain} onChange={e => setNewAsset({...newAsset, domain: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Environment</label>
                <select value={newAsset.environment} onChange={e => setNewAsset({...newAsset, environment: e.target.value})}>
                  <option value="production">Production</option>
                  <option value="staging">Staging</option>
                  <option value="development">Development</option>
                  <option value="testing">Testing</option>
                </select>
              </div>
              <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
                <button type="submit" className="btn-primary" style={{ flex: 1 }}>Save</button>
                <button type="button" className="btn-secondary" style={{ flex: 1 }} onClick={() => setShowModal(false)}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Assets;
