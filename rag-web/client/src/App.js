import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [query, setQuery] = useState('');
  const [summary, setSummary] = useState('');
  const [details, setDetails] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await axios.post('/api/query', { query });
      setSummary(response.data.summary);
      setDetails(response.data.details);
    } catch (error) {
      console.error('Error:', error);
      if (error.response && error.response.data) {
        alert(`Error: ${error.response.data.error}\nOutput: ${error.response.data.output || 'No output'}\nStderr: ${error.response.data.stderr || 'No stderr'}`);
      } else {
        alert('Error: ' + error.message);
      }
    }
    setLoading(false);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Dublin City Council RAG Application</h1>
        <form onSubmit={handleSubmit}>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Enter your query"
            required
          />
          <button type="submit" disabled={loading}>
            {loading ? 'Processing...' : 'Submit'}
          </button>
        </form>
        {summary && (
          <div className="response">
            <h2>Summary</h2>
            <p>{summary}</p>
          </div>
        )}
        {details && (
          <div className="response">
            <h2>Details</h2>
            <pre>{details}</pre>
          </div>
        )}
      </header>
    </div>
  );
}

export default App;