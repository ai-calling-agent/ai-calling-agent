const status = document.querySelector('#status');
try {
  const response = await fetch('/health');
  if (!response.ok) throw new Error('API unavailable');
  status.textContent = 'API available';
} catch {
  status.textContent = 'API unavailable';
}
