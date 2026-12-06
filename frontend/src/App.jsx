import { useState, useEffect, useCallback, useRef } from 'react';
import { api } from './api';
import { TextareaWithCounter } from './components/TextareaWithCounter';
import { ButtonGroup } from './components/ButtonGroup';
import { ExampleGallery } from './components/ExampleGallery';
import { ResultPanel } from './components/ResultPanel';
import { ModelInfoSection } from './components/ModelInfoSection';
import { Loading, ErrorPanel, EmptyState } from './components/States';
import './styles/main.css';

function App() {
  // Form state
  const [message, setMessage] = useState('');
  const [originalText, setOriginalText] = useState('');

  // Data state
  const [examples, setExamples] = useState([]);
  const [modelInfo, setModelInfo] = useState(null);

  // UI state
  const [status, setStatus] = useState('idle'); // 'idle' | 'loading' | 'success' | 'error'
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [liveAnnouncement, setLiveAnnouncement] = useState('');

  // Refs
  const textareaRef = useRef(null);
  const isMountedRef = useRef(true);

  // Load examples and model info on mount
  useEffect(() => {
    isMountedRef.current = true;

    const loadData = async () => {
      try {
        const [exRes, modelRes] = await Promise.all([
          api.getExamples(),
          api.getModelInfo(),
        ]);
        if (isMountedRef.current) {
          setExamples(exRes.examples || []);
          setModelInfo(modelRes);
        }
      } catch (err) {
        console.warn('Failed to load initial data:', err);
      }
    };

    loadData();

    return () => {
      isMountedRef.current = false;
    };
  }, []);

  // Handle form submission
  const handleSubmit = useCallback(async () => {
    const text = message.trim();
    if (!text) return;

    setStatus('loading');
    setError(null);
    setOriginalText(text);

    try {
      const prediction = await api.predict(text);
      if (isMountedRef.current) {
        setResult({ ...prediction, original_text: text });
        setStatus('success');
      }
    } catch (err) {
      if (isMountedRef.current) {
        setError(err.message || 'Failed to classify message');
        setStatus('error');
      }
    }
  }, [message]);

  // Handle clear
  const handleClear = useCallback(() => {
    setMessage('');
    setResult(null);
    setError(null);
    setStatus('idle');
    setOriginalText('');
    // Focus textarea after clear
    setTimeout(() => textareaRef.current?.focus(), 0);
  }, []);

  // Handle example selection
  const handleExampleSelect = useCallback((text) => {
    setMessage(text);
    setResult(null);
    setError(null);
    setStatus('idle');
  }, []);

  // Handle retry
  const handleRetry = useCallback(() => {
    handleSubmit();
  }, [handleSubmit]);

  // Announce to screen readers
  const announce = useCallback((msg) => {
    setLiveAnnouncement(msg);
    // Clear after announcement
    setTimeout(() => setLiveAnnouncement(''), 1000);
  }, []);

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <h1>SMS Spam Detector</h1>
          <p>Check if a message is spam or legitimate</p>
        </div>
      </header>

      <main className="main">
        {/* Live region for screen reader announcements */}
        <div
          className="live-region"
          role="status"
          aria-live="polite"
          aria-atomic="true"
        >
          {liveAnnouncement}
        </div>

        <form onSubmit={(e) => e.preventDefault()}>
          <div ref={textareaRef}>
            <TextareaWithCounter
              value={message}
              onChange={setMessage}
              onSubmit={handleSubmit}
              disabled={status === 'loading'}
              error={status === 'error' ? error : null}
            />
            <ButtonGroup
              onCheck={handleSubmit}
              onClear={handleClear}
              disabled={status === 'loading'}
              loading={status === 'loading'}
            />
          </div>
        </form>

        <ExampleGallery
          examples={examples}
          onSelect={handleExampleSelect}
          disabled={status === 'loading'}
        />

        {/* Result / Loading / Error / Empty states */}
        {status === 'loading' && <Loading />}

        {status === 'error' && (
          <ErrorPanel
            message={error}
            onRetry={handleRetry}
          />
        )}

        {status === 'success' && result && (
          <ResultPanel result={result} onAnnounce={announce} />
        )}

        {status === 'idle' && !message && (
          <EmptyState />
        )}
      </main>

      {modelInfo && <ModelInfoSection modelInfo={modelInfo} />}

      <footer className="footer">
        <div className="footer-content">
          <p>SMS Spam Detector — Classification runs on the backend. No data is stored.</p>
        </div>
      </footer>
    </div>
  );
}

export default App;