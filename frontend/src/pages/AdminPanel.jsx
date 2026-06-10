import React, { useEffect, useState } from 'react';
import { usersAPI } from '../api/axiosConfig';
import { toast } from 'react-toastify';
import './Table.css';

const AdminPanel = () => {
  const [users, setUsers] = useState([]);

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      const res = await usersAPI.listUsers();
      setUsers(res.data);
    } catch (err) {
      toast.error('Failed to load users');
    }
  };

  const handleRoleChange = async (id, newRole) => {
    try {
      await usersAPI.updateRole(id, { role: newRole });
      toast.success('Role updated successfully');
      fetchUsers();
    } catch (err) {
      toast.error('Failed to update role');
    }
  };

  const handleDeactivate = async (id) => {
    if (window.confirm('Deactivate this user?')) {
      try {
        await usersAPI.deactivateUser(id);
        toast.success('User deactivated');
        fetchUsers();
      } catch (err) {
        toast.error('Failed to deactivate');
      }
    }
  };

  return (
    <div>
      <h1>Admin Panel</h1>
      
      <div className="card table-container" style={{ marginTop: '1.5rem' }}>
        <h2>User Management</h2>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Username</th>
              <th>Email</th>
              <th>Role</th>
              <th>Active</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {users.map(u => (
              <tr key={u.id}>
                <td>{u.id}</td>
                <td>{u.username}</td>
                <td>{u.email}</td>
                <td>
                  <select 
                    value={u.role} 
                    onChange={e => handleRoleChange(u.id, e.target.value)}
                    style={{ padding: '0.25rem', fontSize: '0.8rem' }}
                  >
                    <option value="admin">Admin</option>
                    <option value="security_analyst">Security Analyst</option>
                    <option value="soc_engineer">SOC Engineer</option>
                    <option value="auditor">Auditor</option>
                    <option value="compliance_officer">Compliance Officer</option>
                  </select>
                </td>
                <td>{u.is_active ? 'Yes' : 'No'}</td>
                <td>
                  {u.is_active && <button className="btn-danger sm" onClick={() => handleDeactivate(u.id)}>Deactivate</button>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default AdminPanel;
