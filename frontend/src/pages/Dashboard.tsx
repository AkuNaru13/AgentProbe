import { depth } from "../depth";
import { ruleLabel } from "../scenarios";
import ChevronDown from "lucide-react/icons/chevron-down";
import ListTree from "lucide-react/icons/list-tree";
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
      {rows.length > 0 && (
        <section
          aria-label="Trace totals"
          className="flex flex-wrap items-center gap-x-3 sm:gap-x-6 gap-y-3 py-4 border-y border-[var(--line)] text-sm"
        >
          <strong>
            {rows.length} {rows.length === 1 ? "trace" : "traces"}
          </strong>
          {["pass", "fail", "unknown"].map((v) => (
            <span key={v} className="flex items-center gap-2 capitalize">
              <span
                className="size-2 rounded-full"
                style={{ background: "var(--" + v + ")" }}
              />
              {v}{" "}
              <b className="tabular-nums">
                {
                  rows.filter((t) => (t.result?.verdict ?? "unknown") === v)
                    .length
                }
              </b>
            </span>
          ))}
        </section>
      )}
      <section aria-label="Trace cards" className="space-y-4">
        <div className="flex flex-wrap items-center gap-3">
          {rows.length > 0 && (
            <>
              {" "}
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
            </>
          )}
          <button
            aria-label="Add trace"
            className="btn btn-primary sm:ml-auto"
            onClick={() => go("/import")}
          >
            Add trace
          </button>
        </div>
        <div className="trace-rows panel divide-y divide-[var(--line)] empty:hidden max-h-[52vh] overflow-auto">
          {visible.map((t) => {
            const v = t.result?.verdict ?? "unknown";
            return (
              <article
                data-depth
                {...depth(2.2)}
                key={t.id}
                className="flex items-center flex-wrap gap-3 sm:gap-6 px-4 py-4 hover:bg-[var(--soft)] focus-within:bg-[var(--soft)]"
              >
                <div className="min-w-0 w-full sm:w-auto sm:flex-1">
                  <h2 className="!text-base wrap-anywhere">{t.name || t.id}</h2>
                  <p className="text-sm text-slate-600 mt-1">
                    {t.steps.length} {t.steps.length === 1 ? "step" : "steps"}
                    {t.name && t.id !== t.name && (
                      <code className="ml-3 text-xs wrap-anywhere">{t.id}</code>
                    )}
                  </p>
                </div>
                <div className="flex gap-2">
                  <button
                    type="button"
                    aria-label={v + " rules for " + t.name}
                    popoverTarget={"rules-" + t.id}
                    className={"cursor-pointer badge " + v}
                  >
                    {v} <ChevronDown size={14} aria-hidden="true" />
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
                              Expected {ruleLabel(r.evidence.path, r.expected)}{" "}
                              · Actual{" "}
                              {r.evidence.present
                                ? ruleLabel(r.evidence.path, r.actual)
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
                </div>
                <div className="flex gap-2 ml-auto">
                  <button
                    className="btn btn-sm"
                    aria-label={"View " + t.name}
                    onClick={() => go("/trace/" + t.id)}
                  >
                    View
                  </button>
                  <button
                    className="btn btn-sm"
                    aria-label={"Timeline " + t.name}
                    onClick={() => go("/timeline/" + t.id)}
                  >
                    <ListTree size={15} aria-hidden="true" /> Timeline
                  </button>
                </div>
              </article>
            );
          })}
        </div>
        {!visible.length && (
          <div className="py-8 border-y border-[var(--line)]">
            <h2>
              {rows.length
                ? "No traces match your filters"
                : "Run your first test"}
            </h2>
            <p className="text-slate-600 mt-1">
              {rows.length
                ? "Try a different trace name or verdict."
                : "Try the order cancellation demo above, or import your own JSON or CSV file."}
            </p>
            {rows.length > 0 && (
              <button
                className="btn btn-sm mt-3"
                onClick={() => {
                  search("");
                  select("");
                }}
              >
                Clear filters
              </button>
            )}
          </div>
        )}
      </section>
    </>
  );
}
