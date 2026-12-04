// Shared Supabase client for the browser.
// Requires the supabase-js UMD script to be loaded first (it defines window.supabase).
//
// The publishable key is designed to be public. Your data is protected by
// Row Level Security policies on the database, not by hiding this key.
const SUPABASE_URL = "https://ymlgtwqjvicumjeroagg.supabase.co";
const SUPABASE_PUBLISHABLE_KEY = "sb_publishable_IHFuwJYiCsnyeR3eeBBItg_NvdFRsWb";

window.sb = window.supabase.createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY);

// Returns the current session, or redirects to the login page if there is none.
window.requireSession = async function () {
  const { data: { session } } = await window.sb.auth.getSession();
  if (!session) {
    window.location.replace("/");
    return null;
  }
  return session;
};

// fetch() wrapper that attaches the user's access token for the FastAPI backend.
// supabase-js refreshes the token automatically, so read it fresh on every call.
window.authFetch = async function (url, options = {}) {
  const { data: { session } } = await window.sb.auth.getSession();
  if (!session) {
    window.location.replace("/");
    throw new Error("Not signed in");
  }
  const headers = new Headers(options.headers || {});
  headers.set("Authorization", `Bearer ${session.access_token}`);
  const response = await fetch(url, { ...options, headers });
  if (response.status === 401) {
    await window.sb.auth.signOut();
    window.location.replace("/");
  }
  return response;
};
