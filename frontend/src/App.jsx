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
  const [message, setMessage] = useState('');
  const [examples, setExamples] = useState([]);
  const [modelInfo, setModelInfo] = useState(null);
  const [status, setStatus] = useState('idle');
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [liveAnnouncement, setLiveAnnouncement] = useState('');
  const textareaRef = useRef(null);
  const detectorRef = useRef(null);
  const resultRef = useRef(null);
  const isMountedRef = useRef(true);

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
    return () => { isMountedRef.current = false; };
  }, []);

  const handleSubmit = useCallback(async () => {
    const text = message.trim();
    if (!text) return;
    setStatus('loading');
    setError(null);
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

  const handleClear = useCallback(() => {
    setMessage('');
    setResult(null);
    setError(null);
    setStatus('idle');
    setTimeout(() => textareaRef.current?.focus(), 0);
  }, []);

  const scrollToEl = useCallback((el) => {
    if (!el) return;
    const reduce = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
  }, []);

  const handleExampleSelect = useCallback((text) => {
    setMessage(text);
    setResult(null);
    setError(null);
    setStatus('idle');
    // Bring the user back up to the input box
    scrollToEl(detectorRef.current);
    setTimeout(() => textareaRef.current?.querySelector('textarea')?.focus({ preventScroll: true }), 400);
  }, [scrollToEl]);

  // As soon as "Check message" is pressed, glide down to the result area
  useEffect(() => {
    if (status === 'loading') scrollToEl(resultRef.current);
  }, [status, scrollToEl]);

  const announce = useCallback((msg) => {
    setLiveAnnouncement(msg);
    setTimeout(() => setLiveAnnouncement(''), 1000);
  }, []);

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <a className="brand" href="#top" aria-label="SMS Spam Detector home">
            <span className="brand-mark" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M12 2.8 19 5.7v5.1c0 4.8-2.9 8.2-7 10.4-4.1-2.2-7-5.6-7-10.4V5.7l7-2.9Z" />
                <path d="m8.8 11.8 2.1 2.1 4.4-4.5" />
              </svg>
            </span>
            <span>SMS Spam Detector</span>
          </a>
          <nav className="header-nav" aria-label="Main navigation">
            <a className="nav-link active" href="#detector">Detector</a>
            <a className="nav-link" href="#about">About</a>
          </nav>
        </div>
      </header>

      <main className="main" id="top">
        <div className="live-region" role="status" aria-live="polite" aria-atomic="true">
          {liveAnnouncement}
        </div>

        <section className="hero">
          <span className="eyebrow">SMART MESSAGE CHECK</span>
          <h1>Know what’s in your inbox.</h1>
          <p>Check whether a text message is spam or legitimate.</p>
        </section>

        <section className="detector-card" id="detector" ref={detectorRef} aria-labelledby="detector-heading">
          <div className="section-heading">
            <div>
              <span className="section-kicker">MESSAGE ANALYSIS</span>
              <h2 id="detector-heading">Check a message</h2>
            </div>
            <span className="privacy-note">
              <span className="status-dot" /> Private & secure
            </span>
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
        </section>

        <ExampleGallery
          examples={examples}
          onSelect={handleExampleSelect}
          disabled={status === 'loading'}
        />

        <section className="result-area" id="result" ref={resultRef} aria-label="Classification result">
          {status === 'loading' && <Loading />}
          {status === 'error' && <ErrorPanel message={error} onRetry={handleSubmit} />}
          {status === 'success' && result && <ResultPanel result={result} onAnnounce={announce} />}
          {status === 'idle' && <EmptyState />}
        </section>

        {modelInfo && (
          <div id="about" className="about-section">
            <div className="about-intro">
              <span className="section-kicker">TRANSPARENCY</span>
              <h2>About the model</h2>
              <p>Explore the model details and evaluation metrics behind each prediction.</p>
            </div>
            <ModelInfoSection modelInfo={modelInfo} />
          </div>
        )}
      </main>

      <footer className="footer">
        <div className="footer-content">
          <span className="footer-brand">SMS Spam Detector</span>
          <p>Classification runs on the backend. Your messages are not stored.</p>
        </div>
      </footer>
    </div>
  );
}

export default App;