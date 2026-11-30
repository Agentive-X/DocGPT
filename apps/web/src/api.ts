import type { DemoNote } from "./types";

const API_BASE_URL = "http://127.0.0.1:8000";

function isDemoNote(value: unknown): value is DemoNote {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const candidate = value as Record<string, unknown>;
  return (
    typeof candidate.demo_id === "string" &&
    typeof candidate.label === "string" &&
    typeof candidate.notice === "string" &&
    Array.isArray(candidate.sections) &&
    candidate.sections.every(
      (section: unknown) =>
        typeof section === "object" &&
        section !== null &&
        typeof (section as Record<string, unknown>).heading === "string" &&
        typeof (section as Record<string, unknown>).text === "string",
    )
  );
}

export async function fetchSyntheticDemoNote(): Promise<DemoNote> {
  const response = await fetch(`${API_BASE_URL}/api/v1/demo-note`);

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    throw new Error("The API returned an invalid response.");
  }

  if (!response.ok) {
    throw new Error("The synthetic demo could not be loaded.");
  }
  if (!isDemoNote(payload)) {
    throw new Error("The API response did not match the expected demo format.");
  }

  return payload;
}
