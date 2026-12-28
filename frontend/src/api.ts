import { accessToken } from "./auth";

export type Match = {
  ticket_id: string;
  category: string;
  subject: string;
  resolution_notes: string;
  tags: string[];
  created_at: string;
  score: number;
  reasons: string[];
};

export type SimilarResponse = {
  status: string;
  top_score: number;
  threshold: number;
  matches: Match[];
  guidance?: string | null;
};

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export async function findSimilar(payload: {
  subject: string;
  description: string;
  k: number;
}): Promise<SimilarResponse> {
  const token = await accessToken();
  const response = await fetch(`${API_BASE}/similar-tickets`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error(`Search failed (${response.status})`);
  return response.json();
}
