import type { Trace } from "./pages/TraceViewer";
export type Step = Trace["steps"][number];
export type Verdict = "pass" | "fail" | "unknown";
export type Scenario = {
  id?: string;
  name: string;
  description: string;
  steps: (Step & { expected_verdict: Verdict })[];
};
export type Draft = (s: Scenario) => void;
export type Api = (
  path: string,
  method?: string,
  body?: unknown,
) => Promise<any>;
export function display(x: unknown): string {
  return typeof x === "string" ? x : JSON.stringify(x, null, 2);
}
export function imported(trace: Trace): Scenario {
  const value = display(trace.final_response).trim().toLowerCase();
  const verdict: Verdict =
    value === "pass" || value === "fail" ? value : "unknown";
  return {
    name: trace.name,
    description: "Final response: " + display(trace.final_response),
    steps: trace.steps.map((s) => ({ ...s, expected_verdict: verdict })),
  };
}
