import { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { Button, Confirm, Notice } from "./components";
import { Onboarding } from "./Onboarding";
import "./styles.css";

type Connection = "checking" | "connected" | "unavailable";
function App() {
  const [page, setPage] = useState("Overview");
  const [connection, setConnection] = useState<Connection>("checking");
  const [online, setOnline] = useState(navigator.onLine);
  const [message, setMessage] = useState("");
  const [query, setQuery] = useState("");
  const [quantity, setQuantity] = useState("1");
  const [items, setItems] = useState<
    { name: string; quantity: number; id: number }[]
  >([]);
  const [error, setError] = useState("");
  const [previewState, setPreviewState] = useState("Empty");
  const search = useRef<HTMLInputElement>(null);
  const sequence = useRef(0);
  const checking = useRef(false);

  async function checkHost() {
    if (checking.current) return;
    checking.current = true;
    setConnection("checking");
    try {
      const result = await fetch("/health", {
        cache: "no-store",
        signal: AbortSignal.timeout(4000),
      });
      const data = await result.json();
      setConnection(
        result.ok && data.status === "ok" ? "connected" : "unavailable",
      );
    } catch {
      setConnection("unavailable");
    } finally {
      checking.current = false;
    }
  }
  useEffect(() => {
    void checkHost();
    const timer = window.setInterval(() => void checkHost(), 15000);
    const update = () => {
      setOnline(navigator.onLine);
      void checkHost();
    };
    window.addEventListener("online", update);
    window.addEventListener("offline", update);
    return () => {
      clearInterval(timer);
      window.removeEventListener("online", update);
      window.removeEventListener("offline", update);
    };
  }, []);
  function addItem(event: React.FormEvent) {
    event.preventDefault();
    if (!query.trim() || !/^[1-9]\d{0,3}$/.test(quantity)) {
      setError("Enter an item name and a whole quantity from 1 to 9999.");
      search.current?.focus();
      return;
    }
    setItems([
      ...items,
      {
        name: query.trim(),
        quantity: Number(quantity),
        id: ++sequence.current,
      },
    ]);
    setMessage(query.trim() + " added to preview.");
    setQuery("");
    setQuantity("1");
    setError("");
    search.current?.focus();
  }
  const modules = [
    "Billing",
    "Products",
    "Inventory",
    "Customers",
    "Suppliers",
    "Purchases",
    "Accounting",
    "Reports",
    "Backup center",
    "Users",
    "Devices",
  ];
  return (
    <>
      <a className="skip" href="#main">
        Skip to content
      </a>
      <aside className="sidebar">
        <a className="brand" href="#main" onClick={() => setPage("Overview")}>
          <span className="mark">P</span>Private POS
        </a>
        <p className="tagline">
          Your Business. Your Data.
          <br />
          Your Control.
        </p>
        <nav aria-label="Workspace">
          <p className="nav-label">WORKSPACE</p>
          {["Overview", "Design system"].map((name) => (
            <Button
              key={name}
              className={page === name ? "nav active" : "nav"}
              aria-current={page === name ? "page" : undefined}
              onClick={() => {
                setPage(name);
                setMessage("");
              }}
            >
              {name}
            </Button>
          ))}
        </nav>
        <div className="sidebar-foot">
          <span className="small-dot" />
          <div>
            Customer-controlled
            <br />
            <small>Local host foundation</small>
          </div>
        </div>
      </aside>
      <div className="workspace">
        <header>
          <span>
            Workspace / <strong>{page}</strong>
          </span>
          <span className="pill">Development build</span>
        </header>
        <main id="main" tabIndex={-1}>
          <div className="heading">
            <div>
              <p className="eyebrow">PRIVATE POS</p>
              <h1>
                {page === "Overview"
                  ? "A place for your business."
                  : "Designed for the counter."}
              </h1>
              <p className="subtitle">
                {page === "Overview"
                  ? "Your local workspace is taking shape."
                  : "Keyboard-ready controls and clear feedback for everyday work."}
              </p>
            </div>
          </div>
          <section className="connection" aria-label="Host connection">
            <div role="status" aria-live="polite">
              <span className={"dot " + connection} />
              <strong>
                {connection === "connected"
                  ? "Local host connected"
                  : connection === "checking"
                    ? "Checking local host…"
                    : "Local host unavailable"}
              </strong>
              <p>
                {connection === "unavailable"
                  ? "Keep this page open. Your practice input stays here while you reconnect."
                  : "The host runs on this device."}{" "}
                {!online && "Browser reports no network connection."}
              </p>
            </div>
            <Button
              onClick={() => void checkHost()}
              disabled={connection === "checking"}
            >
              Check connection
            </Button>
          </section>
          {page === "Overview" ? (
            <>
              <Onboarding />
              <section className="welcome card">
                <div>
                  <p className="eyebrow">GETTING STARTED</p>
                  <h2>Build on a private foundation.</h2>
                  <p>
                    Explore the interface controls alongside your local business setup.
                  </p>
                  <Button
                    className="primary"
                    onClick={() => setPage("Design system")}
                  >
                    Explore design system <span aria-hidden="true">→</span>
                  </Button>
                </div>
                <div className="foundation">
                  <span aria-hidden="true">✓</span>
                  <h3>Foundation verified</h3>
                  <p>
                    Encrypted database initialization
                    <br />
                    Process recovery verified
                  </p>
                  <small>Foundation verification · P01</small>
                </div>
              </section>
              <section className="card">
                <div className="section-heading">
                  <h2>Business tools</h2>
                  <span className="muted">Planned modules</span>
                </div>
                <p className="muted">
                  These modules become available as development progresses.
                </p>
                <ul className="modules">
                  {modules.map((name) => (
                    <li key={name}>
                      <span>{name}</span>
                      <small>In development</small>
                    </li>
                  ))}
                </ul>
              </section>
            </>
          ) : (
            <>
              <div className="preview-label">
                <strong>Interaction preview</strong>
                <span>
                  Practice items stay in this page until reload. Billing becomes
                  available in P06.
                </span>
              </div>
              <div className="preview-grid">
                <section className="card">
                  <h2>Item entry</h2>
                  <p className="muted">
                    Try a name or barcode, then press Enter.
                  </p>
                  <form onSubmit={addItem} noValidate>
                    <label htmlFor="item">Item name or barcode</label>
                    <input
                      id="item"
                      ref={search}
                      value={query}
                      maxLength={120}
                      onChange={(event) => setQuery(event.target.value)}
                      aria-invalid={!!error}
                      aria-describedby={error ? "entry-error" : undefined}
                      autoComplete="off"
                    />
                    <label htmlFor="quantity">Quantity</label>
                    <input
                      id="quantity"
                      className="quantity"
                      inputMode="numeric"
                      value={quantity}
                      maxLength={4}
                      onChange={(event) => setQuantity(event.target.value)}
                      aria-invalid={!!error}
                      aria-describedby={error ? "entry-error" : undefined}
                    />
                    {error && (
                      <div id="entry-error">
                        <Notice error>{error}</Notice>
                      </div>
                    )}
                    <button className="primary" type="submit">
                      Add to preview
                    </button>
                  </form>
                  <div className="hint">
                    <kbd>Tab</kbd> Move between controls <br />
                    <kbd>Enter</kbd> Add item <br />
                    <kbd>Esc</kbd> Close a dialog
                  </div>
                </section>
                <section className="card">
                  <div className="section-heading">
                    <h2>Practice basket</h2>
                    <span className="pill">{items.length} items</span>
                  </div>
                  {!items.length ? (
                    <div className="empty">
                      <span aria-hidden="true">＋</span>
                      <h3>Your basket is empty</h3>
                      <p>Add a practice item to try the controls.</p>
                    </div>
                  ) : (
                    <ul className="basket">
                      {items.map((item) => (
                        <li key={item.id}>
                          <div>
                            <strong>{item.name}</strong>
                            <span>Quantity {item.quantity}</span>
                          </div>
                          <Button
                            aria-label={"Remove " + item.name}
                            onClick={() => {
                              setItems(
                                items.filter((row) => row.id !== item.id),
                              );
                              setMessage(item.name + " removed.");
                              search.current?.focus();
                            }}
                          >
                            Remove
                          </Button>
                        </li>
                      ))}
                    </ul>
                  )}
                  <Confirm
                    disabled={!items.length}
                    onConfirm={() => {
                      setItems([]);
                      setMessage("Practice basket cleared.");
                    }}
                  />
                  <div
                    className="sr-only"
                    role="status"
                    aria-live="polite"
                    aria-atomic="true"
                  >
                    {message}
                  </div>
                </section>
              </div>
              <section className="card">
                <div className="section-heading">
                  <h2>Feedback states</h2>
                  <span className="muted">Component preview</span>
                </div>
                <label htmlFor="state">Preview state</label>
                <select
                  id="state"
                  value={previewState}
                  onChange={(event) => setPreviewState(event.target.value)}
                >
                  {[
                    "Empty",
                    "Loading",
                    "Success",
                    "Error",
                    "Offline",
                    "Permission denied",
                  ].map((state) => (
                    <option key={state}>{state}</option>
                  ))}
                </select>
                <div className="state-preview">
                  {previewState === "Empty" ? (
                    <p>No records to display.</p>
                  ) : (
                    <Notice
                      error={["Error", "Permission denied"].includes(
                        previewState,
                      )}
                    >
                      {
                        (
                          {
                            Loading: "Loading records…",
                            Success: "Changes saved successfully.",
                            Error:
                              "Unable to load records. Try again when the host is available.",
                            Offline:
                              "Host disconnected. Keep this page open to retain your input.",
                            "Permission denied":
                              "Owner permission is required to view these records.",
                          } as Record<string, string>
                        )[previewState]
                      }
                    </Notice>
                  )}
                </div>
              </section>
            </>
          )}
          <footer>
            Private POS{" "}
            <span>Local-first business software · Interface foundation</span>
          </footer>
        </main>
      </div>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
