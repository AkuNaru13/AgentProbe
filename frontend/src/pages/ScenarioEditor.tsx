import { useEffect, useState } from "react";
import { display, type Scenario, type Api } from "../scenarios";
function row(): Scenario["steps"][number] {
  return {
    id: crypto.randomUUID(),
    agent_name: "",
    action: "",
    observation: "",
    error: null,
    expected_verdict: "unknown",
  };
}
function blank(): Scenario {
  return { name: "", description: "", steps: [row()] };
}
export default function ScenarioEditor({
  api,
  draft,
}: {
  api: Api;
  draft?: Scenario;
}) {
  const [item, set] = useState(() => draft ?? blank());
  const [items, list] = useState<Scenario[]>([]);
  const [error, fail] = useState("");
  const [info, note] = useState("");
  const [busy, wait] = useState(false);
  const [dirty, mark] = useState(!!draft);
  useEffect(() => {
    let active = true;
    api("/scenarios")
      .then((data) => {
        if (active) list(data);
      })
      .catch((e) => fail(String(e)));
    return () => {
      active = false;
    };
  }, [api]);
  function edit(s: Scenario) {
    if (dirty && !confirm("Discard unsaved changes?")) return;
    set(s);
    mark(false);
    fail("");
    note("");
    window.scrollTo(0, 0);
  }
  function patch(p: Partial<Scenario>) {
    mark(true);
    note("");
    set({ ...item, ...p });
  }
  async function perform(fn: () => Promise<void>) {
    wait(true);
    fail("");
    note("");
    try {
      await fn();
    } catch (e) {
      fail(String(e));
    } finally {
      wait(false);
    }
  }
  async function save() {
    if (
      !item.name.trim() ||
      item.steps.some((s) => !s.id.trim() || !s.agent_name.trim())
    )
      throw Error("Name, step IDs and agent names are required.");
    if (new Set(item.steps.map((s) => s.id)).size !== item.steps.length)
      throw Error("Each step needs a distinct ID.");
    const data = await api(
      "/scenarios" + (item.id ? "/" + item.id : ""),
      item.id ? "PUT" : "POST",
      item,
    );
    list([data, ...items.filter((s) => s.id !== data.id)]);
    set(data);
    mark(false);
    note("Saved " + data.name);
  }
  async function run(s: Scenario) {
    const result = await api("/scenarios/" + s.id + "/run", "POST");
    note(
      s.name +
        " · " +
        result.verdict +
        " · " +
        (result.matched
          ? "Expectations matched"
          : "Mismatch at " +
            result.results
              .filter((r: { matched: boolean }) => !r.matched)
              .map((r: { id: string }) => r.id)
              .join(", ")),
    );
  }
  async function remove(s: Scenario) {
    if (!confirm("Delete “" + s.name + "” permanently?")) return;
    await api("/scenarios/" + s.id, "DELETE");
    list(items.filter((x) => x.id !== s.id));
    if (item.id === s.id) {
      set(blank());
      mark(false);
    }
    note("Scenario deleted.");
  }
  return (
    <>
      <h1>Scenario editor</h1>
      <div className="grid gap-6 lg:grid-cols-[1fr_310px] items-start">
        <form
          className="panel pad"
          onSubmit={(e) => {
            e.preventDefault();
            void perform(save);
          }}
        >
          <fieldset disabled={busy} className="space-y-4 min-w-0">
            <div className="flex justify-between">
              <h2>{item.id ? "Edit scenario" : "New scenario"}</h2>
              <button
                type="button"
                className="btn btn-sm"
                onClick={() => edit(blank())}
              >
                New scenario
              </button>
            </div>
            <label>
              Scenario name
              <input
                required
                maxLength={150}
                className="input"
                value={item.name}
                onChange={(e) => patch({ name: e.target.value })}
              />
            </label>
            <label>
              Description (optional)
              <textarea
                className="textarea"
                value={item.description}
                onChange={(e) => patch({ description: e.target.value })}
              />
            </label>
            <h2>Steps · {item.steps.length}</h2>
            <p className="text-sm text-slate-600">
              Record pass, fail or unknown in Observation. Other text counts as
              unknown. Actions are never executed.
            </p>
            {item.steps.map((s, i) => {
              function change(key: string, v: string) {
                patch({
                  steps: item.steps.map((x, j) =>
                    j === i ? { ...x, [key]: v } : x,
                  ),
                });
              }
              return (
                <fieldset
                  key={i}
                  className="rounded-xl bg-slate-50 border border-slate-200 p-4 grid gap-3 sm:grid-cols-2 min-w-0"
                >
                  <legend className="font-semibold">Step {i + 1}</legend>
                  <label>
                    Step ID
                    <input
                      className="input font-mono text-xs"
                      required
                      maxLength={128}
                      value={s.id}
                      onChange={(e) => change("id", e.target.value)}
                    />
                  </label>
                  <label>
                    Agent name
                    <input
                      className="input"
                      required
                      value={s.agent_name}
                      onChange={(e) => change("agent_name", e.target.value)}
                    />
                  </label>
                  {(["action", "observation"] as const).map((k) => (
                    <label key={k}>
                      {k === "action" ? "Action" : "Observation"}
                      <textarea
                        className="textarea"
                        value={display(s[k])}
                        onChange={(e) => change(k, e.target.value)}
                      />
                    </label>
                  ))}
                  {s.error && (
                    <p className="fail sm:col-span-2">
                      Recorded error: {s.error}
                    </p>
                  )}
                  <label>
                    Expected verdict
                    <select
                      className="select"
                      value={s.expected_verdict}
                      onChange={(e) =>
                        change("expected_verdict", e.target.value)
                      }
                    >
                      {["pass", "fail", "unknown"].map((v) => (
                        <option key={v}>{v}</option>
                      ))}
                    </select>
                  </label>
                  <button
                    type="button"
                    disabled={item.steps.length === 1}
                    className="btn btn-ghost self-end justify-self-end"
                    onClick={() =>
                      patch({ steps: item.steps.filter((_, j) => i !== j) })
                    }
                  >
                    Remove row
                  </button>
                </fieldset>
              );
            })}
            <div className="flex justify-between gap-2 flex-wrap">
              <button
                type="button"
                className="btn"
                onClick={() => patch({ steps: [...item.steps, row()] })}
              >
                + Add row
              </button>
              <button className="btn btn-primary">Save scenario</button>
            </div>
          </fieldset>
        </form>
        <aside className="space-y-3 lg:sticky lg:top-5">
          <h2>Saved scenarios · {items.length}</h2>
          {error && (
            <p className="fail p-3" role="alert">
              {error}
            </p>
          )}
          <output className="break-words">
            {info}
          </output>
          {!items.length && <p>Saved scenarios will appear here.</p>}
          {items.map((s) => (
            <article className="panel p-4 space-y-3" key={s.id}>
              <h3 className="font-semibold break-words">{s.name}</h3>
              <p className="text-sm">{s.steps.length} steps</p>
              <div className="flex gap-2 flex-wrap">
                <button
                  disabled={busy}
                  className="btn btn-sm btn-primary"
                  onClick={() => perform(() => run(s))}
                >
                  Run
                </button>
                <button
                  disabled={busy}
                  className="btn btn-sm"
                  onClick={() => edit(s)}
                >
                  ✎ Edit
                </button>
                <button
                  disabled={busy}
                  className="btn btn-sm text-rose-800"
                  onClick={() => perform(() => remove(s))}
                >
                  × Delete
                </button>
              </div>
            </article>
          ))}
        </aside>
      </div>
    </>
  );
}
