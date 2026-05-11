// apps/web/lib/api.ts
// ─── UNE SEULE SOURCE DE VÉRITÉ POUR TOUTES LES URLS API ────────────────────
// Le frontend Next.js appelle le backend NestJS sur le port 3001.
// Le backend NestJS appelle le microservice Python sur le port 8000.
// JAMAIS de /api/* Next.js — tout passe par NestJS.

export const NEST_API = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:3001';
export const PYTHON_API = 'http://127.0.0.1:8000/api';

// ── Helper fetch authentifié ─────────────────────────────────────────────────
export async function apiFetch(
  path: string,
  options: RequestInit = {},
): Promise<Response> {
  const token =
    typeof window !== 'undefined' ? localStorage.getItem('accessToken') : null;

  return fetch(`${NEST_API}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers ?? {}),
    },
  });
}

// ── Endpoints regroupés ───────────────────────────────────────────────────────
export const API = {
  // Auth
  login:   () => `${NEST_API}/api/auth/login`,
  me:      () => `${NEST_API}/api/auth/me`,

  // Patient
  profile: (userId: string) => `${NEST_API}/api/patients/${userId}/profile`,
  questionnaires: (userId: string) => `${NEST_API}/api/questionnaires?userId=${userId}`,
  saveQuestionnaire: () => `${NEST_API}/api/questionnaires`,

  // Secretary
  secPatients: () => `${NEST_API}/api/secretary/patients`,
  secDoctors:  () => `${NEST_API}/api/secretary/doctors`,

  // Python microservice
  suggest: () => `${PYTHON_API}/questionnaire/suggest`,
  predict: () => `${PYTHON_API}/prediction/predict`,
} as const;