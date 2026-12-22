import { actionLabel, ruleLabel } from "../scenarios";
type Step = {
  id: string;
  agent_name: string;
  action: unknown;
  observation: unknown;
  error: string | null;
};
type Finding = {
  status: string;
  expected: unknown;
  actual: unknown;
  evidence: { path: string; present: boolean };
};
export type Trace = {
  id: string;
  name: string;
  steps: Step[];
  final_response: unknown;
  result: null | { verdict: string; results: Finding[] };
};
function badge(v = "unscored") {
  return <span className={"badge " + v}>{v}</span>;
}
function csv(value: unknown) {
  let s = typeof value === "string" ? value : JSON.stringify(value ?? "");
  if (/^\s*[=+@-]|^[\t\r\n]/.test(s)) s = "'" + s;
  return '"' + s.replaceAll('"', '""') + '"';
}
function download(t: Trace, format: string) {
  const fields = [
    "id",
    "agent_name",
    "action",
    "observation",
    "error",
  ] as const;
  const body =
    format === "json"
      ? JSON.stringify(t, null, 2)
      : [
          fields.join(","),
          ...t.steps.map((s) => fields.map((f) => csv(s[f])).join(",")),
        ].join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([body], {
      type: format === "json" ? "application/json" : "text/csv",
    }),
  );
  a.download = t.id + "." + format;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
export default function TraceViewer({
  rows,
  t,
  open,
  replay,
  played,
  compact = false,
}: {
  compact?: boolean;
  rows: Trace[];
  t?: Trace;
  open: (id: string) => void;
  replay: () => void;
  played?: Step[];
}) {
  return (
    <div
      className={
        compact ? "" : "grid lg:grid-cols-[310px_1fr] gap-5 items-start"
      }
    >
      {!compact && (
        <aside className="panel overflow-hidden">
          <h2 className="pad">Trace history</h2>
          {!rows.length && (
            <p className="px-6 pb-6 text-slate-600">
              Run a demo or upload a trace with the SDK.
            </p>
          )}
          <div className="max-h-[55vh] overflow-auto">
            {rows.map((row) => (
              <button
                aria-label={
                  "View " +
                  row.name +
                  " " +
                  row.id +
                  " " +
                  (row.result?.verdict ?? "unscored")
                }
                key={row.id}
                aria-pressed={t?.id === row.id}
                className="w-full cursor-pointer text-left border-t border-slate-100 p-5 hover:bg-slate-50 aria-pressed:bg-indigo-50 flex justify-between gap-2 items-center"
                onClick={() => open(row.id)}
              >
                <span className="min-w-0">
                  <b className="block truncate">{row.name}</b>
                  <code className="text-slate-600">{row.id}</code>
                </span>
                {badge(row.result?.verdict)}
              </button>
            ))}
          </div>
        </aside>
      )}
      <section className="panel pad">
        {!t ? (
          <>
            <h2>Inspect a recording</h2>
            <p className="mt-3 text-slate-600">
              Open a trace to see each step and the rules it passed or failed.
            </p>
          </>
        ) : (
          <>
            <div className="flex flex-wrap gap-2 items-center">
              <h2 className="mr-auto break-all">{t.name}</h2>
              {badge(t.result?.verdict)}
              <button
                aria-label="Replay"
                className="btn btn-sm"
                onClick={replay}
              >
                Replay
              </button>
              {["json", "csv"].map((f) => (
                <button
                  aria-label={"Download " + f}
                  key={f}
                  className="btn btn-sm uppercase"
                  onClick={() => download(t, f)}
                >
                  ↓ {f}
                </button>
              ))}
            </div>
            <code>{t.id}</code>
            <h3 className="font-bold mt-7 mb-2">Assertions</h3>
            {!t.result && (
              <p>No checks recorded. Run an assertion through the SDK.</p>
            )}
            {t.result?.results.map((r, i) => (
              <div className="border-t border-slate-200 py-3" key={i}>
                {badge(r.status)} <code>{r.evidence.path}</code>
                <pre className="mt-1 text-slate-600">
                  Expected {ruleLabel(r.evidence.path, r.expected)} · Observed{" "}
                  {r.evidence.present
                    ? ruleLabel(r.evidence.path, r.actual)
                    : "missing"}
                </pre>
              </div>
            ))}
            <h3 className="font-bold my-4">
              {played
                ? "Recorded replay · no tools executed"
                : "Execution timeline"}
            </h3>
            {(played ?? t.steps).map((s, i) => (
              <article
                key={s.id}
                className="border-l-2 border-indigo-200 pl-4 pb-5"
              >
                <span className="text-xs text-indigo-700 font-semibold">
                  {i + 1} / {s.agent_name}
                </span>
                <pre className="font-semibold my-1">
                  {actionLabel(s.action)}
                </pre>
                <pre>{JSON.stringify(s.observation)}</pre>
                {s.error && <pre className="fail">{s.error}</pre>}
              </article>
            ))}
            <div className="bg-slate-50 rounded-lg p-4">
              <b>Final response</b>
              <pre>{JSON.stringify(t.final_response)}</pre>
            </div>
          </>
        )}
      </section>
    </div>
  );
}
