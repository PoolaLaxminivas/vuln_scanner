import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { assetsAPI } from '../api/axiosConfig';

const AssetDetail = () => {
  const { id } = useParams();
  const [asset, setAsset] = useState(null);

  useEffect(() => {
    assetsAPI.get(id).then(res => setAsset(res.data)).catch(console.error);
  }, [id]);

  if (!asset) return <div>Loading...</div>;
  return (
    <div className="card">
      <h1>Asset Detail: {asset.name}</h1>
      <pre style={{ backgroundColor: 'rgba(0,0,0,0.5)', padding: '1rem', marginTop: '1rem' }}>{JSON.stringify(asset, null, 2)}</pre>
    </div>
  );
};
export default AssetDetail;
