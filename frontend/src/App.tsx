import { useState, useEffect, useRef } from "react";
import Dashboard from "./pages/Dashboard";
import TraceViewer, { type Trace } from "./pages/TraceViewer";
let apiKey = "dev-secret-token";
async function api(path: string, method = "GET") {
  const r = await fetch("/api" + path, {
    method,
    headers: { "X-API-KEY": apiKey },
    redirect: "error",
  });
  if (r.status === 401) throw Error("API key required");
  if (!r.ok)
    throw Error(
      "API request failed (" + r.status + "). Check the local server.",
    );
  return r.json();
}
export default function App() {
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
          <span className="ml-auto text-slate-300 text-sm">
            Local workspace
          </span>
        </div>
      </header>
      <main className="max-w-6xl mx-auto px-5 py-9 space-y-6">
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
              className="select w-auto"
              aria-label="Demo scenario"
              value={demo}
              onChange={(e) => setDemo(e.target.value)}
            >
              <option value="order-cancel">Order cancellation</option>
              <option value="wrong-owner">Wrong owner</option>
              <option value="missing-owner">Missing evidence</option>
            </select>
            <button disabled={busy} className="btn btn-primary" onClick={run}>
              Run demo
            </button>
            <button className="btn" onClick={() => open(undefined, true)}>
              Refresh
            </button>
          </div>
        </div>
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
        <Dashboard rows={rows} />
        <TraceViewer
          rows={rows}
          t={t}
          open={open}
          played={played}
          replay={replay}
        />
      </main>
    </>
  );
}
