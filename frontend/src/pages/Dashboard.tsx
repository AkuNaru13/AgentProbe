import {
  Layers,
  CircleCheck,
  CircleX,
  CircleHelp,
  Plus,
  Search,
  ArrowUpRight,
} from "lucide-react";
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
  const query = q.trim().toLowerCase();
  const matches = rows.filter(
    (t) =>
      !query ||
      t.name.toLowerCase().includes(query) ||
      t.id.toLowerCase().includes(query),
  );
  const counts: Record<string, number> = { pass: 0, fail: 0, unknown: 0 };
  for (const t of matches) counts[t.result?.verdict ?? "unknown"]++;
  const visible = filter
    ? matches.filter((t) => (t.result?.verdict ?? "unknown") === filter)
    : matches;
  return (
    <section aria-label="Trace cards" className="space-y-4">
      <div className="trace-filters flex flex-wrap items-center gap-3">
        {rows.length > 0 && (
          <>
            <section aria-label="Trace totals" className="trace-totals">
              {[
                { value: "", label: "All traces", Icon: Layers },
                { value: "pass", label: "Pass", Icon: CircleCheck },
                { value: "fail", label: "Fail", Icon: CircleX },
                { value: "unknown", label: "Unknown", Icon: CircleHelp },
              ].map(({ value, label, Icon }) => (
                <button
                  key={label}
                  aria-pressed={filter === value}
                  onClick={() => select(value === filter ? "" : value)}
                >
                  <span className={value || "all"}>
                    <Icon size={17} />
                  </span>
                  <span>{label}</span>
                  <strong>{value ? counts[value] : matches.length}</strong>
                </button>
              ))}
            </section>{" "}
            <div className="trace-search lg:ml-auto">
              <Search size={17} />
              <input
                type="search"
                className="input w-full sm:w-auto"
                placeholder="Search by name or ID"
                aria-label="Search traces"
                value={q}
                onChange={(e) => search(e.target.value)}
              />
            </div>
            <output className="text-sm text-slate-600 lg:sr-only">
              {visible.length} of {rows.length}{" "}
              {rows.length === 1 ? "trace" : "traces"}
            </output>
          </>
        )}
        <button
          aria-label="Add trace"
          className="btn btn-primary sm:ml-auto lg:ml-0"
          onClick={() => go("/import")}
        >
          <Plus size={17} />
          Add trace
        </button>
      </div>
      <div className="trace-rows panel divide-y divide-[var(--line)] empty:hidden">
        {visible.map((t) => {
          const v = t.result?.verdict ?? "unknown";
          return (
            <article
              data-verdict={v}
              data-depth
              {...depth(0.8)}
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
                            Expected {ruleLabel(r.evidence.path, r.expected)} ·
                            Actual{" "}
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
                  View <ArrowUpRight size={15} />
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
              ? "Try a different name, trace ID or verdict."
              : "Run the order cancellation demo or add a JSON or CSV trace."}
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
  );
}
