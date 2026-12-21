# Proposed CLI · illustrative only
Use a provisional module name until release naming is settled.

|Invocation after module name|Effect|
|---|---|
|demo --variant reordered|Run trusted synthetic scenario and show first violation.|
|check suite.json --fixture trace.json --json|Evaluate one matching case with pure JSON stdout and sanitized diagnostics on stderr.|
|run suite.json --agent demo --repeat 3|Run each case three times. Preserve failures across repeats.|
|baseline pin RUN and compare RUN --base BASE|Explicitly pin and inspect compatible attempts.|
|regress RUN --rule p|Preview a sanitized negative fixture and rule before saving.|
|report RUN --format csv|Emit safe summary rows. JSON includes evidence links.|

Exit 0 requires a nonempty set of all passing checks. Exit 1 means known assertion failure. Exit 2 takes priority for invalid input, timeout, execution error, unknown mandatory evidence or no checks. Preserve all findings. Interrupt returns 130. CI uses fixture mode, fixed versions, no secrets, no automatic uploads and propagates the exit code. A negative fixture self-test checks the expected finding separately from the candidate release gate.
