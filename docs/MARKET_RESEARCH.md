# Market assessment · 2026-12-21
[Desk research](COMPETITOR_ANALYSIS.md) shows free substitutes for recording, CI checks and trajectory metrics. Even [agent-test](https://github.com/jon-kloss/agent-test) advertises recording and regression detection. [Independent engineering discussion](https://martinfowler.com/articles/gen-ai-patterns/) provides context for evaluation as part of development. Neither feature lists nor pricing demonstrate demand.

## Validation protocol
Before expanding UI, replicate the review brief in Tomer Hakak’s agent testing project, DeepEval and Promptfoo using public synthetic inputs in isolation. Record versions, custom lines, minutes, network requirements, missing-data behavior and whether a second reviewer can reproduce the outcome. Add a plain pytest control.

With permission recruit five Python maintainers. Ask for the last escaped tool bug, how they investigated it, what they could share and what they currently block in CI. Observe unaided triage of shuffled complete, violating and partial cases. Collect only consented aggregate times and errors. Seek two repeat pilot uses and feedback through an approved public issue template.

Proposed continuation threshold is four of five correct diagnoses within ten minutes and two repeat users. If existing tools match with little setup, prefer a compatible exporter or assertion extension. No outreach, interviews or pilots conducted.
