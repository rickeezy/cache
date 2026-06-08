:root {
  --bg: #12070a;
  --panel: rgba(255, 255, 255, 0.08);
  --panel-strong: rgba(255, 255, 255, 0.13);
  --text: #fff7ee;
  --muted: #d5b9aa;
  --accent: #ff4d6d;
  --accent-2: #ffd166;
  --dark: #1d0f14;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  min-height: 100vh;
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  background:
    radial-gradient(circle at top left, rgba(255, 77, 109, 0.35), transparent 30%),
    radial-gradient(circle at bottom right, rgba(255, 209, 102, 0.2), transparent 32%),
    var(--bg);
  color: var(--text);
}

button,
input {
  font: inherit;
}

.app-shell {
  width: min(1180px, 94vw);
  margin: 0 auto;
  padding: 36px 0;
}

.panel {
  background: var(--panel);
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 28px;
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.35);
  backdrop-filter: blur(18px);
}

.hero-panel {
  max-width: 760px;
  margin: 7vh auto;
  padding: 44px;
  text-align: center;
}

.eyebrow {
  margin: 0 0 8px;
  color: var(--accent-2);
  text-transform: uppercase;
  font-weight: 800;
  font-size: 0.78rem;
  letter-spacing: 0.14em;
}

h1 {
  margin: 0;
  font-size: clamp(3rem, 9vw, 7rem);
  line-height: 0.9;
  letter-spacing: -0.08em;
}

.subtitle,
.hint,
.status {
  color: var(--muted);
}

.subtitle {
  max-width: 620px;
  margin: 22px auto 30px;
  font-size: 1.08rem;
  line-height: 1.7;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  margin-bottom: 18px;
  text-align: left;
}

label {
  display: grid;
  gap: 8px;
  color: var(--muted);
  font-weight: 700;
}

input {
  width: 100%;
  border: 0;
  outline: 0;
  color: var(--text);
  background: rgba(0, 0, 0, 0.25);
  border-radius: 16px;
  padding: 16px 18px;
}

.primary-btn {
  border: 0;
  color: #18080c;
  background: linear-gradient(135deg, var(--accent-2), var(--accent));
  padding: 15px 22px;
  border-radius: 999px;
  font-weight: 900;
  cursor: pointer;
  transition: transform 0.15s ease, filter 0.15s ease;
}

.primary-btn:hover {
  transform: translateY(-2px);
  filter: brightness(1.08);
}

.game-layout {
  display: grid;
  grid-template-columns: 310px 1fr;
  gap: 22px;
}

.sidebar,
.play-area {
  padding: 24px;
}

.sidebar {
  min-height: 80vh;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.scoreboard h3 {
  margin-bottom: 12px;
}

.player-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 13px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.11);
}

.badge,
.judge-pill {
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  background: rgba(255, 209, 102, 0.18);
  color: var(--accent-2);
  padding: 5px 9px;
  font-size: 0.72rem;
  font-weight: 900;
}

.round-header {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  align-items: flex-start;
  margin-bottom: 22px;
}

#prompt-card {
  margin: 0;
  font-size: clamp(1.7rem, 4vw, 3.6rem);
  line-height: 1;
  letter-spacing: -0.04em;
}

.role-message {
  background: var(--panel-strong);
  border-radius: 18px;
  padding: 16px;
  color: var(--muted);
  margin-bottom: 20px;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
}

.joke-card {
  min-height: 170px;
  border: 1px solid rgba(255, 255, 255, 0.16);
  background: #fff7ee;
  color: #1d0f14;
  border-radius: 22px;
  padding: 18px;
  text-align: left;
  font-weight: 900;
  line-height: 1.35;
  cursor: pointer;
  box-shadow: 0 16px 30px rgba(0, 0, 0, 0.28);
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.joke-card:hover:not(:disabled) {
  transform: rotate(-1deg) translateY(-5px);
  box-shadow: 0 26px 46px rgba(0, 0, 0, 0.36);
}

.joke-card:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.selected {
  outline: 4px solid var(--accent-2);
}

.winner-banner {
  margin-top: 24px;
  border-radius: 24px;
  padding: 24px;
  background: linear-gradient(135deg, rgba(255, 209, 102, 0.22), rgba(255, 77, 109, 0.22));
  font-size: 1.4rem;
  line-height: 1.5;
}

.winner-banner span {
  color: var(--muted);
  font-size: 1rem;
}

.hidden {
  display: none !important;
}

@media (max-width: 850px) {
  .form-grid,
  .game-layout {
    grid-template-columns: 1fr;
  }

  .sidebar {
    min-height: auto;
  }

  .round-header {
    flex-direction: column;
  }
}
