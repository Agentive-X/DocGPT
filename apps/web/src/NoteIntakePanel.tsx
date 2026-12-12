import { useState, type FormEvent } from "react";

const API_BASE_URL = "http://127.0.0.1:8000";

type Finding = { rule_id: string; description: string; line: number };
type NoteIntakeResult = {
  status: "urgent_escalation" | "draft_requires_clinician_review";
  escalation: Finding[];
  escalation_message: string | null;
  sections: { heading: string; lines: string[] }[];
  limitations: string[];
};

export function NoteIntakePanel() {
  const [dictation, setDictation] = useState("");
  const [result, setResult] = useState<NoteIntakeResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [identifiers, setIdentifiers] = useState<Finding[]>([]);
  const [loading, setLoading] = useState(false);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setResult(null);
    setError(null);
    setIdentifiers([]);
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/note-intake`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ dictation }),
      });
      const payload = (await response.json().catch(() => null)) as
        | (NoteIntakeResult & { detail?: unknown })
        | null;
      if (!response.ok) {
        const detail = payload?.detail as { message?: string; identifiers?: Finding[] } | unknown[] | undefined;
        if (detail && !Array.isArray(detail) && detail.message) {
          setIdentifiers(detail.identifiers ?? []);
          throw new Error(detail.message);
        }
        throw new Error("Enter between 10 and 20,000 characters of synthetic dictation.");
      }
      setResult(payload);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "The intake request failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section aria-labelledby="intake-title" className="intake-panel">
      <p className="eyebrow">NOTE INTAKE · SYNTHETIC TEXT ONLY</p>
      <h2 id="intake-title">Sort dictation into a draft note</h2>
      <p>
        Paste synthetic or de-identified dictation. Label sections with <code>S:</code>, <code>O:</code>,{" "}
        <code>A:</code>, <code>P:</code>, <code>Meds:</code> or <code>Allergies:</code>. DocGPT rejects text with
        patient identifiers, escalates urgent symptoms, and sorts your words verbatim. It adds no clinical content.
      </p>
      <form onSubmit={submit}>
        <label htmlFor="dictation">Dictation</label>
        <textarea id="dictation" rows={8} maxLength={20_000} value={dictation} onChange={(e) => setDictation(e.target.value)} disabled={loading} />
        <button type="submit" disabled={loading || dictation.trim().length < 10}>
          {loading ? "Checking…" : "Create draft"}
        </button>
      </form>
      {error && (
        <div role="alert">
          <p>{error}</p>
          {identifiers.length > 0 && (
            <ul>{identifiers.map((f) => <li key={`${f.rule_id}-${f.line}`}>Line {f.line}: {f.description}</li>)}</ul>
          )}
        </div>
      )}
      {result && (
        <div aria-live="polite">
          {result.status === "urgent_escalation" && (
            <div role="alert" className="urgent-banner">
              <strong>{result.escalation_message}</strong>
              <ul>{result.escalation.map((f) => <li key={`${f.rule_id}-${f.line}`}>Line {f.line}: {f.description}</li>)}</ul>
            </div>
          )}
          <p><strong>Draft — requires clinician review</strong></p>
          {result.sections.map((section) => (
            <div key={section.heading}>
              <h3>{section.heading}</h3>
              <ul>{section.lines.map((line, index) => <li key={index}>{line}</li>)}</ul>
            </div>
          ))}
          <ul>{result.limitations.map((item) => <li key={item}>{item}</li>)}</ul>
        </div>
      )}
    </section>
  );
}
