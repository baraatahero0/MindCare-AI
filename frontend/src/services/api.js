/**
 * API Service for MindCare Assistant
 *
 * Connects the React frontend to the FastAPI backend.
 */

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8002";
const AUTH_TOKEN_KEY = "mindcare-auth-token";

export function getAuthToken() {
  return window.localStorage.getItem(AUTH_TOKEN_KEY);
}

export function setAuthToken(token) {
  if (token) {
    window.localStorage.setItem(AUTH_TOKEN_KEY, token);
  }
}

export function clearAuthToken() {
  window.localStorage.removeItem(AUTH_TOKEN_KEY);
}

async function requestJson(path, options = {}) {
  const headers = new Headers(options.headers || {});

  if (options.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  if (!options.skipAuth) {
    const token = getAuthToken();
    if (token) {
      headers.set('Authorization', `Bearer ${token}`);
    }
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  const text = await response.text();
  let payload = null;

  if (text) {
    try {
      payload = JSON.parse(text);
    } catch {
      payload = text;
    }
  }

  if (!response.ok) {
    if (response.status === 401) {
      clearAuthToken();
    }

    const detail = payload?.detail || payload?.message || `API request failed: ${response.status}`;
    throw new Error(detail);
  }

  return payload;
}

export async function registerAccount({ fullName, email, password, confirmPassword }) {
  const result = await requestJson('/auth/register', {
    method: 'POST',
    skipAuth: true,
    body: JSON.stringify({
      full_name: fullName,
      email,
      password,
      confirm_password: confirmPassword,
    }),
  });
  setAuthToken(result.token);
  return result;
}

export async function loginAccount({ email, password }) {
  const result = await requestJson('/auth/login', {
    method: 'POST',
    skipAuth: true,
    body: JSON.stringify({
      email,
      password,
    }),
  });
  setAuthToken(result.token);
  return result;
}

export async function logoutAccount() {
  try {
    await requestJson('/auth/logout', {
      method: 'POST',
    });
  } finally {
    clearAuthToken();
  }
}

export async function getCurrentUser() {
  return requestJson('/auth/me');
}

export async function changePassword(currentPassword, newPassword, confirmNewPassword) {
  return requestJson('/auth/change-password', {
    method: 'PUT',
    body: JSON.stringify({
      current_password: currentPassword,
      new_password: newPassword,
      confirm_new_password: confirmNewPassword,
    }),
  });
}

export async function startChatSession() {
  return requestJson('/chat/session', {
    method: 'POST',
    body: JSON.stringify({}),
  });
}

export async function sendChatMessage(message, _userId = null, sessionId = null) {
  return requestJson('/chat', {
    method: 'POST',
    body: JSON.stringify({
      message,
      session_id: sessionId,
    }),
  });
}

export async function submitDailyCheckin(noteText) {
  return requestJson('/daily-checkin', {
    method: 'POST',
    body: JSON.stringify({
      note_text: noteText,
    }),
  });
}

export async function getDailyCheckinHistory() {
  return requestJson('/daily-checkin/history');
}

export async function deleteDailyCheckin(checkinId) {
  return requestJson(`/daily-checkin/${encodeURIComponent(checkinId)}`, {
    method: 'DELETE',
  });
}

export async function getDashboardSummary() {
  return requestJson('/dashboard/summary');
}

export async function getDashboardHistory() {
  return requestJson('/dashboard/history');
}

export async function getChatHistory() {
  return requestJson('/chat/history');
}

export async function getProfile() {
  return requestJson('/profile/me');
}

export async function updateProfile(profile) {
  return requestJson('/profile/me', {
    method: 'PUT',
    body: JSON.stringify(profile),
  });
}

export async function deleteChatSession(sessionId) {
  return requestJson(`/chat/history/${encodeURIComponent(sessionId)}`, {
    method: 'DELETE',
  });
}

export async function clearChatHistory() {
  return requestJson('/chat/history', {
    method: 'DELETE',
  });
}
