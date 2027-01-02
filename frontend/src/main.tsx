import { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './index.css';

function App() {
  const [status, setStatus] = useState('Checking API health');

  useEffect(() => {
    const controller = new AbortController();
    const baseUrl = import.meta.env.VITE_API_BASE_URL || '';
    fetch(`${baseUrl.replace(/\/$/, '')}/health`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error('API unavailable');
        setStatus('API available');
      })
      .catch(() => {
        if (!controller.signal.aborted) setStatus('API unavailable');
      });
    return () => controller.abort();
  }, []);

  return (
    <main>
      <h1>AI Calling Agent</h1>
      {window.location.pathname === '/test-route' && <p>Frontend route check</p>}
      <p role="status">{status}</p>
    </main>
  );
}

const root = document.getElementById('root');
if (!root) throw new Error('Application root is missing');
createRoot(root).render(<App />);
