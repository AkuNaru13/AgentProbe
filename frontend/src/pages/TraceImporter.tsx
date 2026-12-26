import TraceWave from "../TraceWave";
import { actionLabel } from "../scenarios";
import { notify } from "../notify";
import { useRef, useState } from "react";
import type { Trace } from "./TraceViewer";
import {
  display,
  imported,
  type Api,
  type Draft,
  type Verdict,
} from "../scenarios";

type Preview = Trace & { metadata: { expected_verdicts?: Verdict[] } };
type Report = {
  valid: boolean;
  redacted: Preview;
  errors: string[];
  counts?: { rows: number; valid: number; invalid: number };
};

function masked(value: unknown): number {
  if (value === "[REDACTED]") return 1;
  if (!value || typeof value !== "object") return 0;
  return Object.values(value).reduce<number>((sum, v) => sum + masked(v), 0);
}

export default function TraceImporter({
  api,
  create,
}: {
  api: Api;
  create: Draft;
}) {
  const [format, choose] = useState("JSON");
  const input = useRef<HTMLInputElement>(null);
  const [file, pick] = useState<File>();
  const [dry, toggle] = useState(true);
  const [report, show] = useState<Report>();
  const [saved, mark] = useState(false);
  const [error, fail] = useState("");
  const [busy, wait] = useState(false);
  const submitLabel = dry
    ? "Validate"
    : report?.valid
      ? "Save trace"
      : "Validate and save";
  const csv = format === "CSV";
  const trace = report?.redacted?.steps ? report.redacted : undefined;
  const problems = error ? [error] : (report?.errors ?? []);
  function reset(f?: File) {
    pick(f);
    show(undefined);
    mark(false);
    fail("");
  }
  const canSubmit = !!file && !busy && !saved && !(dry && report?.valid);
  async function validate() {
    if (!file || !canSubmit) return;
    wait(true);
    fail("");
    try {
      if (file.size > 1048576) throw Error("File exceeds 1 MiB.");
      let result = report;
      if (!result?.valid) {
        const text = await file.text();
        const data = csv ? { csv_text: text } : JSON.parse(text);
        if (!csv && (!data || typeof data !== "object" || Array.isArray(data)))
          throw Error("Expected a JSON trace object.");
        result = (await api(
          "/traces/validate" + (csv ? "?csv=true" : ""),
          "POST",
          data,
        )) as Report;
        show(result);
      }
      if (result.valid && !dry) {
        await api("/traces", "POST", result.redacted);
        mark(true);
        notify("Trace imported");
      }
    } catch (e) {
      fail(
        e instanceof SyntaxError
          ? "Invalid JSON. Check file syntax."
          : String(e),
      );
    } finally {
      wait(false);
    }
  }
  function draft() {
    if (!trace || !report?.valid) return;
    const item = imported(trace);
    if (csv) {
      item.description = "Imported from CSV";
      item.steps.forEach((s, i) => {
        s.expected_verdict = trace.metadata.expected_verdicts?.[i] ?? "unknown";
      });
    }
    create(item);
  }
  return (
    <>
      <div className="work-banner">
        <TraceWave />
        <h1>Import a trace</h1>
        <p>Check a recording before saving it to your dashboard.</p>
      </div>
      <div className="import-layout">
        <section className="panel pad space-y-5 import-form">
          <fieldset disabled={busy} className="space-y-4 min-w-0">
            <legend className="font-semibold mb-2">File type</legend>
            <div className="join">
              {["JSON", "CSV"].map((type) => (
                <button
                  aria-label={type}
                  key={type}
                  type="button"
                  aria-pressed={type === format}
                  className={
                    "btn join-item " + (type === format ? "btn-primary" : "")
                  }
                  onClick={() => {
                    if (format !== type) {
                      choose(type);
                      reset();
                    }
                  }}
                >
                  {type}
                </button>
              ))}
            </div>
            {csv ? (
              <p>
                Optional header ·{" "}
                <code>
                  step_id,agent_name,action,observation,expected_verdict
                </code>
                <br />
                Leave step IDs blank to generate them. Use pass, fail or unknown.
              </p>
            ) : (
              <p>
                Include the steps in order and the agent’s final response.
              </p>
            )}
            <label htmlFor="trace-upload">
              <span className="upload-caption">
                Trace {format} <small>Up to 1 MiB</small>
              </span>
              <span className="upload-picker">
                <span>{file ? "Change file" : "Choose file"}</span>
                <span>{file?.name ?? "No file selected"}</span>
              </span>
              <input
                aria-label={"Trace " + format}
                id="trace-upload"
                key={format}
                ref={input}
                type="file"
                accept={csv ? ".csv" : ".json"}
                className="sr-only"
                aria-invalid={!!problems.length}
                aria-describedby={problems.length ? "trace-errors" : undefined}
                onChange={(e) => {
                  const selected = e.currentTarget.files?.item(0);
                  if (selected) reset(selected);
                }}
              />
            </label>
            <label className="!flex items-center">
              <input
                type="checkbox"
                className="checkbox !w-5 h-5"
                checked={dry}
                disabled={saved}
                onChange={(e) => {
                  toggle(e.target.checked);
                  fail("");
                }}
              />
              Validate only – don’t save
            </label>
            <p className="text-sm text-slate-600">
              {report?.valid
                ? saved
                  ? "You can find this run on the dashboard."
                  : dry
                    ? "Uncheck “Validate only” to save this trace."
                    : "Save the validated trace to your dashboard."
                : "Remove secrets from free text first. Only recognized fields are masked."}
            </p>
            <div className="flex flex-wrap gap-3">
              <button
                aria-label={submitLabel}
                className="btn btn-primary"
                disabled={!canSubmit}
                onClick={validate}
              >
                {submitLabel}
              </button>
              {file && (
                <button
                  aria-label={saved ? "Import another trace" : "Discard preview"}
                  className="btn"
                  onClick={() => {
                    reset();
                    toggle(true);
                    if (input.current) input.current.value = "";
                  }}
                >
                  {saved ? "Import another trace" : "Discard preview"}
                </button>
              )}
            </div>
          </fieldset>
          {problems.length > 0 && (
            <div
              role="alert"
              id="trace-errors"
              className="fail rounded-lg p-4 max-h-52 overflow-auto"
            >
              <ul>
                {problems.map((e, i) => (
                  <li key={i}>{e}</li>
                ))}
              </ul>
            </div>
          )}
        </section>
        {report && (
          <section className="panel pad space-y-4 import-result" data-valid={report.valid}>
            <h2>
              <output>
                {saved
                  ? "Saved"
                  : report.valid
                    ? "Validated · Not saved"
                    : "Invalid · Not saved"}
              </output>
            </h2>
            {report.counts && (
              <p>
                {report.counts.rows} rows · {report.counts.valid} valid ·{" "}
                {report.counts.invalid} invalid
              </p>
            )}
            {trace && (
              <>
                <p className="break-all">
                  <code>{trace.id}</code> · {trace.steps.length} steps · Masked
                  fields: {masked(trace)}
                </p>
                {!csv && (
                  <p className="break-words">
                    Final response: {display(trace.final_response)}
                  </p>
                )}
                {csv ? (
                  <div className="overflow-x-auto overflow-y-auto max-h-96">
                    <table className="table table-fixed w-[600px] min-w-[600px] [&_th]:whitespace-normal [&_th]:wrap-anywhere">
                      <caption className="text-left">Validated steps</caption>
                      <thead>
                        <tr>
                          {[
                            "Step ID",
                            "Agent",
                            "Action",
                            "Observation",
                            "Expected verdict",
                          ].map((k) => (
                            <th key={k} scope="col">
                              {k}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {trace.steps.map((s, i) => (
                          <tr key={s.id}>
                            <th scope="row">
                              <code>{s.id}</code>
                            </th>
                            <td>{s.agent_name}</td>
                            <td>
                              <pre>{actionLabel(s.action)}</pre>
                            </td>
                            <td>
                              <pre>{display(s.observation)}</pre>
                            </td>
                            <td>{trace.metadata.expected_verdicts?.[i]}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <pre className="max-h-80 overflow-auto bg-slate-50 p-4">
                    {JSON.stringify(trace, null, 2)}
                  </pre>
                )}
                {report.valid && (
                  <button
                    aria-label="Create Scenario from Trace"
                    className="btn btn-primary"
                    disabled={busy}
                    onClick={draft}
                  >
                    Create Scenario from Trace
                  </button>
                )}
              </>
            )}
          </section>
        )}
      </div>
    </>
  );
}
