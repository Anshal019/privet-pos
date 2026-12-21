import { useEffect, useRef, useState } from "react";
import { Button, Notice } from "./components";

type Profile = {
  business_name: string; business_type: string; branch_name: string;
  counter_name: string; address: string; currency: string;
  fiscal_year_start: string; tax_registration: string; gstin: string;
  fiscal_year_end?: string;
};
const initial: Profile = {
  business_name: "", business_type: "retail", branch_name: "Main branch",
  counter_name: "Counter 1", address: "", currency: "INR",
  fiscal_year_start: "", tax_registration: "unregistered", gstin: ""
};
export function Onboarding({onSaved}: {onSaved?: () => void}) {
  const [profile, setProfile] = useState<Profile>(initial);
  const [saved, setSaved] = useState<Profile | null>(null);
  const [status, setStatus] = useState("loading");
  const [error, setError] = useState("");
  const [review, setReview] = useState(false);
  const token = useRef("");
  const requestId = useRef(crypto.randomUUID());
  const heading = useRef<HTMLHeadingElement>(null);
  const focusAfterSave = useRef(false);
  useEffect(() => {
    if (saved && focusAfterSave.current) {
      heading.current?.focus();
      focusAfterSave.current = false;
    }
  }, [saved]);
  async function load() {
    setStatus("loading"); setError("");
    try {
      const response = await fetch("/v1/setup", {cache:"no-store", signal:AbortSignal.timeout(5000)});
      if (!response.ok) throw new Error("Unable to load business setup.");
      const data = await response.json();
      token.current = data.setup_token;
      setSaved(data.profile); setStatus("ready");
    } catch {
      setStatus("unavailable");
      setError("The local host is unavailable. Reconnect and try again. Your entries remain in this page.");
    }
  }
  useEffect(() => { void load(); }, []);
  function update(field: keyof Profile, value: string) {
    setProfile(previous => ({...previous, [field]: value}));
    requestId.current = crypto.randomUUID();
  }
  async function save() {
    setStatus("saving"); setError("");
    try {
      const response = await fetch("/v1/setup", {
        method:"POST", headers:{"Content-Type":"application/json","X-Setup-Token":token.current},
        body:JSON.stringify({request_id:requestId.current, profile}),
        signal:AbortSignal.timeout(10000)
      });
      if (response.status === 409) {
        await load(); setError("Another setup was already saved. The existing configuration is shown."); return;
      }
      if (response.status === 403) {
        await load(); setError("The host restarted. Review your entries and confirm again."); return;
      }
      const data = await response.json();
      if (!response.ok) {
        setError(response.status === 422 ? "Check the fiscal start date and GSTIN. A registered business requires 15 uppercase letters or digits." : "Setup could not be saved. Try again.");
        setStatus("ready"); setReview(false); return;
      }
      focusAfterSave.current = true;
      setSaved(data.profile); setStatus("ready");
      onSaved?.();
    } catch {
      setStatus("ready");
      setError("The host did not confirm the save. Retry with the same entries to recover the result safely.");
    }
  }
  const fields: [keyof Profile, string, number][] = [
    ["business_name", "Business name", 120], ["branch_name", "Branch name", 80],
    ["counter_name", "Counter name", 80], ["address", "Business address", 500]
  ];
  if (status === "loading") return <section className="card"><Notice>Loading business setup…</Notice></section>;
  if (status === "unavailable") return <section className="card"><Notice error>{error}</Notice><Button onClick={() => void load()}>Retry setup</Button></section>;
  if (saved) return <section className="card">
    <h2 ref={heading} tabIndex={-1}>Business configured</h2>
    <Notice>Your configuration is stored on this device.</Notice>
    {error && <Notice error>{error}</Notice>}
    <dl className="profile-details">{Object.entries(saved).map(([key, value]) =>
      <div key={key}><dt>{key.replaceAll("_", " ")}</dt><dd>{value || "Not supplied"}</dd></div>)}</dl>
    <p className="muted">Set up an owner account below to control access.</p>
  </section>;
  return <section className="card">
    <h2>Set up your business</h2>
    <p className="muted">Create your business, first branch and billing counter. Review the details before saving.</p>
    {error && <Notice error>{error}</Notice>}
    {review ? <div>
      <h3>Review business details</h3>
      <dl className="profile-details">{Object.entries(profile).map(([key,value]) => <div key={key}><dt>{key.replaceAll("_"," ")}</dt><dd>{value || "Not supplied"}</dd></div>)}</dl>
      <p>Saving creates this installation’s business configuration. Profile editing is planned for a later phase.</p>
      <div className="setup-actions"><Button disabled={status === "saving"} onClick={() => setReview(false)}>Edit details</Button>
      <Button className="primary" disabled={status === "saving"} onClick={() => void save()}>{status === "saving" ? "Saving business…" : "Confirm business setup"}</Button></div>
    </div> : <form onSubmit={event => {event.preventDefault();setError("");setReview(true);}}>
      <div className="setup-grid">{fields.map(([key,label,max]) => <div key={key}><label htmlFor={key}>{label}</label>
      <input id={key} required maxLength={max} value={profile[key]} onChange={event => update(key,event.target.value)}/></div>)}
      <div><label htmlFor="business_type">Business type</label><select id="business_type" value={profile.business_type} onChange={event => update("business_type",event.target.value)}>
      {["retail","grocery","restaurant","pharmacy","service","other"].map(value => <option key={value}>{value}</option>)}</select></div>
      <div><label htmlFor="currency">Currency</label><select id="currency" value={profile.currency} onChange={event => update("currency",event.target.value)}>
      {["INR","USD","EUR","GBP"].map(value => <option key={value}>{value}</option>)}</select></div>
      <div><label htmlFor="fiscal_year_start">Fiscal year start</label><input id="fiscal_year_start" type="date" min="2000-01-01" max="2100-12-01" required aria-describedby="fiscal-help" value={profile.fiscal_year_start} onChange={event => update("fiscal_year_start",event.target.value)}/><p id="fiscal-help" className="muted">Choose the first day of the starting month.</p></div>
      <div><label htmlFor="tax_registration">GST registration</label><select id="tax_registration" value={profile.tax_registration} onChange={event => {update("tax_registration",event.target.value);if(event.target.value==="unregistered") update("gstin","");}}>
      <option value="unregistered">Unregistered</option><option value="regular">Regular</option><option value="composition">Composition</option></select></div>
      {profile.tax_registration !== "unregistered" && <div><label htmlFor="gstin">GSTIN</label><input id="gstin" required minLength={15} maxLength={15} pattern="[A-Z0-9]{15}" aria-describedby="gstin-help" value={profile.gstin} onChange={event => update("gstin",event.target.value.toUpperCase())}/><p className="muted" id="gstin-help">Registration details are recorded for later billing setup. Online registration verification is unavailable.</p></div>}
      </div><button type="submit" className="primary">Review setup</button>
    </form>}
  </section>;
}

