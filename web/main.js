// Minimal JS: CTA handlers and accessible keyboard interaction for the demo hero.
// No frameworks required.

document.addEventListener('DOMContentLoaded', () => {
  const enterBtn = document.getElementById('enterBtn');
  const registerBtn = document.getElementById('registerBtn');
  const docsBtn = document.getElementById('docsBtn');
  const contactBtn = document.getElementById('contactBtn');

  enterBtn?.addEventListener('click', () => {
    window.location.href = 'dashboard.html';
  });

  registerBtn?.addEventListener('click', () => {
    // For this demo, registration is not implemented, so we redirect to the dashboard or settings
    if(confirm('Registration flow is not part of this demo. Go to Dashboard?')) {
        window.location.href = 'dashboard.html';
    }
  });

  docsBtn?.addEventListener('click', () => {
    // Redirect to repo or internal help if available. For now, alert is fine but let's make it cleaner.
    alert('Full documentation is available in the README.md file.');
  });

  contactBtn?.addEventListener('click', () => {
    window.location.href = 'mailto:support@emqueue.demo';
  });

  // Improves keyboard a11y for the CTAs
  [enterBtn, registerBtn].forEach(btn => {
    if (!btn) return;
    btn.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        btn.click();
      }
    });
  });
});
