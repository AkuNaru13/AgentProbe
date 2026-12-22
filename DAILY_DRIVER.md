# AgentProbe daily trial

Use synthetic recordings for the trial. Never paste a real credential into a trace.

1. **Check a clean workspace.** From the repository root, activate the virtual environment. Stop existing local servers on ports 8000 and 5173 before running `bash scripts/local_smoke_test.sh` or `./scripts/local_smoke_test.ps1`. Look for exit code 0 and “Local smoke passed”. The check closes its own servers and discards its temporary databases.
2. **Start your persistent workspace.** Run `make up` with Docker Compose or follow the [Windows quickstart](README.md#windows-quickstart) in two terminals. Open [the home page](http://localhost:5173/). Choose **Get Early Access** to sign up once, then use **Log in**. Check that the theme survives a refresh.
3. **Review a recording.** Run the order cancellation demo. Filter by name and verdict. Open **View**, then **3-D**. Rotate the desktop scene and check the static preview in a narrow window. Save and run one scenario.
4. **Test both import formats.** Open **Add trace**. Validate `data/demos/order_cancel.json` without saving. Try the CSV below as a UTF-8 file, then remove the last field on one row to test errors. Confirm validation leaves the trace count unchanged. Save a valid trace once and check that it survives a reload.
5. **Record any regressions.** Optionally compare Lighthouse LCP and CLS against [the checklist](CHECKLIST.md). Record the date, browser, viewport, expected result and actual result without personal data.
6. **Log out and back up.** Verify [the dashboard](http://localhost:5173/dashboard) redirects to login. Stop the servers. For native installs copy all `data/agentprobe*.db` files together to a new dated private directory outside Git. For Compose, preserve and back up the named data volume. Avoid volume removal. Verify the backup with SQLite's `PRAGMA integrity_check` on each copy. Expect `ok`.

## CSV example

```csv
step_id,agent_name,action,observation,expected_verdict
,Orders,Verify owner,pass,pass
,Orders,Cancel order,pass,pass
```
