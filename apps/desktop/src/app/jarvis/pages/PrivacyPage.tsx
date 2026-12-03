export default function PrivacyPage() {
  return (
    <div className="page-content">
      <h1>Privacy Policy</h1>
      <p className="page-subtitle">Last updated: November 2026</p>

      <section className="privacy-section">
        <h2>1. Information We Collect</h2>
        <p>We collect information you provide directly to us, such as messages you send to Jarvis in your chats. This data is stored locally on your device in a SQLite database.</p>
      </section>

      <section className="privacy-section">
        <h2>2. How We Use Your Data</h2>
        <p>We use the information you provide to:</p>
        <ul>
          <li>Provide and improve the Jarvis AI assistant</li>
          <li>Maintain your conversation history</li>
          <li>Customize your experience based on your preferences</li>
          <li>Respond to your requests and questions</li>
        </ul>
      </section>

      <section className="privacy-section">
        <h2>3. Data Storage and Security</h2>
        <p>All chat data is stored locally on your device in a secure SQLite database located at <code>~/.jarvis/chat_history.db</code>. We do not collect, transmit, or store your data on any remote servers without your explicit consent.</p>
      </section>

      <section className="privacy-section">
        <h2>4. Voice Companion</h2>
        <p>The voice companion (Pet) records audio through your microphone and processes it locally using faster-whisper (offline speech-to-text) before sending to the AI model. Your voice data is not stored permanently unless you choose to save it to your chat history.</p>
      </section>

      <section className="privacy-section">
        <h2>5. Sharing Your Data</h2>
        <p>We do not share your personal data with third parties. Your data remains under your control at all times.</p>
      </section>

      <section className="privacy-section">
        <h2>6. Your Rights</h2>
        <p>You have the right to:</p>
        <ul>
          <li>Access your chat history at any time</li>
          <li>Delete your chat history</li>
          <li>Export your data</li>
          <li>Revoke access to your data</li>
        </ul>
      </section>

      <section className="privacy-section">
        <h2>7. Changes to This Policy</h2>
        <p>We may update this privacy policy from time to time. We will notify you of any changes by posting the new policy on this page.</p>
      </section>
    </div>
  );
}
