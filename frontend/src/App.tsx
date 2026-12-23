import { flushSync } from "react-dom";
import { notify } from "./notify";
import logo from "./assets/logo/agentprobe.svg";
import { useState, useEffect, useRef } from "react";
import ThemeToggle from "./ThemeToggle";

import TraceViewer, { type Trace } from "./pages/TraceViewer";
import type { Scenario } from "./scenarios";
import { api } from "./session";
import Navbar from "./pages/Navbar";
import { lazy, Suspense } from "react";
const ScenarioEditor = lazy(() => import("./pages/ScenarioEditor"));
const TraceImporter = lazy(() => import("./pages/TraceImporter"));
const VisualDiff = lazy(() => import("./pages/VisualDiff"));
const Dashboard = lazy(() => import("./pages/Dashboard"));
const TraceTimeline = lazy(() => import("./pages/TraceTimeline"));
async function historyRows() {
  const rows: Trace[] = [];
  for (;;) {
    const page = await api("/traces/my?limit=100&offset=" + rows.length);
    rows.push(...page.items);
    if (!page.has_more) return rows;
  }
}
function currentPath() {
  if (location.pathname === "/dashboard") return "/";
  if (location.pathname === "/visual-diff") return "/diff";
  return location.pathname === "/trace-importer"
    ? "/import"
    : location.pathname;
}
function changePage(update: () => void) {
  if (
    !document.startViewTransition ||
    matchMedia("(prefers-reduced-motion: reduce)").matches
  ) {
    update();
    return;
  }
  document.startViewTransition(() => flushSync(update));
}
export default function App({ email }: { email: string }) {
  const [path, route] = useState(currentPath);
  const timelineId = /^\/timeline\/([a-zA-Z0-9_-]{1,100})\/?$/.exec(path)?.[1];
  const [draft, prepare] = useState<Scenario>();
  const [connected, ready] = useState(false);
  function go(to: string, item?: Scenario) {
    if (
      document.querySelector("[data-unsaved]") &&
      !confirm("Discard unsaved changes?")
    )
      return;
    changePage(() => {
      history.pushState(null, "", to);
      prepare(item);
      route(to);
      if (to.startsWith("/trace/")) void open(to.slice(7));
      window.scrollTo(0, 0);
      if (!timelineId && (to === "/" || to === "/diff"))
        void open(undefined, true);
    });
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
      changePage(() => {
        route(currentPath());
        if (location.pathname.startsWith("/trace/"))
          void open(location.pathname.slice(7));
        prepare(undefined);
      });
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
        ready(false);
        const data: Trace[] = await historyRows();
        if (seq !== revision.current) return;
        setRows(data);
        ready(true);
        id = id ?? data[0]?.id;
      }
      const trace = id ? await api("/traces/by-id/" + id) : undefined;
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
    if (timelineId) return;
    const seq = ++revision.current;
    let active = true;
    historyRows()
      .then((data: Trace[]) => {
        if (!active || seq !== revision.current) return;
        setRows(data);
        ready(true);
        setTrace(
          data.find((t) => location.pathname === "/trace/" + t.id) ?? data[0],
        );
      })
      .catch((e) => {
        if (active && seq === revision.current) setError(String(e));
      });
    return () => {
      active = false;
    };
  }, [timelineId]);
  async function run() {
    setBusy(true);
    try {
      const result = await api("/scenarios/" + demo + "/run", "POST");
      await open(result.id, true);
      notify("Scenario complete · " + result.verdict);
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
        <div className="max-w-6xl mx-auto px-4 py-2 flex flex-wrap items-center justify-between gap-3">
          <a href="/" aria-label="Home" className="flex items-center gap-2">
            <img src={logo} width="36" height="36" alt="" />
            <b className="text-xl">AgentProbe</b>
          </a>
          <span className="ml-auto text-slate-300 text-sm hidden sm:block">
            Local workspace
          </span>
          <div className="order-last w-full sm:order-none sm:w-auto min-w-0">
            <Navbar email={email} />
          </div>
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
        className="workspace page-enter max-w-6xl mx-auto px-4 sm:px-5 py-6 sm:py-9 space-y-6"
      >
        {error && (
          <p role="alert" className="fail p-3">
            {error}
          </p>
        )}
        {(timelineId || connected || path === "/" || path === "/dashboard") &&
          (timelineId ? (
            <Suspense fallback={<p>Loading timeline…</p>}>
              <TraceTimeline
                key={timelineId}
                id={timelineId}
                back={() => go("/")}
              />
            </Suspense>
          ) : path.startsWith("/trace/") ? (
            <>
              <button
                aria-label="Back to dashboard"
                className="btn"
                onClick={() => go("/")}
              >
                Back to dashboard
              </button>
              <TraceViewer
                rows={rows}
                t={rows.find((r) => "/trace/" + r.id === path)}
                open={(id) => go("/trace/" + id)}
                played={played}
                replay={replay}
              />
            </>
          ) : path === "/scenarios" ? (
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
                    Each trace shows its most recent test result.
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
                    aria-label="Run demo"
                    disabled={busy}
                    className="btn btn-primary"
                    onClick={run}
                  >
                    Run demo
                  </button>
                  <button
                    aria-label="Refresh"
                    className="btn"
                    onClick={() => open(undefined, true)}
                  >
                    Refresh
                  </button>
                </div>
              </div>
              <Dashboard loading={!connected && !error} rows={rows} go={go} />
              {rows.length > 0 && (
                <TraceViewer
                  compact
                  rows={rows}
                  t={t}
                  open={open}
                  played={played}
                  replay={replay}
                />
              )}
            </>
          ))}
      </main>
    </>
  );
}
