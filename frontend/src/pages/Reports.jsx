import React, { useEffect, useState } from 'react';
import { reportsAPI } from '../api/axiosConfig';
import { toast } from 'react-toastify';
import './Table.css';

const Reports = () => {
  const [reports, setReports] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [reportConfig, setReportConfig] = useState({ title: '', report_type: 'executive', scan_ids: '', format: 'pdf' });

  useEffect(() => {
    fetchReports();
  }, []);

  const fetchReports = async () => {
    try {
      const res = await reportsAPI.list();
      setReports(res.data);
    } catch (err) {
      toast.error('Failed to load reports');
    }
  };

  const handleGenerate = async (e) => {
    e.preventDefault();
    try {
      await reportsAPI.generate(reportConfig);
      toast.success('Report generated successfully');
      setShowModal(false);
      fetchReports();
    } catch (err) {
      toast.error('Failed to generate report (Ensure scan_ids are valid)');
    }
  };

  const handleDownload = async (id, format) => {
    try {
      const res = await reportsAPI.download(id);
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `report_${id}.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      toast.error('Download failed');
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('Delete report?')) {
      try {
        await reportsAPI.delete(id);
        toast.success('Report deleted');
        fetchReports();
      } catch (err) {
        toast.error('Delete failed');
      }
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
        <h1>Reports</h1>
        <button className="btn-primary" onClick={() => setShowModal(true)}>Generate Report</button>
      </div>

      <div className="card table-container">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Title</th>
              <th>Type</th>
              <th>Format</th>
              <th>Created</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {reports.map(r => (
              <tr key={r.id}>
                <td>{r.id}</td>
                <td>{r.title}</td>
                <td>{r.report_type}</td>
                <td style={{ textTransform: 'uppercase' }}>{r.format}</td>
                <td>{new Date(r.created_at).toLocaleString()}</td>
                <td>
                  <button className="btn-secondary sm" style={{ marginRight: '0.5rem' }} onClick={() => handleDownload(r.id, r.format)}>Download</button>
                  <button className="btn-danger sm" onClick={() => handleDelete(r.id)}>Delete</button>
                </td>
              </tr>
            ))}
            {reports.length === 0 && (
              <tr>
                <td colSpan="6" style={{ textAlign: 'center' }}>No reports found</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="modal-backdrop">
          <div className="card modal">
            <h2>Generate Report</h2>
            <form onSubmit={handleGenerate}>
              <div className="form-group">
                <label>Report Title</label>
                <input required value={reportConfig.title} onChange={e => setReportConfig({...reportConfig, title: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Report Type</label>
                <select value={reportConfig.report_type} onChange={e => setReportConfig({...reportConfig, report_type: e.target.value})}>
                  <option value="executive">Executive Summary</option>
                  <option value="technical">Technical Report</option>
                  <option value="compliance">Compliance Report</option>
                  <option value="custom">Custom Report</option>
                </select>
              </div>
              <div className="form-group">
                <label>Format</label>
                <select value={reportConfig.format} onChange={e => setReportConfig({...reportConfig, format: e.target.value})}>
                  <option value="pdf">PDF</option>
                  <option value="csv">CSV</option>
                </select>
              </div>
              <div className="form-group">
                <label>Scan IDs (Comma separated)</label>
                <input required value={reportConfig.scan_ids} onChange={e => setReportConfig({...reportConfig, scan_ids: e.target.value})} placeholder="e.g. 1,2,3" />
              </div>
              
              <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
                <button type="submit" className="btn-primary" style={{ flex: 1 }}>Generate</button>
                <button type="button" className="btn-secondary" style={{ flex: 1 }} onClick={() => setShowModal(false)}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Reports;
