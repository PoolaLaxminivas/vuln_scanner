import React, { useEffect, useState } from 'react';
import { remediationAPI } from '../api/axiosConfig';
import { toast } from 'react-toastify';
import './Table.css';

const Remediation = () => {
  const [tasks, setTasks] = useState([]);
  
  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      const res = await remediationAPI.getTasks();
      setTasks(res.data);
    } catch (err) {
      toast.error('Failed to load tasks');
    }
  };

  const handleStatusChange = async (id, status) => {
    try {
      await remediationAPI.updateStatus(id, status);
      toast.success('Status updated');
      fetchTasks();
    } catch (err) {
      toast.error('Failed to update status');
    }
  };

  return (
    <div>
      <h1>Remediation Tasks</h1>
      
      <div className="card table-container" style={{ marginTop: '1.5rem' }}>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Vuln ID</th>
              <th>Assigned To</th>
              <th>Priority</th>
              <th>Status</th>
              <th>Deadline</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {tasks.map(t => (
              <tr key={t.id}>
                <td>{t.id}</td>
                <td>{t.vulnerability_id}</td>
                <td>{t.assigned_to}</td>
                <td>{t.priority}</td>
                <td>
                  <span className={`status-badge ${t.status === 'resolved' ? 'completed' : t.status === 'in_progress' ? 'running' : 'pending'}`}>
                    {t.status}
                  </span>
                </td>
                <td>{new Date(t.sla_deadline).toLocaleDateString()}</td>
                <td>
                  <select 
                    value={t.status} 
                    onChange={e => handleStatusChange(t.id, e.target.value)}
                    style={{ padding: '0.25rem', fontSize: '0.8rem' }}
                  >
                    <option value="open">Open</option>
                    <option value="in_progress">In Progress</option>
                    <option value="resolved">Resolved</option>
                  </select>
                </td>
              </tr>
            ))}
            {tasks.length === 0 && (
              <tr>
                <td colSpan="7" style={{ textAlign: 'center' }}>No remediation tasks assigned</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Remediation;
