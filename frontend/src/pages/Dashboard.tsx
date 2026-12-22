import { useState } from "react";
import type { Trace } from "./TraceViewer";
export default function Dashboard({
  loading,
  rows,
  go,
}: {
  loading: boolean;
  rows: Trace[];
  go: (path: string) => void;
}) {
  const [q, search] = useState(""),
    [filter, select] = useState("");
  if (loading)
    return (
      <section
        aria-label="Loading traces"
        aria-busy="true"
        className="grid gap-4 md:grid-cols-3"
      >
        {[1, 2, 3].map((i) => (
          <div
            key={i}
            className="motion-safe:animate-pulse rounded-xl h-36 bg-slate-200 dark:bg-slate-700"
          />
        ))}
      </section>
    );
  const visible = rows.filter(
    (r) =>
      r.name.toLowerCase().includes(q.toLowerCase()) &&
      (!filter || (r.result?.verdict ?? "unknown") === filter),
  );
  return (
    <>
      <section className="animate-slide-up panel grid grid-cols-2 md:grid-cols-4 divide-x divide-slate-100 overflow-hidden">
        {["Total traces", "pass", "fail", "unknown"].map((key, i) => {
          const n = i
            ? rows.filter((t) => (t.result?.verdict ?? "unknown") === key)
                .length
            : rows.length;
          return (
            <div className="pad" key={key}>
              <div className="capitalize text-slate-600">{key}</div>
              <strong className="text-3xl block my-2 tabular-nums">{n}</strong>
              <div className="h-1 bg-slate-100 rounded-full">
                <div
                  className="h-full rounded-full"
                  style={{
                    width: (rows.length ? (n * 100) / rows.length : 0) + "%",
                    background: i ? "var(--" + key + ")" : "var(--accent)",
                  }}
                />
              </div>
            </div>
          );
        })}
      </section>
      <section aria-label="Trace cards" className="space-y-4">
        <div className="flex flex-wrap items-center gap-3">
          <input
            type="search"
            className="input w-full sm:w-auto"
            placeholder="Search traces"
            aria-label="Search traces"
            value={q}
            onChange={(e) => search(e.target.value)}
          />
          <select
            className="select w-auto"
            aria-label="Filter verdict"
            value={filter}
            onChange={(e) => select(e.target.value)}
          >
            <option value="">All verdicts</option>
            {["pass", "fail", "unknown"].map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
          <button
            aria-label="Add trace"
            className="btn btn-primary sm:ml-auto animate-fade-in"
            onClick={() => go("/import")}
          >
            Add trace
          </button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 animate-fade-in">
          {visible.map((t) => {
            const v = t.result?.verdict ?? "unknown";
            return (
              <article key={t.id} className="panel pad space-y-3">
                <h2>{t.name || t.id}</h2>
                <div className="flex gap-2">
                  <button
                    type="button"
                    aria-label={v + " rules for " + t.name}
                    popoverTarget={"rules-" + t.id}
                    className={"cursor-pointer badge " + v}
                  >
                    {v} ▾
                  </button>
                  <div
                    id={"rules-" + t.id}
                    popover="auto"
                    className="panel pad m-auto shadow-xl max-w-[90vw] max-h-[75vh] overflow-auto wrap-anywhere"
                  >
                    <h3>Rule breakdown</h3>
                    {t.result?.results.length ? (
                      <ol>
                        {t.result.results.map((r, i) => (
                          <li className="my-3" key={i}>
                            <span className={"badge " + r.status}>
                              {r.status}
                            </span>{" "}
                            {r.evidence.path}
                            <p>
                              Expected {JSON.stringify(r.expected)} · Actual{" "}
                              {r.evidence.present
                                ? JSON.stringify(r.actual)
                                : "missing"}
                            </p>
                          </li>
                        ))}
                      </ol>
                    ) : (
                      <p>No assertions recorded.</p>
                    )}
                    <button
                      className="btn btn-sm mt-3"
                      popoverTarget={"rules-" + t.id}
                      popoverTargetAction="hide"
                    >
                      Close
                    </button>
                  </div>
                  <span className="badge">{t.steps.length} steps</span>
                </div>
                <div className="flex gap-2">
                  <button
                    className="btn btn-sm"
                    aria-label={"View " + t.name}
                    onClick={() => go("/trace/" + t.id)}
                  >
                    View
                  </button>
                  <button
                    className="btn btn-sm"
                    aria-label={"3-D " + t.name}
                    onClick={() => go("/trace3d/" + t.id)}
                  >
                    3-D
                  </button>
                </div>
              </article>
            );
          })}
        </div>
        {!visible.length && (
          <p>No matching traces. Import a trace or run a demo.</p>
        )}
      </section>
    </>
  );
}
