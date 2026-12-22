import { useState, useEffect, useRef } from "react";
import ThemeToggle from "./ThemeToggle";
import Dashboard from "./pages/Dashboard";
import TraceViewer, { type Trace } from "./pages/TraceViewer";
import ScenarioEditor from "./pages/ScenarioEditor";
import TraceImporter from "./pages/TraceImporter";
import VisualDiff from "./pages/VisualDiff";
import type { Scenario } from "./scenarios";
let apiKey = "dev-secret-token";
async function api(path: string, method = "GET", body?: unknown) {
  const r = await fetch("/api" + path, {
    method,
    headers: {
      "X-API-KEY": apiKey,
      ...(body ? { "Content-Type": "application/json" } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
    redirect: "error",
  });
  if (r.status === 401) throw Error("API key required");
  if (!r.ok && r.status < 500)
    throw Error((await r.json()).detail ?? "Request failed");
  if (r.status === 204) return;
  if (!r.ok)
    throw Error(
      "API request failed (" + r.status + "). Check the local server.",
    );
  return r.json();
}
function currentPath() {
  return location.pathname === "/trace-importer"
    ? "/import"
    : location.pathname;
}
export default function App() {
  const [path, route] = useState(currentPath);
  const [draft, prepare] = useState<Scenario>();
  const [connected, ready] = useState(false);
  function go(to: string, item?: Scenario) {
    if (
      document.querySelector("[data-unsaved]") &&
      !confirm("Discard unsaved changes?")
    )
      return;
    history.pushState(null, "", to);
    prepare(item);
    route(to);
    window.scrollTo(0, 0);
    if (to === "/" || to === "/diff") void open(undefined, true);
  }
  function create(item: Scenario) {
    go("/scenarios", item);
  }
  useEffect(() => {
    function pop() {
      if (
        document.querySelector("[data-unsaved]") &&
        !confirm("Discard unsaved changes?")
      ) {
        history.pushState(null, "", "/scenarios");
        return;
      }
      route(currentPath());
      prepare(undefined);
    }
    window.addEventListener("popstate", pop);
    return () => window.removeEventListener("popstate", pop);
  }, []);
  const [rows, setRows] = useState<Trace[]>([]);
  const [t, setTrace] = useState<Trace>();
  const [played, setPlayed] = useState<Trace["steps"]>();
  const [error, setError] = useState("");
  const [demo, setDemo] = useState("order-cancel");
  const [busy, setBusy] = useState(false);
  const revision = useRef(0);
  async function open(id?: string, refresh = false) {
    const seq = ++revision.current;

    try {
      if (refresh) {
        const data: Trace[] = await api("/traces");
        if (seq !== revision.current) return;
        setRows(data);
        ready(true);
        id = id ?? data[0]?.id;
      }
      const trace = id ? await api("/traces/" + id) : undefined;
      if (seq === revision.current) {
        setError("");
        setPlayed(undefined);
        setTrace(trace);
      }
    } catch (e) {
      setError(String(e));
    }
  }
  useEffect(() => {
    const seq = ++revision.current;
    let active = true;
    api("/traces")
      .then((data: Trace[]) => {
        if (!active || seq !== revision.current) return;
        setRows(data);
        ready(true);
        setTrace(data[0]);
      })
      .catch((e) => {
        if (active && seq === revision.current) setError(String(e));
      });
    return () => {
      active = false;
    };
  }, []);
  async function run() {
    setBusy(true);
    try {
      const result = await api("/scenarios/" + demo + "/run", "POST");
      await open(result.id, true);
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }
  async function replay() {
    const seq = revision.current;
    try {
      const steps = await api("/traces/" + t?.id + "/replay", "POST");
      if (seq === revision.current) setPlayed(steps);
    } catch (e) {
      setError(String(e));
    }
  }
  return (
    <>
      <header className="bg-slate-950 text-white">
        <div className="max-w-6xl mx-auto p-5 flex items-center gap-3">
          <span className="font-mono text-teal-300 text-xl">[✓]</span>
          <b className="text-xl">AgentProbe</b>
          <span className="ml-auto text-slate-300 text-sm hidden sm:block">
            Local workspace
          </span>
          <div className="ml-auto sm:ml-0">
            <ThemeToggle />
          </div>
        </div>
        <nav
          className="max-w-6xl mx-auto flex flex-wrap px-4 gap-1"
          aria-label="Workspace"
        >
          {Object.entries({
            "/": "Dashboard",
            "/scenarios": "Scenarios",
            "/import": "Import trace",
            "/diff": "Compare",
          }).map(([url, label]) => (
            <a
              key={url}
              className="px-2 sm:px-3 py-3 text-xs sm:text-sm text-slate-300 hover:text-white aria-[current=page]:text-teal-300 aria-[current=page]:border-b-2"
              href={url}
              aria-current={path === url ? "page" : undefined}
              onClick={(e) => {
                if (!e.ctrlKey && !e.metaKey) {
                  e.preventDefault();
                  if (path !== url) go(url);
                }
              }}
            >
              {label}
            </a>
          ))}
        </nav>
      </header>
      <main
        key={path}
        className="page-enter max-w-6xl mx-auto px-4 sm:px-5 py-6 sm:py-9 space-y-6"
      >
        {error &&
          (error === "Error: API key required" ? (
            <form
              className="flex flex-wrap gap-2"
              onSubmit={(e) => {
                e.preventDefault();
                apiKey = String(new FormData(e.currentTarget).get("key"));
                e.currentTarget.reset();
                void open(undefined, true);
              }}
            >
              <input
                className="input"
                name="key"
                type="password"
                required
                autoComplete="off"
                aria-label="API key"
                placeholder="Enter the server API key"
              />
              <button className="btn btn-primary">Connect</button>
            </form>
          ) : (
            <p role="alert" className="fail p-3">
              {error}
            </p>
          ))}
        {connected &&
          (path === "/scenarios" ? (
            <ScenarioEditor api={api} draft={draft} />
          ) : path === "/import" ? (
            <TraceImporter api={api} create={create} />
          ) : path === "/diff" ? (
            <VisualDiff api={api} rows={rows} create={create} />
          ) : (
            <>
              <div className="flex justify-between items-center flex-wrap gap-4">
                <div>
                  <h1 className="text-3xl font-bold tracking-tight">
                    Trace dashboard
                  </h1>
                  <p className="text-slate-600 mt-1">
                    Latest assertion result per recording
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <select
                    className="select w-full sm:w-auto"
                    aria-label="Demo scenario"
                    value={demo}
                    onChange={(e) => setDemo(e.target.value)}
                  >
                    <option value="order-cancel">Order cancellation</option>
                    <option value="wrong-owner">Wrong owner</option>
                    <option value="missing-owner">Missing evidence</option>
                  </select>
                  <button
                    disabled={busy}
                    className="btn btn-primary"
                    onClick={run}
                  >
                    Run demo
                  </button>
                  <button className="btn" onClick={() => open(undefined, true)}>
                    Refresh
                  </button>
                </div>
              </div>
              <Dashboard rows={rows} />
              <TraceViewer
                rows={rows}
                t={t}
                open={open}
                played={played}
                replay={replay}
              />
            </>
          ))}
      </main>
    </>
  );
}
