import { UserManager, WebStorageStateStore } from "oidc-client-ts";

const authority = import.meta.env.VITE_OIDC_AUTHORITY as string | undefined;
const clientId = import.meta.env.VITE_OIDC_CLIENT_ID as string | undefined;
const enabled = Boolean(authority && clientId);

export const oidcEnabled = enabled;

export const userManager = enabled
  ? new UserManager({
      authority: authority!,
      client_id: clientId!,
      redirect_uri: `${window.location.origin}/callback`,
      post_logout_redirect_uri: window.location.origin,
      scope: "openid profile api",
      response_type: "code",
      userStore: new WebStorageStateStore({ store: window.sessionStorage }),
    })
  : null;

export async function handleOidcCallback(): Promise<void> {
  if (userManager && window.location.pathname === "/callback") {
    await userManager.signinRedirectCallback();
    window.history.replaceState({}, document.title, "/");
  }
}

export async function ensureSignedIn(): Promise<void> {
  if (!userManager) return;
  const user = await userManager.getUser();
  if (!user || user.expired) await userManager.signinRedirect();
}

export async function accessToken(): Promise<string | undefined> {
  if (!userManager) return undefined;
  const user = await userManager.getUser();
  return user && !user.expired ? user.access_token : undefined;
}

export async function signOut(): Promise<void> {
  await userManager?.signoutRedirect();
}
