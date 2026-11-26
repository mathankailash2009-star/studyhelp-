const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

async function request(path, options = {}) {
  const config = {
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  };

  const response = await fetch(`${API_BASE}${path}`, config);
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const message =
      (typeof data === "object" && data?.detail) ||
      (typeof data === "string" && data) ||
      `Request failed (${response.status})`;
    const err = new Error(message);
    err.status = response.status;
    throw err;
  }

  return data;
}

export const api = {
  // Auth & Gmail OAuth
  getMe: () => request("/api/auth/me"),
  demoLogin: () => request("/api/auth/demo-login", { method: "POST" }),
  register: (payload) =>
    request("/api/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) =>
    request("/api/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  logout: () => request("/api/auth/logout", { method: "POST" }),
  getGoogleAuthUrl: () => request("/api/auth/google/url"),
  disconnectGmail: (purgeSynced = false) =>
    request(`/api/auth/google/disconnect?purge_synced=${purgeSynced}`, {
      method: "POST",
    }),

  // Emails
  listEmails: (params = {}) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, val]) => {
      if (val !== undefined && val !== null && val !== "" && val !== "All" && val !== false) {
        query.set(key, String(val));
      }
    });
    return request(`/api/emails?${query.toString()}`);
  },
  getStats: () => request("/api/emails/stats"),
  loadDemoEmails: () => request("/api/emails/load-demo", { method: "POST" }),
  syncGmail: () => request("/api/emails/sync", { method: "POST" }),
  markRead: (id, isRead) =>
    request(`/api/emails/${id}/read?is_read=${isRead}`, { method: "PATCH" }),
  toggleStar: (id, isStarred) =>
    request(`/api/emails/${id}/star?is_starred=${isStarred}`, { method: "PATCH" }),
  archiveEmail: (id, restore = false) =>
    request(`/api/emails/${id}/archive?restore=${restore}`, { method: "PATCH" }),
  sendEmail: (payload) =>
    request("/api/emails/send", { method: "POST", body: JSON.stringify(payload) }),
  deleteEmail: (id, confirmDelete) =>
    request(`/api/emails/${id}`, {
      method: "DELETE",
      body: JSON.stringify({ confirm_delete: confirmDelete }),
    }),

  // AI Features
  summarizeEmail: (id) =>
    request(`/api/ai/summarize/${id}`, { method: "POST" }),
  categorizeEmail: (id) =>
    request(`/api/ai/categorize/${id}`, { method: "POST" }),
  smartReply: (id, payload) =>
    request(`/api/ai/smart-reply/${id}`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  getDailyInsights: () => request("/api/ai/insights"),
  askAssistant: (payload) =>
    request("/api/ai/assistant", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // Drafts
  listDrafts: () => request("/api/drafts"),
  createDraft: (payload) =>
    request("/api/drafts", { method: "POST", body: JSON.stringify(payload) }),
  updateDraft: (id, payload) =>
    request(`/api/drafts/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteDraft: (id) =>
    request(`/api/drafts/${id}`, { method: "DELETE" }),
};
