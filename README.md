# MCP Elicitation — Issue Creator Example

**Purpose.**  
This repository demonstrates a hardened elicitation flow for MCP tools: when a tool needs missing or ambiguous information (here — which repository to create an issue in), the system pauses, elicits user input or confirmation, validates that input, logs the decision, and then proceeds.

This repo is a minimal, runnable demo you can use to show stakeholders the human-in-the-loop behavior for safe automation.

---

## Repo contents
```
/
├─ issue_server.py        # FastMCP tool with elicitation, validation, and logging
├─ client.py              # Example client with interactive elicitation handler
├─ README.md
```

---

## Quick start (1–2 minutes)

Requirements: Python 3.9+ (3.10/3.11 recommended), virtualenv.

```bash
# Clone & setup (example)
git clone <your-repo-url>
cd <repo-folder>

python -m venv .venv
# Unix
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1
```

Set repo list (demo). Two options:

**Option A — simple CSV (quick demo):**
```bash
export REPO_LIST="project-A,project-B,project-C"
# Windows PowerShell:
# $env:REPO_LIST="project-A,project-B,project-C"
```

**Option B — structured JSON (recommended if you want id + name):**
```bash
export REPOS='[{"id":"main","name":"org/main"},{"id":"docs","name":"org/docs"}]'
```

Start the server (terminal A):
```bash
python issue_server.py
```

Run the client (terminal B):
```bash
python client.py
```

---

## What to expect (flows & behavior)

### Multiple repos (default)
- Server elicits a structured choice showing `id` + `name`.
- Client presents choices, user types selection (or selects numeric choice).
- Client asks a final confirmation: `You entered 'X'. Is this correct? (y/n)`
- If confirmed → server validates and proceeds (simulated create).  
- If declined → server cancels and logs the cancellation.

### Single repo
- Server auto-selects the only repo available, **but** elicits a confirmation:
  - `The only available repository is 'org/main'. Create the issue here? (y/n)`
- If confirmed → proceed; if declined → cancel.

### Missing repo config
- If no repos are configured, the server immediately returns a clear error:
  - `No repositories are configured on the server.`

### Validation rules
- Numeric-only repo names are rejected with a helpful message (prevents accidental numeric input).
- Selection is validated against the candidate list; invalid selections result in a clear failure message.

---

## Example console outputs

**Single repo — success**
```
[Elicitation] The only available repository is 'org/docs'. Create the issue here? (y/n)
> y
Result: success -> Issue 'My Hardened Elicited Issue' would be created in repo 'org/docs'.
```

**Multiple repos — user cancels**
```
[Elicitation] Which repository should I create the issue in?
 - main: org/main
 - docs: org/docs
> docs
You entered 'docs'. Is this correct? (y/n) n
Operation cancelled by user.
Result: cancelled -> Operation cancelled by user during repository selection.
```

**No repos configured**
```
Result: error -> No repositories are configured on the server.
```

---

## Logging & audit (what’s logged)
Server logs the following (example lines):
- `create_issue called (initial repo=<value>)`
- `Elicitation action=<accept|decline>`
- `User selected repo (raw)=<value>`
- `Repo '<value>' not in candidate list: [...]` (if invalid)
- `Creating issue in repo '<value>' (simulated).`

**Recommendation:** forward these server logs to your centralized logging/audit system (file, ELK, Datadog) for compliance or traceability.

---

## Testing the Server

To test the server, run the `client.py` script in a separate terminal after starting the `issue_server.py`. The client will interact with the server and prompt you for input.

In a new terminal:
```bash
python client.py
```

This will trigger the elicitation flow in the server, and you can follow the prompts in the client to test the different scenarios.

---

## Environment variables / configuration
- `REPO_LIST` — comma-separated repo names for quick demos.
- `REPOS` — JSON array of `{ "id": "<id>", "name": "<display/name>" }` (recommended for structured selection).

Use whichever fits your deployment. In production, replace this with a dynamic repo-list fetch from your org API.

---

## Integration notes (production)
- Replace the simulated "create issue" step with real GitHub API calls, keeping the same elicitation + validation flow.
- If repos are fetched from an API, refresh the candidate list before elicitation to avoid stale choices.
- Persist audit logs to a durable store if you require compliance-grade traceability.

---



---


