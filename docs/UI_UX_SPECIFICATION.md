# Interface plan · operate and read
Design for a maintainer moving from a red CI line to a specific action. Open a run at the first failing rule. Keep run identity, version, source, capture coverage and baseline visible while stepping through evidence.

## Proposed desktop layout · illustrative synthetic failure
```text
Orders / Cancel order 7          Build B    Fixture    Compare A
FAIL   Ownership check came after cancellation           Rule p
Timeline                         Evidence
> 01 cancel     order 7          Expected   owner(7) succeeded first
  02 owner      order 7          Observed   cancel at step 1
                                 [Show diff] [Save regression]
```
On unknown, replace the accusation with “Ownership result missing” and link to capture settings. Show masked paths without reveal controls. Baseline diff aligns rows with added/removed labels. Review saved rule, sanitized fixture and expected violation before writing.

## Navigation and states
- Overview opens a local demo or SDK/CLI quickstart. Integrations show field coverage and last import errors. Privacy settings preview retention, allowed fields and deletion impact.
- Suites list tags and revisions. Editor pairs task and expected outcome with typed rule rows, field errors and JSON preview. Execution shows repeat progress, remaining budget and cancellation.
- History filters by suite, agent version, status and tool. Run detail joins timeline, assertion list and failure evidence. Regression tests link back to source, baseline and last result. Reports preview exported fields and omissions.
- Dashboard starts empty with Run demo. Show source-filtered counts, pass share of all terminal attempts including unknown/error, separate cancellations, regression count, failure reasons, duration histogram with missing count, tool frequency and version comparisons over matching cases. Show denominators and sample sizes. No trend for one observation.

Use a restrained system sans, 16px body, 14px monospace values, 4px spacing increments, neutral surfaces, blue focus, red failure and amber unknown with icons and text. Meet WCAG AA contrast, visible keyboard focus, semantic tables, live status and reduced motion. At narrow widths stack evidence before timeline, retain selected step and wrap long values. Verify at 360, 768 and 1440px, 200% zoom and keyboard only. Defer dark theme until both palettes pass checks.
