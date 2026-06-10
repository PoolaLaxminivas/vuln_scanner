import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { scanningAPI } from '../api/axiosConfig';

const ScanDetail = () => {
  const { id } = useParams();
  const [data, setData] = useState(null);

  useEffect(() => {
    scanningAPI.getScanDetail(id).then(res => setData(res.data)).catch(console.error);
  }, [id]);

  if (!data) return <div>Loading...</div>;
  return (
    <div className="card">
      <h1>Scan Detail: {id}</h1>
      <pre style={{ backgroundColor: 'rgba(0,0,0,0.5)', padding: '1rem', marginTop: '1rem' }}>{JSON.stringify(data, null, 2)}</pre>
    </div>
  );
};
export default ScanDetail;
