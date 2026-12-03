export default function AboutPage() {
  return (
    <div className="page-content">
      <h1>About Jarvis</h1>
      <p className="page-subtitle">Your personal AI companion</p>

      <div className="about-container">
        <div className="about-logo">
          <svg viewBox="0 0 80 80" className="about-logo-svg">
            <circle cx="40" cy="40" r="38" fill="none" stroke="currentColor" strokeWidth="2"/>
            <text x="40" y="48" textAnchor="middle" fontSize="28" fontWeight="bold" fill="currentColor" fontFamily="system-ui, -apple-system, sans-serif">
              J
            </text>
            <text x="40" y="64" textAnchor="middle" fontSize="10" fill="currentColor" fontFamily="system-ui, -apple-system, sans-serif">
              A.I.
            </text>
          </svg>
        </div>

        <div className="about-content">
          <h2>Jarvis Desktop</h2>
          <p className="about-description">
            Jarvis is your personal AI assistant. It listens, thinks, and responds — always available whenever you need it.
          </p>
          <p className="about-description">
            Built with privacy-first principles. All your conversations and data stay on your device.
          </p>

          <div className="about-details">
            <p><strong>Version:</strong> 1.0.0</p>
            <p><strong>Platform:</strong> Desktop App</p>
            <p><strong>Powered by:</strong> Hermes Agent</p>
            <p><strong>Last updated:</strong> November 2026</p>
          </div>

          <div className="about-links">
            <a href="/terms" className="about-link">Terms of Service</a>
            <a href="/privacy" className="about-link">Privacy Policy</a>
          </div>
        </div>
      </div>
    </div>
  );
}
