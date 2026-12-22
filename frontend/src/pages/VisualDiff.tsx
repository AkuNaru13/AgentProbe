import { useState } from "react";
import { type Api, type Draft, type Step, type Verdict } from "../scenarios";
import type { Trace } from "./TraceViewer";

function canonical(value: unknown): string {
  return JSON.stringify(value, (_, v) =>
    v && typeof v === "object" && !Array.isArray(v)
      ? Object.fromEntries(
          Object.entries(v).sort(([a], [b]) => a.localeCompare(b)),
        )
      : v,
  );
}
function index(trace?: Trace) {
  return new Map(trace?.steps.map((s, i) => [s.id, { ...s, position: i + 1 }]));
}
export default function VisualDiff({
  api,
  create,
  rows,
}: {
  api: Api;
  create: Draft;
  rows: Trace[];
}) {
  const [pair, set] = useState<Trace[]>([]);
  const [error, fail] = useState("");
  const [busy, wait] = useState(false);
  const a = index(pair[0]),
    b = index(pair[1]);
  const lines = [...new Set([...a.keys(), ...b.keys()])].map((id) => {
    const left = a.get(id),
      right = b.get(id);
    const expected_verdict: Verdict =
      !left || !right
        ? "unknown"
        : canonical(left) === canonical(right)
          ? "pass"
          : "fail";
    const step: Step = (right ?? left)!;
    return { id, left, right, expected_verdict, step };
  });
  const changes = lines.filter((x) => x.expected_verdict !== "pass");
  const verdict = changes.some((x) => x.expected_verdict === "unknown")
    ? "unknown"
    : changes.length
      ? "fail"
      : "pass";
  function draft() {
    create({
      name: pair[1].name + " changes",
      description: pair[0].id + " → " + pair[1].id,
      steps: changes.map(({ step, expected_verdict }) => ({
        id: step.id,
        agent_name: step.agent_name,
        action: step.action,
        observation: step.observation,
        error: step.error,
        expected_verdict,
      })),
    });
  }
  return (
    <>
      <h1>Compare traces</h1>
      <form
        className="panel pad grid gap-4 sm:grid-cols-[1fr_1fr_auto] items-end"
        onChange={() => set([])}
        onSubmit={async (e) => {
          e.preventDefault();
          const data = new FormData(e.currentTarget);
          fail("");
          wait(true);
          try {
            set(
              await Promise.all(
                ["Baseline", "Candidate"].map((k) =>
                  api(
                    "/traces/by-id/" + encodeURIComponent(String(data.get(k))),
                  ),
                ),
              ),
            );
          } catch (err) {
            fail(String(err));
          } finally {
            wait(false);
          }
        }}
      >
        {["Baseline", "Candidate"].map((k, i) => (
          <label key={k}>
            {k}
            <select
              className="select"
              name={k}
              required
              disabled={busy}
              defaultValue={rows[i]?.id ?? ""}
            >
              <option value="">Select trace</option>
              {rows.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.id} · {t.name}
                </option>
              ))}
            </select>
          </label>
        ))}
        <button
          aria-label="Compare"
          className="btn btn-primary"
          disabled={busy}
        >
          Compare
        </button>
      </form>
      {error && <p role="alert">{error}</p>}
      {!rows.length && (
        <p>Import recordings or run demos on the dashboard first.</p>
      )}
      {!!pair.length && (
        <section className="panel pad space-y-5">
          <div className="flex gap-3 items-center flex-wrap">
            <output className={"badge " + verdict}>{verdict}</output>
            <b>
              {changes.length} of {lines.length} steps differ
            </b>
            <button
              aria-label="Create scenario from diff"
              className="btn ml-auto"
              disabled={!changes.length}
              onClick={draft}
            >
              Create scenario from diff
            </button>
          </div>
          <div className="overflow-x-auto">
            <table className="table table-fixed min-w-[520px]">
              <caption className="text-left pb-4">
                Steps aligned by ID. Missing evidence takes precedence over
                differences.
              </caption>
              <thead>
                <tr>
                  <th className="w-32">Step</th>
                  <th>Baseline</th>
                  <th>Candidate</th>
                </tr>
              </thead>
              <tbody>
                {lines.map(({ left, right, id, expected_verdict }) => (
                  <tr key={id} className="align-top">
                    <th className="break-all">
                      {id}
                      <br />
                      <span className={"badge " + expected_verdict}>
                        {expected_verdict}
                      </span>
                    </th>
                    {[left, right].map((s, i) => (
                      <td key={i}>
                        {s ? (
                          (
                            [
                              "position",
                              "agent_name",
                              "action",
                              "observation",
                              "error",
                            ] as const
                          ).map((k) => (
                            <div
                              className={
                                "p-2 rounded " +
                                (canonical(left?.[k]) === canonical(right?.[k])
                                  ? ""
                                  : i
                                    ? "fail"
                                    : "pass")
                              }
                              key={k}
                            >
                              <b>{k}</b>
                              <pre>{JSON.stringify(s[k], null, 2)}</pre>
                            </div>
                          ))
                        ) : (
                          <span className="unknown">Missing step</span>
                        )}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </>
  );
}
