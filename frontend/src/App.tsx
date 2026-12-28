import { FormEvent, useEffect, useState } from "react";
import { findSimilar, SimilarResponse } from "./api";
import { ensureSignedIn, handleOidcCallback, oidcEnabled } from "./auth";

const presets = [
  {
    label: "Revenue chart empty",
    category: "Rendering",
    subject: "Chart shows nothing for the revenue tab",
    description: "The revenue tab on the main dashboard is completely empty for this customer, no bars, no error message, just white space.",
  },
  {
    label: "Timezone sync",
    category: "Sync",
    subject: "Recent transactions missing after nightly sync",
    description: "The latest transactions are missing because source exports use local time while the sync window uses UTC.",
  },
  {
    label: "Password reset",
    category: "Authentication",
    subject: "Can't log in, password reset email never arrives",
    description: "A customer requested a password reset an hour ago and says the email still hasn't shown up, even after checking spam.",
  },
  {
    label: "Snowflake",
    category: "Integration",
    subject: "Our data warehouse integration with Snowflake is failing",
    description: "Customer set up a new integration to sync data into their Snowflake warehouse and it is failing with an unclear connection error.",
  },
];

function SearchIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="11" cy="11" r="6.5" />
      <path d="m16 16 4 4" />
    </svg>
  );
}

function TicketIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z" />
      <path d="M8 8h8M8 12h8M8 16h5" />
    </svg>
  );
}

export default function App() {
  const [subject, setSubject] = useState("");
  const [description, setDescription] = useState("");
  const [k, setK] = useState(3);
  const [result, setResult] = useState<SimilarResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [activePreset, setActivePreset] = useState<string | null>(null);

  useEffect(() => {
    if (!oidcEnabled) return;
    if (window.location.pathname === "/callback") {
      handleOidcCallback().catch((caught) =>
        setError(caught instanceof Error ? caught.message : "OIDC callback failed"),
      );
    } else {
      ensureSignedIn().catch((caught) =>
        setError(caught instanceof Error ? caught.message : "Sign-in failed"),
      );
    }
  }, []);

  async function search(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      setResult(await findSimilar({ subject, description, k }));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Search failed");
    } finally {
      setLoading(false);
    }
  }

  function applyPreset(preset: (typeof presets)[number]) {
    setSubject(preset.subject);
    setDescription(preset.description);
    setActivePreset(preset.label);
    setResult(null);
    setError("");
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><span className="brand-mark">S</span><span>Solari</span></div>
        <nav aria-label="Primary navigation">
          <a className="nav-item active" href="#"><TicketIcon /> Similarity search</a>
          <a className="nav-item" href="/docs" target="_blank" rel="noreferrer"><SearchIcon /> API documentation</a>
        </nav>
        <div className="sidebar-footer">
          <span className="status-dot" />
          <div><strong>Search service</strong><small>Operational</small></div>
        </div>
      </aside>

      <div className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">Support operations</p>
            <h1>Ticket similarity</h1>
          </div>
          <div className="agent"><span>AC</span><div><strong>Alex Chen</strong><small>Support agent</small></div></div>
        </header>

        <main>
          <section className="intro">
            <h2>Find resolved precedents</h2>
            <p>Search historical support tickets to identify relevant resolutions and avoid repeated investigations.</p>
          </section>

          <section className="preset-section">
            <div className="section-heading">
              <div><h3>Sample tickets</h3><p>Start from a representative scenario</p></div>
            </div>
            <div className="preset-grid">
              {presets.map((preset) => (
                <button
                  className={`preset-card ${activePreset === preset.label ? "selected" : ""}`}
                  key={preset.label}
                  type="button"
                  onClick={() => applyPreset(preset)}
                >
                  <span className="preset-category">{preset.category}</span>
                  <strong>{preset.label}</strong>
                  <small>Use sample <span>→</span></small>
                </button>
              ))}
            </div>
          </section>

          <div className="content-grid">
            <form className="ticket-form" onSubmit={search}>
              <div className="panel-heading"><h3>New ticket</h3><span>Required fields</span></div>
              <label>
                <span>Subject</span>
                <input value={subject} onChange={(event) => { setSubject(event.target.value); setActivePreset(null); }} placeholder="Briefly summarize the issue" required />
              </label>
              <label>
                <span>Description</span>
                <textarea value={description} onChange={(event) => { setDescription(event.target.value); setActivePreset(null); }} placeholder="Include symptoms, impact, and relevant error details" required />
              </label>
              <div className="form-footer">
                <label className="result-count"><span>Results</span>
                  <select value={k} onChange={(event) => setK(Number(event.target.value))}>
                    {[1, 2, 3, 4, 5].map((value) => <option key={value} value={value}>{value}</option>)}
                  </select>
                </label>
                <button className="primary" type="submit" disabled={loading || !subject.trim() || !description.trim()}>
                  <SearchIcon /> {loading ? "Searching…" : "Find similar tickets"}
                </button>
              </div>
              {error && <p className="error">{error}</p>}
            </form>

            <section className="results-panel" aria-live="polite">
              <div className="panel-heading">
                <h3>Similar tickets</h3>
                {result?.status === "MATCHES" && <span>{result.matches.length} matches</span>}
              </div>

              {!result && (
                <div className="empty-state">
                  <div className="empty-icon"><SearchIcon /></div>
                  <h3>Ready for a search</h3>
                  <p>Enter a ticket or choose a sample to find historical precedents.</p>
                </div>
              )}

              {result?.status === "NO_STRONG_MATCH" && (
                <div className="no-match">
                  <div className="alert-icon">!</div>
                  <div>
                    <h3>No strong match</h3>
                    <p>{result.guidance}</p>
                    <small>Top score {result.top_score} · Threshold {result.threshold}</small>
                  </div>
                </div>
              )}

              {result?.matches.map((match, index) => (
                <article className="match-card" key={match.ticket_id}>
                  <div className="rank">{index + 1}</div>
                  <div className="match-body">
                    <div className="match-title">
                      <div><span className="ticket-id">{match.ticket_id}</span><h3>{match.subject}</h3></div>
                      <span className="score">{Math.round(match.score * 100)}% match</span>
                    </div>
                    <p className="meta">{match.category} · Resolved {match.created_at}</p>
                    <div className="resolution"><span>Resolution</span><p>{match.resolution_notes}</p></div>
                    <div className="reasons"><span>Why this matches</span><p>{match.reasons.join(" · ")}</p></div>
                  </div>
                </article>
              ))}
            </section>
          </div>
        </main>
      </div>
    </div>
  );
}
