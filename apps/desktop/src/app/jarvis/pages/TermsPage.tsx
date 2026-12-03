export default function TermsPage() {
  return (
    <div className="page-content">
      <h1>Terms of Service</h1>
      <p className="page-subtitle">Last updated: November 2026</p>

      <section className="terms-section">
        <h2>1. Acceptance of Terms</h2>
        <p>By accessing and using Jarvis, you accept and agree to be bound by the terms and provisions of this agreement.</p>
      </section>

      <section className="terms-section">
        <h2>2. Description of Service</h2>
        <p>Jarvis is an AI-powered personal assistant that helps you with tasks, answers questions, and assists with various activities through natural conversation.</p>
      </section>

      <section className="terms-section">
        <h2>3. User-Generated Content</h2>
        <p>You retain all rights to content you provide to Jarvis. You grant Jarvis permission to use your content as needed to provide the service.</p>
      </section>

      <section className="terms-section">
        <h2>4. Privacy</h2>
        <p>Your privacy is important to us. Please review our Privacy Policy, which explains how we handle your data.</p>
        <a href="/privacy" className="link">View Privacy Policy</a>
      </section>

      <section className="terms-section">
        <h2>5. Limitations and Disclaimers</h2>
        <p>Jarvis is provided "as is" without warranties of any kind. We do not guarantee that Jarvis will be error-free or uninterrupted.</p>
      </section>

      <section className="terms-section">
        <h2>6. Changes to Terms</h2>
        <p>We may update these terms from time to time. We will notify you of any changes by posting the new terms on this page.</p>
      </section>
    </div>
  );
}
