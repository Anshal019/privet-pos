import { useEffect, useState } from "react";
import { Notice } from "./components";

type User = {id:number; username:string; display_name:string; role:string};

export function Identity() {
  const [businessReady, setBusinessReady] = useState(false);
  const [setupToken, setSetupToken] = useState("");
  const [ownerExists, setOwnerExists] = useState(false);
  const [user, setUser] = useState<User | null>(null);
  const [csrf, setCsrf] = useState("");
  const [users, setUsers] = useState<User[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [username, setUsername] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("cashier");
  const [approvalPassword, setApprovalPassword] = useState("");

  async function refresh() {
    try {
      const [setupResponse, statusResponse] = await Promise.all([
        fetch("/v1/setup", {cache:"no-store"}),
        fetch("/v1/identity/status", {cache:"no-store"})
      ]);
      if (!setupResponse.ok || !statusResponse.ok) throw new Error();
      const setup = await setupResponse.json();
      const status = await statusResponse.json();
      setBusinessReady(!!setup.profile);
      setSetupToken(setup.setup_token || "");
      setOwnerExists(status.owner_exists);
      setUser(status.user);
      setCsrf(status.csrf_token || "");
      if (status.user && ["owner","manager"].includes(status.user.role)) {
        const accounts = await fetch("/v1/identity/users", {cache:"no-store"});
        if (accounts.ok) setUsers((await accounts.json()).users);
      } else setUsers([]);
    } catch {
      setError("Account status is unavailable. Check the local host and retry.");
    }
  }
  useEffect(() => { void refresh(); }, []);

  async function submit(event: React.FormEvent) {
    event.preventDefault(); setBusy(true); setError(""); setMessage("");
    try {
      const endpoint = !ownerExists ? "/v1/identity/owner" : !user ? "/v1/identity/login" : "/v1/identity/users";
      const body = !ownerExists
        ? {username, display_name:displayName, password}
        : !user ? {username, password}
          : {username, display_name:displayName, password, role, approver_password:approvalPassword};
      const response = await fetch(endpoint, {
        method:"POST", headers:{"Content-Type":"application/json",
          ...(!ownerExists ? {"X-Setup-Token":setupToken} : user ? {"X-Pos-Csrf":csrf} : {})},
        body:JSON.stringify(body)
      });
      if (!response.ok) {
        setError(response.status === 401 ? "Invalid username or password." :
          response.status === 409 ? "That account already exists or setup has changed. Refresh account status." :
          response.status === 403 ? "Permission or approval was denied." :
          "Check the account fields. Passwords need at least 12 characters.");
        return;
      }
      setPassword(""); setApprovalPassword(""); setUsername(""); setDisplayName("");
      setMessage(!ownerExists ? "Owner account created. Sign in to manage users." :
        !user ? "Signed in on this device." : "Account created with recorded approval.");
      await refresh();
    } catch { setError("The local host did not confirm the action. Check account status before retrying."); }
    finally { setBusy(false); }
  }

  async function action(endpoint:string, result:string) {
    setBusy(true); setError(""); setMessage("");
    try {
      const response = await fetch(endpoint, {method:"POST", headers:{"X-Pos-Csrf":csrf}});
      if (!response.ok) throw new Error();
      setMessage(result); await refresh();
    } catch { setError("The action could not be confirmed. Refresh account status."); }
    finally { setBusy(false); }
  }

  if (!businessReady) return null;
  const managing = !!user && ["owner","manager"].includes(user.role);
  return <section className="card" aria-labelledby="identity-title">
    <div className="section-heading"><h2 id="identity-title">Accounts and permissions</h2>
      {user && <span className="pill">{user.role}</span>}</div>
    {error && <Notice error>{error}</Notice>}
    {message && <Notice>{message}</Notice>}
    {user && <p>Signed in as <strong>{user.display_name}</strong> ({user.username}).</p>}
    {(!ownerExists || !user || managing) && <form onSubmit={event => void submit(event)}>
      <h3>{!ownerExists ? "Create owner account" : !user ? "Sign in" : "Grant account access"}</h3>
      <p className="muted">{!ownerExists
        ? "Create the first owner after business setup. Keep the password with the business owner."
        : !user ? "Accounts work without an internet connection."
          : user.role === "manager" ? "Managers may approve cashier accounts with their password."
            : "Owners may approve manager, cashier and accountant accounts with their password."}</p>
      <div className="setup-grid">
        <div><label htmlFor="identity-username">Username</label><input id="identity-username" required
          minLength={3} maxLength={40} pattern="[A-Za-z][A-Za-z0-9._-]*" autoComplete={user ? "off" : "username"}
          value={username} onChange={event => setUsername(event.target.value)}/></div>
        {(!ownerExists || managing) && <div><label htmlFor="identity-name">Display name</label>
          <input id="identity-name" required maxLength={80} value={displayName}
            onChange={event => setDisplayName(event.target.value)}/></div>}
        <div><label htmlFor="identity-password">{managing ? "New account password" : "Password"}</label>
          <input id="identity-password" type="password" required minLength={12} maxLength={128}
            autoComplete={managing || !ownerExists ? "new-password" : "current-password"}
            value={password} onChange={event => setPassword(event.target.value)}/></div>
        {managing && <><div><label htmlFor="identity-role">Role</label>
          <select id="identity-role" value={role} onChange={event => setRole(event.target.value)}>
            {(user.role === "manager" ? ["cashier"] : ["cashier","manager","accountant"])
              .map(value => <option key={value}>{value}</option>)}</select></div>
          <div><label htmlFor="identity-approval">Your password to approve this grant</label>
            <input id="identity-approval" type="password" required minLength={12} maxLength={128}
              autoComplete="current-password" value={approvalPassword}
              onChange={event => setApprovalPassword(event.target.value)}/></div></>}
      </div>
      <button className="primary" type="submit" disabled={busy}>
        {!ownerExists ? "Create owner" : !user ? "Sign in" : "Approve and create account"}
      </button>
    </form>}
    {user && <><button type="button" disabled={busy} onClick={() => void action("/v1/identity/logout", "Signed out.")}>Sign out</button>
      {managing && <div><h3>Accounts</h3><ul className="basket">{users.map(account => <li key={account.id}>
        <div><strong>{account.display_name}</strong><span>{account.username} · {account.role}</span></div>
        {user.role === "owner" && <button type="button" disabled={busy}
          aria-label={`Revoke sessions for ${account.username}`}
          onClick={() => void action(`/v1/identity/users/${account.id}/revoke`, `Sessions revoked for ${account.username}.`)}>
          Revoke sessions</button>}
      </li>)}</ul></div>}
    </>}
  </section>;
}
