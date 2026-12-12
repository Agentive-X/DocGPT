import { useState } from "react";
import { NoteIntakePanel } from "./NoteIntakePanel";
import { fetchSyntheticDemoNote } from "./api";
import type { DemoNote } from "./types";

export default function App() {
  const [demo, setDemo] = useState<DemoNote | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  async function loadDemo() {
    setError(null);
    setDemo(null);
    setIsLoading(true);
    try {
      setDemo(await fetchSyntheticDemoNote());
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "The synthetic demo could not be loaded.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="page-shell">
      <header className="hero">
        <p className="eyebrow">AGENTIVEX · DOCGPT</p>
        <h1>Clinical documentation, with a clinician in control.</h1>
        <p className="hero-copy">
          This prototype previews a fixed fictional note layout. It does not
          accept patient information or generate clinical content.
        </p>
      </header>

      <aside className="safety-notice" role="note">
        <strong>Synthetic demo only.</strong> Do not use for patient care or
        enter protected health information. No diagnosis, triage, treatment
        advice, chart updates, or patient messages are provided.
      </aside>

      <section className="demo-panel" aria-labelledby="demo-title">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">LOCAL PROTOTYPE</p>
            <h2 id="demo-title">Preview a fictional example</h2>
            <p>
              The API returns a fixed administrative sample. There are no text
              fields, uploads, AI services, or EHR connections.
            </p>
          </div>
          <span className="fictional-badge">FICTIONAL</span>
        </div>
        <button
          className="button-primary"
          type="button"
          onClick={loadDemo}
          disabled={isLoading}
        >
          {isLoading ? "Loading example..." : "Load synthetic note"}
        </button>
      </section>

      {error && (
        <p className="error-message" role="alert">
          {error}
        </p>
      )}

      {demo && (
        <section
          className="note-preview"
          aria-labelledby="note-title"
          aria-live="polite"
        >
          <div className="note-heading">
            <div>
              <p className="eyebrow">{demo.demo_id}</p>
              <h2 id="note-title">{demo.label}</h2>
            </div>
            <span className="fictional-badge">SYNTHETIC</span>
          </div>
          <div className="note-sections">
            {demo.sections.map((section) => (
              <article className="note-section" key={section.heading}>
                <h3>{section.heading}</h3>
                <p>{section.text}</p>
              </article>
            ))}
          </div>
          <p className="note-notice">{demo.notice}</p>
        </section>
      )}

      <footer>
        <p>
          Not for clinical use. Any future clinical workflow requires approved
          healthcare governance, privacy and security controls, clinical
          evaluation, and clinician approval.
        </p>
      </footer>
      <NoteIntakePanel />
    </main>
  );
}
