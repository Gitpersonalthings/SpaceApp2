import React, { useState } from 'react';
import { asteroidAPI } from '../services/api';

export const TestConnection = () => {
  const [result, setResult] = useState<any>(null);
  
  const testAPI = async () => {
    const data = await asteroidAPI.calculate(500, 20);
    setResult(data);
  };

  return (
    <div style={{position: 'fixed', top: 10, right: 10, background: 'black', color: 'white', padding: 10, zIndex: 9999}}>
      <button onClick={testAPI}>Test API</button>
      {result && <pre>{JSON.stringify(result, null, 2)}</pre>}
    </div>
  );
};
