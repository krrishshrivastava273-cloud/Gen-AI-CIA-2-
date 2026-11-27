import React, { useState } from 'react';
import CodeInput from './components/CodeInput';
import ResultView from './components/ResultView';
import ErrorBanner from './components/ErrorBanner';
import { analyzeCode } from './api';
import './App.css';

function App() {
  const [language, setLanguage] = useState('python');
  const [code, setCode] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    if (!code.trim()) {
      setError('Please paste or write some source code before analysing.');
      return;
    }

    if (code.length > 8000) {
      setError('Code exceeds the maximum limit of 8,000 characters. Please shorten it.');
      return;
    }

    setError(null);
    setLoading(true);

    try {
      const data = await analyzeCode(language, code);
      setResult(data);
    } catch (err) {
      setError(err.message || 'Failed to analyse code. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setCode('');
    setResult(null);
    setError(null);
  };

  return (
    <div className="app-container">
      {/* Application Header */}
      <header className="app-header">
        <div className="header-badge">BTIN337 • Generative AI Applications</div>
        <h1 className="app-title">Code Optimisation & Complexity Explanation Assistant</h1>
        <p className="app-subtitle">
          Paste your code to get an AI-powered explanation, Big-O complexity breakdown,
          bottleneck identification, and an optimised version.
        </p>
      </header>

      {/* Main Interactive Area */}
      <main className="app-main">
        {/* Error Notification */}
        {error && (
          <ErrorBanner message={error} onDismiss={() => setError(null)} />
        )}

        {/* Code Input Section */}
        <CodeInput
          code={code}
          setCode={setCode}
          language={language}
          setLanguage={setLanguage}
          onAnalyze={handleAnalyze}
          onClear={handleClear}
          loading={loading}
        />

        {/* Results Section */}
        {result && (
          <ResultView
            result={result}
            originalCode={code}
          />
        )}
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <p>
          CIA-P Project for <strong>Generative AI Applications (BTIN337)</strong>
        </p>
        <p className="footer-sub">
          College Submission • Built with React, Vite & Python Flask
        </p>
      </footer>
    </div>
  );
}

export default App;
