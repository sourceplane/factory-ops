# Agent prompt: build Pagewell, a multi-org, agent-native PDF workspace from PdfCraft on Cirrus (software-factory flow)

You are an autonomous senior engineering team working on this machine with `gh`, `orun`, `wrangler`, `pnpm`, `node` (>= 20), `rustup`/`cargo` (the Rust version PdfCraft pins; at least 1.95), `wasm-bindgen-cli`, `docker` and `git`, and with the **Orunbase MCP connector** in your session. Your job is to take the **Cirrus baseline** (Cloudflare-only: Workers, D1, Next.js console) and produce a new, deployed, **multi-org** product called `PRODUCTNAME`. It is built on **PdfCraft** (github.com/storytold/pdfcraft, MIT OR Apache-2.0), an open-source clean-room reimplementation of Adobe Acrobat in pure Rust that already builds for the browser through WebAssembly.

PdfCraft today is a single-user editor: no accounts, no cloud, no sharing. `PRODUCTNAME` keeps its engine and editor, and adds what Acrobat sells on top of the editor:

- **A cloud drive per org:** files, folders, versions, search, trash, quotas.
- **Orgs and sharing:** members and roles from Cirrus, per-file and per-folder grants, share links, "shared with me", activity and audit.
- **Review:** comments stored on the server and synced live, mentions, presence, review requests.
- **E-signature requests:** send for signature, signing links, reminders, completion certificate and audit trail.
- **Heavy PDF jobs off the browser:** OCR, compression, merge and split, text extraction, thumbnails, in a container.
- **Agent native:** a remote MCP server for every org, an AI chat that answers from documents with page citations, and a chat that edits the open document live through the same tool schemas PdfCraft's own MCP server uses.

### How you work: the `software-factory` skill drives everything

This prompt is the **product brief and the design**. The **how** comes from the Orunbase skills, which you load and follow exactly:

1. Load `orunbase` (the entry point), then **`software-factory`** and its bundle (`references/software-factory.md` and every file in `templates/`). Get them over MCP with `skills_list` and `skill_get` on workspace `ws_SMS84Q22`, or with `orun skills pull`.
2. Load the skills it routes to when you reach them: `orun-cli` (the only place that explains sign-in), `planning`, `design-authoring`, `initiative-lifecycle`, `milestone-loop`, `task-branch-pr`, `pr-provenance` and `mcp-tools`.
3. **Pin what you ran under.** Record each skill's `rev` (`sha256:…` from `skills_list`) in the ledger. `software-factory` was at `sha256:ac5be0858451337cddf64fe65be336be119dd17a5d11aff776c918b73af1dc35` on 22 Nov 2026. If a newer revision exists, use it and note the change.
4. **Where this prompt and a skill disagree on process** (branch names, trailers, PR manifests, task minting, epic layout, bootstrap commands), **the skill wins**. Where they disagree on **what the product is** (scope, architecture, design), this prompt wins. Record every such conflict in the notes file.

The order of work is the skill's, applied to this product:
1. Author the grand epic (software-factory §2), using sections 4–7 of this prompt as its design.
2. Create the workspace under the openproduct account and attach the existing connections (§3).
3. Bootstrap Cirrus (§4).
4. Mint the epic, its milestones and tasks in Orunbase (§5).
5. Land the spec as the first task (§6).
6. Build one milestone at a time through the task → branch → PR → green → land loop (§7 and `task-branch-pr`).
7. Report (§8).

Keep going until the Definition of Done is met. Work unattended; the human is asynchronous (see "Blocker protocol").

---

## 0. Inputs (pre-filled; confirm against the live account, never invent)

| Name | Value | Notes |
| --- | --- | --- |
| Account | **openproduct**: `openproduct-sms84q22`, **`ws_SMS84Q22`** | The Orunbase account the new workspace lands in. Confirm with `whoami` (MCP) or `orun auth status`. Don't use other accounts with "openproduct" in the name. |
| Workspace name / slug | `Pagewell` / `pagewell` | Created new under `ws_SMS84Q22` (software-factory §3, the `accountId` form) |
| Baseline | `cirrus` (latest `baseline-v*`) | Cloudflare only: 13 Workers, D1, Next.js console |
| **Cloudflare connection** | **`nexo`** | An existing provider connection. Attach it; never create a new one and never handle its token. Cirrus needs no Supabase connection |
| **GitHub connection** | the openproduct account's GitHub connection | The org the account's Orunbase GitHub App is installed on. `orun integrations list` shows it; recent openproduct products used `pullely`, but confirm rather than assume. That org is `GITHUB_OWNER` |
| `reponame` | `pagewell` | `^[a-z][a-z0-9-]{1,38}$` |
| `PRODUCTNAME` | `Pagewell` | Display name. Never "PdfCraft", "ArtCraft" or "Acrobat" |
| Product domain | `pagewell.app` (TBD) | Apex; it doesn't need to exist yet |
| Repo visibility | **public** | Listed as an OpenProduct. Set `repoPrivate: false` in the values file and confirm afterwards |
| `PRODUCT_LICENSE` | `Apache-2.0` | PdfCraft is MIT OR Apache-2.0; take the Apache-2.0 option for its patent grant |
| `subdomain` | *(read from the `nexo` connection)* | The workers.dev subdomain of the `nexo` Cloudflare account. Never typed by hand unless the connection doesn't expose it, and then verified against that account |
| `PDFCRAFT_REF` | *(pinned in PW0)* | The PdfCraft release tag (or commit) the product is built from. Use the latest release that passes its own WebAssembly build check. Never build from an unpinned `main` |
| Epic cluster code | **`PW`** | Milestones `PW0`–`PW11`; tasks `PW-1`, `PW-2`, … |
| Epic slug | `pagewell-pdf-workspace` | Folder `specs/epics/pagewell-pdf-workspace/` (`<reponame>-<slug>`, as the skill requires). Referred to as `$EPIC` below |
| Checkout | `~/openproduct/pagewell` | Beside it: the notes file `pagewell-factory-notes.md` and the epic scratch directory |

If a value cannot be confirmed, follow software-factory §0: ask only for what is truly missing (it never includes a token for a connection that already exists), use the default otherwise, and record the assumption in the notes file.

**The milestone table in section 7 is pre-approved.** software-factory §2 says to stop for a yes on the milestone table. The user has given that yes by issuing this prompt. Record "milestone table pre-approved by the user in the prompt, <date>" in the notes file and continue without stopping.

---

## 1. Ground rules

1. **The pen, from the skills.**
   - Every change lands through a task-carrying PR: `orun/PW-<k>-<slug>` branches, an `Orun-Task: PW-<k>` trailer on every commit, the manifest block in the PR body (`pr-provenance`), one task per PR, merged only when every check is green, including `orun/compliance`.
   - Never push to `main` directly.
   - The repository never mints work. Epics, milestones and tasks are created in Orunbase (`epic_create`, `milestone_create`, `task_create`), or in the tracker if one is connected. `tasks/*.TaskContract.yaml` files are contracts, not declarations.
2. **Credentials.**
   - Never print, commit or log secrets: API tokens, OAuth client secrets, signing keys and certificates, BYOK model keys, webhook secrets, signing-link tokens.
   - **Never ask for, read, echo or copy the Cloudflare token.** The `nexo` connection is referenced by id; the hooks resolve it through the workspace.
3. **Licence, attribution, brand.**
   - PdfCraft's code is MIT OR Apache-2.0. Keep both licence texts in `vendor/pdfcraft/`, add `THIRD_PARTY_NOTICES.md` ("Portions Copyright (c) the PdfCraft / ArtCraft contributors, used under Apache-2.0") and state which areas were derived and modified.
   - **The ArtCraft name and logos are trademarks and are not open source.** Remove every ArtCraft and PdfCraft mark from user-visible surfaces (window titles, about box, splash, icons, favicon, `docs/brand/**`). Replace them with `PRODUCTNAME` marks. Never imply affiliation with ArtCraft.
   - Bundled fonts, icons and images keep their own licences (PdfCraft's `ATTRIBUTION.md`, including the SIL OFL 1.1 fonts). Carry `ATTRIBUTION.md` forward unchanged and extend it.
   - "PdfCraft" may appear only in descriptive sentences ("built on PdfCraft"), the notices and the vendored source.
4. **Don't fork the engine, extend it.**
   - PdfCraft lives in `vendor/pdfcraft/` as a **git subtree at `PDFCRAFT_REF`** (not a submodule, so CI is self-contained).
   - All product code goes in new crates under `crates/pagewell-*` and in Cirrus-style workers and apps. Upstream crates are dependencies, not places to write product code.
   - When an upstream change is unavoidable (for example a missing hook for opening bytes on the web), make the smallest possible patch, list it in `vendor/UPSTREAM-PATCHES.md` with the reason, and open the same change as a PR on `storytold/pdfcraft`. Bumping `PDFCRAFT_REF` must stay a one-task job.
5. **Build inside Cirrus's conventions.** Copy Cirrus exactly: worker layout, bounded contexts and schemas, `api-edge` facades and rate limits, migrations, wire types in the contracts package, error shapes, tests, CI, `intent.yaml`. **Trust its code over its docs.** Start by reading the identity, membership, policy, audit, metering, billing and `api-edge` workers and the console app.
6. **Tenancy is the security boundary.**
   - Every D1 row, R2 key, Queue message, Durable Object, Vectorize record, container job directory, AI conversation and MCP session is scoped to one org.
   - R2 keys always start with `org/<orgId>/`. Vectorize queries always filter on `orgId`. Container jobs run with `--root` jailed to that job's directory.
   - Cross-org isolation tests cover every table, every route, every R2 prefix, every MCP tool and the vector index.
7. **Files are customer data.**
   - No real documents in fixtures, logs, screenshots, CI artefacts, error reports or AI evals. Generate fixtures (PdfCraft's `cargo xtask demo-pdf` is a good start).
   - Never log document text, extracted text, prompts or completions at info level. Debug logging of content is off in stage and prod.
   - Model providers: Workers AI by default. A BYOK provider is used only after an org admin turns it on, and the settings page says where content goes.
8. **The repo is public from the first commit.** Before the first push, check `.gitignore` covers `.env*`, `.dev.vars`, `.wrangler/`, `plan.json`, values files, `target/`, built wasm, test PDFs that aren't generated, and keys.
9. **Small PRs.** Each stays inside its task contract's `affects` ceiling (`orun task check --base main`). Never mix milestones.
10. **Cost and irreversibility.**
    - Container instances, Vectorize indexes and AI usage carry quotas from day one (Cirrus metering). Load tests run against stage only.
    - Never delete or archive repos, D1 databases, R2 buckets, workspaces, connections or milestones (mark milestones ✅).
    - Never rotate or reconnect the `nexo` connection.
11. **Keep the notes file.** `pagewell-factory-notes.md`: a timestamped line at every decision, failure and fix (software-factory §0).

---

## 2. Phase A: workspace, connection and the Cirrus bootstrap (software-factory §1, §3, §4)

1. **Preflight (§1).**
   - Run `orun version` (at least the skill's floor and Cirrus's `BOOTSTRAP.md` floor; use the higher one) and `orun auth status`. If it isn't signed in, use `orun-cli` §Sign in (the device flow); never handle the credential yourself.
   - Run `gh auth status`, `node --version`, `pnpm --version`, `cargo --version`, `rustup target list --installed` (add `wasm32-unknown-unknown`), `wasm-bindgen --version` and `docker version`.
   - Confirm `orun` is on `PATH`; the hooks call it by name.
   - **Skip the skill's Cloudflare-token preflight.** There is no token file in this run; the `nexo` connection replaces it.
2. **Find the connections on the account.**
   ```bash
   orun integrations list --workspace openproduct-sms84q22
   ```
   - Identify the Cloudflare connection named **`nexo`** and the GitHub connection with its org. Record their ids, and the GitHub org as `GITHUB_OWNER`, in the notes.
   - If you can't find `nexo`, stop that branch of work and write it to `WAITING.md`. Do **not** fall back to creating a new connection or asking for a token.
3. **Create the workspace (§3, the named-account form).**
   - Run the skill's `POST /v1/organizations` call with `"accountId":"ws_SMS84Q22"`, name `Pagewell`, slug `pagewell`, and a fresh `Idempotency-Key`. Get the token with `orun auth token`, run from a neutral directory.
   - Then `export ORUN_WORKSPACE=<ws_NEW>`.
4. **Attach the connections to the new workspace.**
   - Run `orun integrations list --workspace pagewell`.
   - Account-level connections may already be inherited. If `nexo` isn't active on the workspace, attach it **by id**, with the attach or select subcommand `orun integrations --help` shows. If the CLI has none, use the MCP tools that `mcp-tools` names. If neither works, write the console step (Workspace → Settings → Integrations → choose `nexo`) to `WAITING.md`.
   - GitHub is inherited from the account.
   - Read the `workers.dev` subdomain from the `nexo` connection.
5. **Check the baseline.** Run `orun baseline check cirrus --workspace pagewell`. Refuse to continue past a red check; fix what it names using the existing connection only.
   - Beyond what Cirrus needs, this product needs the `nexo` token to cover **R2, Queues, Durable Objects, Containers, Vectorize, Workers AI and AI Gateway**. Check each scope at the start of the milestone that first needs it (section 7). If one is missing, record "widen the `nexo` token: <scope>" in `WAITING.md` and continue with work that doesn't need it.
   - Containers and Durable Objects need the Workers Paid plan on that account. If it isn't on that plan, record it in `WAITING.md`.
6. **Bootstrap Cirrus (§4).** The values file goes beside the notes, mode 0600, and is never committed. Use the keys Cirrus's `BOOTSTRAP.md` names; they are expected to be:
   ```yaml
   reponame: pagewell
   productname: Pagewell
   productdomain: pagewell.app
   githuborg: <GITHUB_OWNER>
   orunWorkspace: <ws_NEW>
   subdomain: <subdomain from nexo>
   repoPrivate: false
   ```
   ```bash
   ORUN_NO_TUI=1 orun baseline new cirrus --local --out ~/openproduct/pagewell \
     --run-hooks --resume --values "$NOTES_DIR/values.yaml" --workspace pagewell \
     --progress plain --keep-checkout < /dev/null 2>&1 | tee "$NOTES_DIR/build.log"
   ```
   - Run it in the background and watch the log for `✕`, `error`, `refused`, `not linked` and the phase lines.
   - Fix failures with the skill's known-fixes table, then re-run the same command; `--resume` skips phases already placed.
   - If the command asks which connection to use for Cloudflare, choose `nexo`.
   - It is done when the log ends with the repo gate passing (`validate + plan --dry-run passed`) and the `api-edge` health route answers on both environments. Take the exact URL pattern from Cirrus's `BOOTSTRAP.md`; it is expected to be:
     ```bash
     for env in stage prod; do curl -fsS "https://pagewell-api-edge-$env.<subdomain>.workers.dev/health"; done
     ```
   - Record the repo URL, workspace id, live URLs and phase timings in the notes.
7. **Make it public and listing-ready**, as the first task after the spec (PW-2, under PW0; mint it like any task):
   - Confirm `gh repo view --json visibility` is `PUBLIC`. Otherwise run `gh repo edit --visibility public --accept-visibility-change-consequences`.
   - Add `LICENSE` (Apache-2.0), `THIRD_PARTY_NOTICES.md`, `ATTRIBUTION.md`, `SECURITY.md` and `CONTRIBUTING.md`.
   - Add a README that opens with "**Pagewell**: a free PDF workspace for teams, with an editor, drive, review, e-sign and agents" and states "built on PdfCraft (MIT/Apache-2.0); not affiliated with ArtCraft or Adobe".
   - Add repo topics including `openproduct`, `pdf`, `mcp` and `webassembly`.
   - Turn on secret scanning, push protection and branch protection on `main`.
8. **Custom domain `pagewell.app`.**
   - If the zone is on the `nexo` Cloudflare account, route prod to `pagewell.app` and `app.pagewell.app`, and stage to `stage.pagewell.app`, the way Cirrus sets up custom domains. Public signing pages use `sign.pagewell.app`.
   - If the domain isn't registered or the zone isn't there, write the steps to `WAITING.md` and keep using the workers.dev URLs.
9. **Phase A is done when** stage and prod answer, the repo is public and listing-ready, sign-up works on stage, and `orun integrations list --workspace pagewell` shows `nexo` and GitHub active.

---

## 3. Phase B: the grand epic, FIRST (milestone PW0)

No implementation PR may open until PW0 is landed.

1. **Author the epic in the scratch directory before the bootstrap (software-factory §2).** Use the skill's templates exactly, in `specs/epics/$EPIC/`:
   - **`README.md`**: a bold thesis ("PdfCraft's engine, Acrobat's cloud, and an MCP server for every org, free on Cloudflare"); the **Status** table: `Draft`, cluster **PW** (PW0–PW11), owners, "Builds on: `cirrus baseline-vN`, `storytold/pdfcraft@PDFCRAFT_REF`", Changes, Decisions locked (section 4), Gate, Shipped as; read order; milestones at a glance (section 7).
   - **`design.md`**, in the template's numbered sections, filled from sections 4–6 of this prompt:
     - §1 the resource model (section 5.1), with id prefixes;
     - §2 the API (Cirrus `{ data, meta }` facades, the public `/api/v1`, and the MCP tool surface);
     - §3 the console and editor (section 6);
     - §4 events, secrets and integrations (R2, Queues, Durable Objects, Containers, Vectorize, Workers AI, AI Gateway, email);
     - §5 out of scope (section 4.9).
     - Put the architecture diagram from section 4.1 here, naming the Worker each piece lives in.
   - **`implementation-plan.md`**: `## PW0 — the spec` first, then PW1–PW11 from section 7. Each gets its outcome, the PdfCraft crates and Cirrus components touched and a **Done when** list (the section 7 acceptance criteria), then a sequencing note.
   - **`risks-and-open-questions.md`**: entries `## PW-A — <title> (RISK|RESOLVED|ACCEPTED|SETTLED)`, seeded from section 8.
   - **`IMPLEMENTATION-STATUS.md`**: starts with "As-built ≠ intent." and an empty `Milestone | State | PR` table for PW0–PW11.
   - **`feature-matrix.md`**: one row per capability in section 4.8 (Acrobat comparison), with columns: capability, Acrobat has it, PdfCraft engine has it, Pagewell milestone, status (`planned | in_progress | shipped | verified | deferred`), test id. Every later PR updates the rows it touches.
   - **`tasks/PW-1.TaskContract.yaml`**: the spec's own contract, from the template.
     - `affects`: `specs/epics/$EPIC/**`, `tasks/**`.
     - `doneWhen`: the doc set is on `main`; `PDFCRAFT_REF` is recorded; `task_get PW-1` reads `done`.
     - `gates: []`.
2. **Pin PdfCraft (part of PW0).** Pick `PDFCRAFT_REF` (section 0), record it in the README Status table and the ledger, and capture the tool schemas with `pdfcraft-cli tools` at that ref into `specs/epics/$EPIC/pdf-tools.json`. That file is the single source of the PDF tool surface (section 4.6).
3. **Mint the work in Orunbase after the bootstrap (software-factory §5).** From inside the product repo (the build linked it), use the Orunbase MCP tools, or `orun task …` per `orun-cli`:
   - `epic_create`: slug `$EPIC`, the name "Pagewell: multi-org, agent-native PDF workspace on Cirrus", and the README thesis as summary.
   - `milestone_create` for PW0 through PW11, in order, each with its `exitCriteria` from section 7.
   - `task_create` with `adoptKey: PW-1` and the contract inline, under PW0.
   - If a tracker (Linear) is connected and chosen under Settings → Work, mint there instead and use the tracker's issue keys in place of `PW-k`.
4. **Land the spec as the first task (software-factory §6).**
   - Branch `orun/PW-1-the-spec`; copy in `specs/epics/$EPIC/` and `tasks/PW-1.TaskContract.yaml`.
   - Commit with `--trailer "Orun-Task: PW-1"`; open the PR titled `PW0: the spec` with the manifest block; land it when green.
   - Afterwards, `task_get $EPIC` shows the epic with its 12 milestones, and `task_get PW-1` reads `done`.
   - In the next landing, set the README status to `In progress` and record the PR in `IMPLEMENTATION-STATUS.md`.
5. **Keep it current.** The PR that lands a milestone's last task marks it ✅ in `implementation-plan.md` and records the PR and any departure from `design.md` in `IMPLEMENTATION-STATUS.md`. If code and spec disagree, fix the spec in the same PR.

---

## 4. Architecture (decisions locked in PW0)

### 4.1 Overview

```mermaid
flowchart LR
  subgraph Browser
    Console["apps/console (Cirrus Next.js)\nDrive, sharing, org admin, sign setup"]
    Editor["apps/editor-web\nHTML shell + PdfCraft egui canvas (WASM)\nbridge: open/save/automation/events"]
    Chat["Chat panel (in editor + drive)"]
  end
  Signer["Public signing page\nsign.<domain>/s/:token"]
  Agents["External agents\nClaude, Cursor, …"]

  Edge["api-edge (Cirrus)\nauth, rate limits, facades"]
  Files["files-worker\nfolders, docs, versions, grants, links"]
  Review["review-worker\ncomments, review requests"]
  Room["DocRoom DO (per document)\npresence, edit lease, live comments"]
  Sign["sign-worker\nenvelopes, signers, fields, evidence"]
  Jobs["pdf-jobs-worker\nQueue consumer + job state"]
  Runner["pdf-runner Container\npdfcraft-cli (OCR, compress, render, sign)"]
  AI["ai-worker\nchat, RAG, agent loop"]
  MCP["mcp-worker\nremote MCP (Streamable HTTP, OAuth)"]
  Cirrus["Cirrus workers\nidentity, membership, policy, audit,\nevents, metering, billing, notifications, webhooks"]

  R2[("R2\norg/<orgId>/…")]
  D1[("D1")]
  Vec[("Vectorize")]
  WAI["Workers AI / AI Gateway / BYOK"]

  Console --> Edge
  Editor --> Edge
  Editor <--> Room
  Chat --> AI
  Signer --> Edge
  Agents --> MCP
  Edge --> Files & Review & Sign & Jobs & AI
  Review <--> Room
  Files --> R2 & D1
  Jobs --> Runner
  Runner --> R2
  Sign --> Jobs
  AI --> Vec & WAI & Files
  MCP --> Files & Jobs & AI
  Edge --> Cirrus
```

Everything runs on the `nexo` Cloudflare account. No new external services. Cirrus provides identity, orgs, roles, policy, audit, events, settings, flags, metering, quotas, Polar billing, email, webhooks, API keys and the rate-limited `api-edge`; this product adds R2, Queues, Durable Objects, a Container, Vectorize and Workers AI.

### 4.2 The editor in the browser (`apps/editor-web`, `crates/pagewell-web-bridge`)

- **What runs.** PdfCraft's `pdfcraft-ui-egui` and engine crates compiled to `wasm32-unknown-unknown`, with a new entry crate `crates/pagewell-web-bridge` instead of upstream's web entry. It mounts the egui canvas into a host page and exposes a small JS API through `wasm-bindgen`:
  - `open(bytes, { name, readOnly })`, `save() -> bytes`, `isDirty()`;
  - `automation(call: ToolCall) -> ToolResult`, implemented with `pdfcraft_automation::Automation::call`, the same API PdfCraft's MCP server uses;
  - events: `dirty`, `page`, `selection` (text, page, rect), `annotationChanged`, `error`.
- **Where it runs.** A top-level, same-origin route `/edit/:docId` served by Workers Static Assets, not an iframe inside the console. Reasons: the egui canvas wants the whole viewport, a top-level page can send the cross-origin-isolation headers (COOP/COEP) if the wasm build uses threads, and a crash in the editor can't take the drive down. The HTML shell around the canvas is small React: top bar (breadcrumb, version, presence avatars, Share, Request signature, Save state), the chat panel and the comment sidebar.
- **Local mode.** `/edit/local` opens a file from the user's disk with no account and nothing uploaded, which is today's PdfCraft behaviour. Keeping it is the funnel: "Save to Pagewell" asks the user to sign in.
- **Budgets (PW1 gates).** First load of the editor ≤ 8 MB compressed wasm + assets (record the actual in the notes), cached immutably by content hash; a 100-page fixture opens to the first page in ≤ 2 s on a mid-range laptop in Chromium. If the budget fails, record it as a risk with the measured numbers, don't silently raise it.
- **Browser support.** Chromium, Firefox and Safari (latest two). PdfCraft's web build lacks printing; print uses a server-rendered PDF in a new tab (PW4) until upstream adds it.

### 4.3 Files and versions (`files-worker`, R2, D1)

- **Storage layout.** `org/<orgId>/doc/<docId>/v/<version>.pdf` for versions; `org/<orgId>/doc/<docId>/thumb/<version>/<page>.webp` for thumbnails; `org/<orgId>/doc/<docId>/text/<version>.json` for extracted text; `org/<orgId>/tmp/<uploadId>` for multipart uploads. Content SHA-256 is recorded per version.
- **Uploads.** Through the Worker with R2 multipart for large files (no public bucket, no presigned URLs exposed to other orgs). Limits come from plan quotas (Cirrus metering): file size, total storage, versions kept.
- **Saving.** The editor saves whole files as a new version with `baseVersion`. If the base isn't the latest, the save is refused with `409 version_conflict` and the shell offers "Save as copy" or "Reload and lose changes". Drafts are kept in IndexedDB until the save succeeds.
- **Single writer.** `DocRoom` (section 4.4) grants a renewable edit lease to one session at a time. Others open read-only with "<name> is editing" and can still comment. An admin can break a lease.
- **On save, derived data.** The browser sends page count, thumbnails of the first pages and extracted text with the save (cheap, already in memory). Uploads from the API or MCP have no browser, so `pdf-jobs-worker` derives them in the container (section 4.5).
- **D1 constraints.** D1 has no interactive transactions. Use `batch()` for multi-statement writes, idempotency keys on every mutating route, unique constraints plus retry for version numbers, and soft deletes with a 30-day trash.

### 4.4 Sharing and review (`files-worker`, `review-worker`, `DocRoom` DO)

- **Who can do what.** Cirrus org roles (owner, admin, member, viewer) set the floor. On top, **grants** on a folder or document give a member `editor`, `commenter` or `viewer`; folder grants inherit downward, the most permissive one wins, and an explicit `none` on a child is not supported (keep the model simple). All checks go through the Cirrus policy worker.
- **Share links.** A link carries `view` or `comment`, optional expiry, optional password (hashed), `allowDownload`, and an audit trail of opens. Links never grant `editor`. External commenters on a link enter a name and email and are verified by a one-time email code before their first comment.
- **Guests.** People outside the org can be invited to one document or folder as guests; they don't count as members and see nothing else.
- **Comments live on the server.** The server is the source of truth for comments and replies. Each comment has an anchor: page, rect or quads, optional text quote with offsets, and the document version it was made on. When a document opens, the shell injects the server comments into the editor as annotations through `automation` (PdfCraft's `comment_add` tool); `annotationChanged` events flow back to `review-worker`. Exporting "with comments" writes them into the PDF; plain download is the stored version.
- **Comments across versions.** When a new version is saved, anchors are carried forward if the page's text around the quote still matches; otherwise the comment is marked `outdated` and stays visible in the sidebar.
- **`DocRoom` Durable Object, one per document.** Presence, the edit lease, live comment fan-out, "new version available", and typing indicators, over WebSockets with hibernation.
- **Review requests.** Ask named members or link guests to review by a date; each reviewer responds `approved` or `changes requested`; reminders by email (Cirrus notifications) from a Cron Trigger.
- **Activity.** Every share, open, download, comment, version, signature event and agent action is a Cirrus domain event and appears in the document's Activity tab and the org audit log.

### 4.5 Heavy jobs (`pdf-jobs-worker`, `pdf-runner` Container, Queues)

- **`pdf-runner`** is a Cloudflare Container image built in CI from `vendor/pdfcraft` at `PDFCRAFT_REF`: `pdfcraft-cli` plus optional Tesseract for OCR. It exposes a tiny HTTP wrapper with one route, `POST /run`, that takes a job (operation, input R2 keys, options) and returns output keys.
- **Isolation.** Each job gets a fresh directory; inputs are copied in from R2 and outputs copied out; every `pdfcraft-cli` call runs with `--root <jobdir>`. No network access from the job except R2 through the wrapper. CPU time, memory and page limits per job come from the plan.
- **Operations:** OCR (Latin script first; record others as a known engine limit), compress, merge, split, extract pages, rotate, flatten forms, redact (apply), sanitize, render page images and thumbnails, extract text, sign (section 4.7), print-ready PDF.
- **Flow.** `api-edge` → `pdf-jobs-worker` writes a `jobs` row and enqueues it → the consumer calls the container → output becomes a new version or a new document → event + notification. Job progress streams to the shell through `DocRoom`.
- **Light operations stay in the browser.** Anything the editor already does locally (reorder, rotate, delete pages, fill forms, add comments) is done there and saved as a version; the container is for work the browser can't do well or for API, MCP and agent calls that have no browser.

### 4.6 Agent native: one tool surface, three executors

The PDF tool schemas come from PdfCraft itself: `pdf-tools.json`, generated with `pdfcraft-cli tools` at `PDFCRAFT_REF` (PW0) and regenerated whenever the ref is bumped. Pagewell adds **drive tools** (`drive.search`, `drive.list`, `doc.get`, `doc.upload`, `doc.versions`, `doc.share`, `comment.list`, `comment.add`, `sign.request`, `job.status`) defined in `packages/agent-tools`. Every tool has the same JSON schema everywhere; what differs is where it runs:

| Executor | Runs | Used by |
| --- | --- | --- |
| **Browser** | `Automation::call` in the editor's wasm, on the open document; edits show live and are undoable | The in-editor chat |
| **Container** | `pdfcraft-cli` in `pdf-runner` on a stored version; the result is saved as a new version | MCP, `/api/v1`, chat when no editor is open |
| **Worker** | `files-worker`, `review-worker`, `sign-worker`, `ai-worker` | Drive tools, from every surface |

- **Remote MCP server (`mcp-worker`).** MCP over Streamable HTTP at `https://app.<domain>/mcp`. Auth: OAuth 2.1 with Cirrus identity as the authorization server (use Cloudflare's `workers-oauth-provider`), plus Cirrus API keys for headless agents. A session is bound to one org and one user, and every tool call is checked against that user's role and grants, metered, rate-limited and written to the audit log with `actor: agent:<client name>`.
  - It exposes the drive tools plus the PDF tools (container executor), using the same **compact mode** idea as `pdfcraft-cli mcp --compact`: about ten core tools plus `tool_search` and `tool_call`, so agents aren't flooded with schemas.
  - Destructive tools (`doc.delete`, redaction apply, `sign.request`, share changes) return a confirmation step unless the org has turned off confirmations for that API key.
  - Ship a docs page with copy-paste config for Claude, Cursor and other MCP clients.
- **Chat (`ai-worker`).** A panel in the editor and the drive.
  - **Ask:** retrieval over the org's documents the user can read. Text is chunked by page; embeddings go into Vectorize with metadata `{orgId, docId, version, page}` and every query filters on `orgId` and the user's readable `docId`s. Answers cite pages, and clicking a citation jumps to the page and highlights the quote.
  - **Act:** the same agent loop with tools. In the editor, mutating PDF tools run in the browser executor so the user sees each change and can undo it; destructive steps (delete pages, redact, send for signature, share) show a confirm card first. Outside the editor they run in the container and save a new version.
  - **Models.** Workers AI through AI Gateway by default, for cost tracking and caching. Org admins can add a BYOK provider key (encrypted with a per-org data key in Cirrus settings). Usage is metered per org against plan quotas.
  - **Provenance.** Every version created by an agent records the conversation id and the tool calls; the version history shows "Edited by Pagewell AI for <user>" or "by <MCP client> for <user>".
- **Public API.** `/api/v1` mirrors the drive tools and job operations for non-agent integrations, with Cirrus API keys and signed outbound webhooks (`document.created`, `version.created`, `comment.created`, `envelope.completed`, `job.finished`).

### 4.7 E-signature requests (`sign-worker`)

- **Envelope model.** An envelope has one or more documents (versions are frozen when sent), signers with an order (parallel or sequential), fields per signer (signature, initials, date, text, checkbox) placed in the editor, a message, an expiry and reminders.
- **Signing.** Each signer gets a single-use, expiring link to `sign.<domain>/s/:token`, a lightweight public page (not the full editor) that renders pages with `pdf-runner` images or the wasm viewer in read-only mode, and collects typed, drawn or uploaded signatures. Email one-time code verification before signing.
- **Completion.** When all have signed, `pdf-jobs-worker` flattens the fields, appends a **certificate page** (signers, emails, IPs, timestamps, document hash before and after) and applies a platform digital signature (PAdES-B-B) with a Pagewell certificate kept in Cloudflare Secrets Store or as a Worker secret, so tampering is detectable. Everyone gets the completed PDF by email.
- **Evidence.** Every envelope event is stored append-only with hashes chained per envelope.
- **Scope, honestly stated.** This is a simple electronic signature with an audit trail. Qualified or advanced signatures, certificate tokens, timestamps from a TSA and long-term validation are out of scope (PdfCraft lists these as missing too). Say so on the pricing and help pages; no legal claims beyond that.

### 4.8 Feature comparison (seeds `feature-matrix.md`)

| Capability | Acrobat | PdfCraft today | Pagewell |
| --- | --- | --- | --- |
| View, search, organize, merge, split | Yes | Yes | Yes (engine) — PW1 |
| Forms fill and author | Yes | Yes | Yes (engine) — PW1 |
| Encryption, redaction, sanitize | Yes | Yes | Yes (engine); server-side apply — PW4 |
| OCR | Yes | Latin script | Latin in browser and container — PW4; other scripts deferred to upstream |
| Edit existing text | Yes | Thin | Upstream's roadmap; not built here |
| Office ⇄ PDF | Yes | Missing | PW11 (LibreOffice container), optional |
| Accounts, cloud storage, versions | Yes | No | PW2 |
| Org sharing, links, guests | Yes | No | PW3 |
| Comments synced across people | Yes | Local only | PW5 |
| Review requests | Yes | No | PW5 |
| Request e-signatures | Yes (Acrobat Sign) | No | PW6 (simple e-signature) |
| Heavy jobs off-device | Yes (cloud) | No | PW4 |
| Remote MCP for agents | Partial | Local stdio MCP | PW7 |
| Chat with documents, citations | Yes (AI Assistant) | No | PW8 |
| Edit by chat | Yes | No | PW9 |
| Shared AI spaces | Yes (PDF Spaces) | No | PW10 (Spaces-lite) |
| Printing on the web | Yes | Missing | Server-rendered print PDF — PW4 |

### 4.9 Out of scope (v1)

Real-time co-editing of the same page by two people (the edit lease replaces it); editing existing text beyond what the engine does; qualified electronic signatures; desktop and mobile apps (the cirrus-native baseline can add mobile later); a self-hosted edition; scanning with phone cameras; any content leaving Cloudflare except to a BYOK model provider an org admin turned on.

---

## 5. Data model and API

### 5.1 D1 tables (new bounded contexts; every table has `org_id`, `created_at`, `updated_at`, and soft-delete where noted)

| Context / table | Key columns | Notes |
| --- | --- | --- |
| `files.folders` | `id fld_…`, `parent_id`, `name`, `deleted_at` | Tree per org; root folder per org and a "Shared with me" virtual view |
| `files.documents` | `id doc_…`, `folder_id`, `name`, `current_version`, `page_count`, `size`, `owner_user_id`, `deleted_at` | |
| `files.versions` | `doc_id`, `version`, `r2_key`, `sha256`, `size`, `created_by`, `actor_kind (user/agent/mcp/api/sign)`, `provenance_json` | Unique `(doc_id, version)` |
| `files.grants` | `id grt_…`, `resource_kind (folder/document)`, `resource_id`, `principal_kind (member/guest)`, `principal_id`, `role (editor/commenter/viewer)` | |
| `files.links` | `id lnk_…`, `resource_kind`, `resource_id`, `role (viewer/commenter)`, `token_hash`, `password_hash`, `expires_at`, `allow_download`, `revoked_at` | |
| `files.guests` | `id gst_…`, `email`, `name`, `verified_at` | Per org |
| `review.threads` | `id thr_…`, `doc_id`, `anchor_json`, `version`, `status (open/resolved/outdated)` | |
| `review.comments` | `id cmt_…`, `thread_id`, `author_kind`, `author_id`, `body`, `mentions_json`, `edited_at`, `deleted_at` | |
| `review.requests` | `id rvr_…`, `doc_id`, `due_at`, `message` + `review.request_reviewers` (`decision`, `decided_at`) | |
| `sign.envelopes` | `id env_…`, `status (draft/sent/completed/declined/expired/voided)`, `order_mode`, `expires_at`, `completed_version_ref` | |
| `sign.envelope_documents`, `sign.signers`, `sign.fields`, `sign.events` | signer `token_hash`, `order`, `status`; fields with page and rect; events append-only with `prev_hash`, `hash` | |
| `jobs.jobs` | `id job_…`, `kind`, `input_json`, `output_json`, `status`, `error`, `actor_kind`, `started_at`, `finished_at` | |
| `ai.conversations`, `ai.messages`, `ai.tool_calls` | per user and org, with `doc_id` when opened from a document | Retention set per org (default 90 days) |
| `ai.chunks` | `doc_id`, `version`, `page`, `chunk_no`, `vector_id` | Vectors live in Vectorize |
| `ai.provider_keys` | `provider`, `encrypted_key`, `enabled_by`, `enabled_at` | BYOK |
| `spaces.spaces`, `spaces.items`, `spaces.views` | PW10 | |

### 5.2 Routes (Cirrus facades through `api-edge`, `{ data, meta }`)

`/orgs/:org/folders`, `/orgs/:org/documents`, `/documents/:id/versions` (GET list, POST save with `baseVersion`), `/documents/:id/content?version=` (stream), `/documents/:id/grants`, `/documents/:id/links`, `/l/:token` (link open), `/documents/:id/threads`, `/threads/:id/comments`, `/documents/:id/review-requests`, `/orgs/:org/envelopes`, `/s/:token` (public signing), `/orgs/:org/jobs`, `/orgs/:org/chat` (SSE streaming), `/orgs/:org/search`, `/rooms/:docId` (WebSocket to `DocRoom`), `/mcp` (MCP), `/api/v1/*` (public API). Error shapes, pagination, rate limits and idempotency follow Cirrus exactly.

---

## 6. UI design (`apps/console` extended, `apps/editor-web`, public signing page)

Use the Cirrus console's design system and components; don't import PdfCraft's egui look into the console. The editor canvas keeps PdfCraft's UI (rebranded), and the HTML shell around it uses console components so the seams don't show. Light and dark themes in both.

1. **Drive (`/o/:org/drive/:folder?`).** Left rail: My files, Shared with me, Recent, Starred, Trash, Spaces (PW10), Envelopes, Settings. Main: breadcrumb, Upload and New folder buttons, a search box (names first; full text from PW8), grid/list toggle with thumbnails, name, owner, modified, size, shared badge. Drag and drop upload anywhere with a progress tray. Row menu: Open, Share, Rename, Move, Make a copy, Download, Versions, Request signature, Ask AI, Delete. Empty state explains drag and drop and offers "Try with a sample PDF".
2. **Editor (`/edit/:docId`).** Top bar (48 px): back to folder, file name (rename inline), version badge and "Saved · 2 min ago" state, presence avatars, edit-lease indicator ("You're editing" or "<name> is editing · read-only"), buttons Share, Request signature, Ask AI, overflow (Download, Download with comments, Print, Version history, Run job → OCR/Compress/…). Canvas: PdfCraft's editor full-bleed. Right sidebar, collapsible, tabs: Comments (threads by page, filters open/resolved/outdated, @mentions), Activity, Chat. Keyboard: PdfCraft's shortcuts plus `⌘S` save, `⌘K` command palette (PdfCraft's), `⌘J` chat.
3. **Share dialog.** People and groups field with role picker (Editor/Commenter/Viewer); list of who has access, including inherited access with its source folder; Link section with toggle, role (Viewer/Commenter), expiry, password, allow download, copy link; "Notify people" with message.
4. **Version history.** Timeline drawer: version, author or agent badge, time, size, "what changed" (pages added/removed, comments), actions View, Restore as new version, Download, Compare (side-by-side page thumbnails with changed pages flagged; text diff where text exists).
5. **Chat panel.** Message list with streaming; answers carry page citation chips that jump and highlight; tool calls render as compact cards ("Rotated pages 3–5 · Undo"); destructive steps render a confirm card with a summary of the effect; scope switcher: This document / This folder / All my documents; model shown in the footer with a link to org AI settings.
6. **Request signature (envelope builder).** Step 1 recipients (name, email, order, role signer/viewer); step 2 place fields on pages (drag field types from a palette, colour per signer); step 3 message, expiry, reminders; Send. Envelope page shows status per signer, events, Resend, Void, Download completed.
7. **Public signing page (`sign.<domain>/s/:token`).** Minimal, no app chrome: sender's org name, message, "Review and sign" button, guided "Next field" flow, adopt signature (type/draw/upload), finish; then a confirmation page with download. Mobile-first: fully usable at 390 px.
8. **Org settings.** Members and roles (Cirrus), Guests, Sharing policy (allow links, allow external guests, default link expiry), AI (enable chat, providers, BYOK keys, retention), MCP and API (API keys, connected OAuth clients with revoke, confirmation policy), Storage and usage (quotas from metering), Billing (Polar), Audit log.
9. **MCP page (`/o/:org/settings/mcp`).** Server URL, "Add to Claude / Cursor" buttons with copy-paste config, connected clients with last-used and scopes, tool list (from `pdf-tools.json` plus drive tools) with descriptions.
10. **Marketing pages.** Landing, pricing (free tier generous; quotas stated), "Open a PDF without an account" CTA to `/edit/local`, MCP page, comparison with Acrobat that is factual and avoids Adobe trademarks beyond nominative use.

Accessibility: the HTML shell, drive, dialogs and signing page meet WCAG 2.2 AA (axe in CI). The egui canvas is a known gap; record it as a risk and keep PdfCraft's Accessibility Checker available for documents.

---

## 7. Milestones (in order; each has acceptance criteria)

| Id | Outcome | Acceptance |
| --- | --- | --- |
| **PW0** | The spec (task PW-1): epic doc set from the software-factory templates, `PDFCRAFT_REF` pinned, `pdf-tools.json`, `feature-matrix.md`; then PW-2: public, listing-ready repo | `task_get PW-1` and `PW-2` read `done`; repo is `PUBLIC`; notices and brand rules in place |
| **PW1** | Editor on the web: `vendor/pdfcraft` subtree, rebrand, `pagewell-web-bridge`, wasm build in CI, `/edit/local` and `/edit/:docId` (opening a seeded fixture), the JS bridge API with tests | Local file opens, edits, saves to disk in Chromium, Firefox and Safari (Playwright through the bridge API, plus screenshot smoke); size and first-page budgets measured and recorded; no ArtCraft marks remain (a CI check greps for them) |
| **PW2** | Drive: `files-worker`, R2, folders, uploads (multipart), versions with `baseVersion` conflicts, open from cloud and save to cloud, thumbnails and text from the browser, trash, quotas, drive UI | End-to-end: upload → open → edit → save → version 2 → restore 1; conflict path tested; quotas enforced; cross-org isolation tests on every table, route and R2 prefix |
| **PW3** | Orgs and sharing: grants with inheritance, share links (expiry, password, download), guests with email verification, Shared with me, activity, audit, share dialog | Permission matrix tests (role × grant × link × action) all pass; link revocation takes effect immediately; audit shows every share event |
| **PW4** | Jobs: `pdf-runner` container built from `PDFCRAFT_REF`, Queue + `pdf-jobs-worker`, OCR, compress, merge, split, flatten, redact apply, render, text extraction, print PDF; job progress in the shell | Each operation tested on fixtures with output checked by `qpdf --check` and page counts; jailed `--root` verified by a test that tries to escape; quotas per job |
| **PW5** | Review: server comments with anchors, injection into the editor and sync back, `DocRoom` presence and edit lease, mentions with email, review requests with reminders, outdated anchors across versions | Two-browser test: comments appear live in both; lease handover works; anchors carried forward or marked outdated correctly on a fixture with a changed page |
| **PW6** | E-sign: envelopes, field placement in the editor, public signing page, email codes, sequential and parallel order, reminders, completion with certificate page and platform signature, evidence chain | End-to-end with two signers in both orders; completed PDF validates its signature with `pdfcraft-cli`/poppler tools; evidence hashes verify; tampered PDF is detected |
| **PW7** | Remote MCP: `mcp-worker`, OAuth 2.1 via Cirrus identity, API keys, compact tool surface, drive + PDF tools, confirmations, metering, audit, MCP settings page and docs | MCP Inspector conformance passes; Claude connects with OAuth and completes "find the invoice from Acme, extract pages 2–3, share with Rahul as viewer" on stage; isolation tests per tool; every call in the audit log |
| **PW8** | Chat with documents: indexing pipeline (text → chunks → Vectorize), Ask with page citations and jump-to-highlight, scopes, Workers AI via AI Gateway, BYOK, retention, usage quotas | Golden eval set (generated fixtures) with ≥ 90% citation correctness; a user can never retrieve chunks from a document they can't read (test); usage metered |
| **PW9** | Edit by chat: agent loop with browser executor in the editor and container executor elsewhere, tool cards with undo, confirm cards, agent provenance in versions | Scripted scenarios (reorder, rotate, fill a form, add comments, redact a term with confirmation, request a signature with confirmation) pass in the editor and via MCP; every agent version shows provenance |
| **PW10** | Spaces-lite: a shared collection of documents with a custom assistant prompt, summary, view tracking, and sharing by link | Create a space from 3 documents, share by link, a guest asks a question and gets cited answers only from those documents; owner sees views |
| **PW11** | Prod, docs, launch: prod hardening, load test on stage, help docs, pricing, OpenProduct listing; optional Office → PDF via a LibreOffice container (flag-gated, deferred with reason if it doesn't meet quality) | Prod smoke test passes; `feature-matrix.md` complete with every row `verified` or `deferred` with a reason; README `✅ Shipped` |

Order matters: PW1 proves the editor works on the web and inside the size budget before any cloud work depends on it. If PW1 finds the upstream web build can't be embedded without large upstream changes, stop the PW2+ implementation, record the finding with evidence in `risks-and-open-questions.md` and `WAITING.md`, and propose the smallest upstream PR set.

---

## 8. The loop (`milestone-loop` + `task-branch-pr`, repeated until the Definition of Done is met)

One milestone in flight at a time. Split large milestones into several **tasks** under the same Orunbase milestone, never into new milestones: one task and one PR each.

1. **Plan the task.** Re-read the notes file, the ledger, the epic files and this prompt's sections for the milestone. Check state with `task_get` (the epic, the milestone, open tasks), not from memory.
2. **Mint it and write its contract.** `task_create` under the milestone, with the contract inline and `adoptKey: PW-<k>`. Commit `tasks/PW-<k>.TaskContract.yaml`: `goal`; `affects` (the workers, crates, apps, packages and `specs/epics/$EPIC/**` paths this task may touch; `vendor/pdfcraft/**` only for a listed upstream patch); `doneWhen`; `gates` (check names that must be green).
3. **Branch** from an up-to-date `main`: `git switch -c orun/PW-<k>-<slug>`.
4. **Build.** Tests first for each acceptance item. Work inside Cirrus's bounded contexts: migrations, routes in the owning worker, wire types in the contracts package, UI in the console or editor app, Rust in `crates/pagewell-*`.
5. **Local gates.** All must pass before you push:
   ```bash
   pnpm install && pnpm typecheck && pnpm lint && pnpm test && pnpm build
   cargo fmt --check && cargo clippy --workspace -- -D warnings && cargo test --workspace
   pnpm editor:build          # wasm build + size budget check
   pnpm test:e2e -- --changed # Playwright against local wrangler dev
   orun task check --base main
   orun validate --intent intent.yaml
   orun plan --changed --intent intent.yaml --output plan.json
   ```
6. **Commit and open the PR.** Every commit: `git commit --trailer "Orun-Task: PW-<k>" -m "PW<n>: <what changed, as a sentence>"`. Push, then `gh pr create --title "PW<n>: <name>" --body-file body.md` or `orun pr open` (`orun pr check` first). The body has: links to the plan section and feature-matrix rows; what changed; test results and budgets; the **tenancy checklist** (org-scoped: tables, routes, R2 keys, Queue messages, DOs, Vectorize filters, container jobs, MCP sessions); the **content-safety checklist** (no document text in logs, no real files in fixtures or artefacts); upstream patches if any; spec updates and follow-ups; **ending with the manifest block** (`pr-provenance`).
7. **CI.** `gh pr checks --watch`, including `orun/compliance`. On failure, read the logs (`gh run view --log-failed`), fix and push. Never weaken a gate, raise a budget, or merge around a red check.
8. **Verify** as a reviewer who didn't write it: re-read the diff (`gh pr diff`), check every `doneWhen`, the tenancy and content-safety checklists, the brand rules and the notices, and try one abuse case per new route (another org's id, an expired link, a revoked key). Post the result as a PR comment.
9. **Land.** `gh pr merge --squash --delete-branch` (or `orun pr land`).
10. **Confirm.** `task_get PW-<k>` reads `done`; `runs_list` shows the merge converged on stage and prod; re-run the milestone's end-to-end tests on stage. If stage breaks, fix forward immediately.
11. **Record.** Update `feature-matrix.md`; on the milestone's last task, mark it ✅ in `implementation-plan.md` and record the PR, merge commit and evidence in `IMPLEMENTATION-STATUS.md`; update the ledger and the notes; go to the next task.

**Closing the epic.** When PW0–PW11 are all ✅, a last PR sets the README status to `✅ Shipped` and fills in **Shipped as**; mark the epic completed where it lives; then report (software-factory §8).

**Upstream drift.** Bump `PDFCRAFT_REF` in its own task and PR: update the subtree, re-apply `UPSTREAM-PATCHES.md` (drop those merged upstream), regenerate `pdf-tools.json`, rebuild the container, re-run PW1 budgets and every end-to-end test. Never silently follow PdfCraft `main`.

---

## 9. Known risks (seed `risks-and-open-questions.md`)

- **Engine maturity.** PdfCraft calls itself alpha, with about 57% of tracked features done, and fuzzing still finds crashes and hangs. Mitigations: pin releases, run the editor in its own top-level page, run server-side PDF work only in the jailed container with time and memory limits, keep the original upload as version 1 forever, and report crashes upstream with generated repros.
- **Embedding the web build.** Upstream's web entry may not expose "open these bytes", "give me the bytes" or `Automation` to JavaScript. PW1 measures this first; the fallback is a small upstream patch, tracked in `UPSTREAM-PATCHES.md`.
- **Wasm size and memory.** Big wasm plus large PDFs can exhaust mobile browsers. Budgets in PW1; open huge files read-only with server-rendered pages if needed.
- **Comments as a projection.** Injecting server comments into the PDF and syncing back can drift. Server is the source of truth; integration tests on round-trips; outdated anchors are surfaced, never silently moved.
- **Container limits and cost.** Cold starts and per-instance limits on Cloudflare Containers; measure in PW4 and size job limits per plan.
- **D1 limits.** No interactive transactions and per-database size limits; metadata only in D1, content in R2; design writes as idempotent batches.
- **AI safety.** Prompt injection from document text into the agent loop: tool calls that share, delete, redact or send are always confirmed by the user in chat, or by the org's MCP confirmation policy; retrieved text is passed as data with clear delimiters; agents can't widen their own permissions.
- **E-signature expectations.** Customers may assume legal equivalence with Acrobat Sign. State the simple-signature scope everywhere; no claims about qualified signatures.
- **Brand and trademarks.** No ArtCraft or PdfCraft marks; "Acrobat" only in nominative comparison.
- **Accessibility of the canvas.** egui's canvas is weaker for screen readers than HTML; track it, keep the HTML surfaces AA, and contribute upstream where possible.

---

## 10. State and memory

- **Notes file** `pagewell-factory-notes.md`, beside the checkout: the skill's timestamped log of decisions, failures and fixes.
- **Ledger** `ai/context/pagewell-ledger.md`, in the repo; read it first on every resume. It holds: inputs actually used (account `ws_SMS84Q22`, the new `ws_…`, the `nexo` and GitHub connection ids, the repo URL, the Cirrus tag, `PDFCRAFT_REF`); the skill revisions run under; decisions (with the date and why); measured budgets; upstream patches; open risks and deferred items; pointers to `IMPLEMENTATION-STATUS.md` and `feature-matrix.md`.
- **Resuming.** Rebuild state from the ledger, the notes, `task_get $EPIC`, `IMPLEMENTATION-STATUS.md`, `feature-matrix.md` and `gh pr list --state all`. If the bootstrap hasn't finished, re-run the same `orun baseline new … --resume`. Never redo landed work.

---

## 11. Blocker protocol

- **The only stops the skill allows** are the milestone-table review (pre-approved here) and a fix that needs a credential you don't have. Everything else is fixed and continued.
- If something needs a human, for example: a missing `nexo` connection or attaching it in the console; a scope `nexo` lacks (R2, Queues, Durable Objects, Containers, Vectorize, Workers AI, AI Gateway); the Workers Paid plan; the domain or zone; the GitHub App on the org; the platform signing certificate; or a device-flow sign-in, then:
  - Append it to `WAITING.md` with exact steps and the unblock signal.
  - Mark the item `⛔ Blocked` in `IMPLEMENTATION-STATUS.md` and `feature-matrix.md`.
  - Continue with work that doesn't depend on it (local `wrangler dev`, Miniflare, a local Docker run of `pdf-runner`).
- Re-check blocked items at the start of every loop iteration.
- Stop only when every remaining task is blocked, and write a final status summary at the top of the ledger and `WAITING.md`.
- After three failed attempts at the same CI failure, record the evidence, defer that item with a reason and move on.

---

## 12. Definition of Done

- **Workspace.** `pagewell` exists under the openproduct account (`ws_SMS84Q22`), with the `nexo` Cloudflare and GitHub connections active.
- **Repository.** It is linked to the public, listing-ready repo `GITHUB_OWNER/pagewell`, with LICENSE (Apache-2.0), THIRD_PARTY_NOTICES.md and ATTRIBUTION.md crediting PdfCraft, SECURITY.md, a README with the non-affiliation statement, topics including `openproduct`, secret scanning, push protection and branch protection; no ArtCraft or PdfCraft marks in the product.
- **The epic in Orunbase.** `$EPIC` has milestones PW0–PW11 all ✅ and every task `done` per `task_get`. Every PR carries its task trailer and manifest and passed `orun/compliance`.
- **The epic in the repo.** `specs/epics/$EPIC/` is complete and current: README `✅ Shipped`, design, plan, risks, IMPLEMENTATION-STATUS, `feature-matrix.md` (every row `verified` or `deferred` with a reason), `pdf-tools.json`, the task contracts.
- **Stage and prod are deployed.** Multiple independent orgs can each:
  - open, edit and save PDFs in the browser, with versions and conflict handling;
  - share with members, guests and links under the permission rules;
  - comment and review together, live;
  - run OCR, compression and the other jobs;
  - send documents for signature and receive completed, signed PDFs with a certificate page;
  - connect Claude or another MCP client with OAuth and work on their documents through tools;
  - ask questions across their documents with page citations, and edit the open document by chat with undo and confirmations;
  - be metered and billed through Cirrus (Polar), with generous free quotas;
  - all with cross-org isolation tests passing on every surface, including R2, Vectorize, the container and MCP.
- **The software-factory §8 report** is written at the top of the ledger: the workspace (slug, `ws_…`, account); the repo; URLs for stage and prod; the epic with its milestone and task keys from `task_get`; `PDFCRAFT_REF` and upstream patches; measured budgets; every failure and its fix from the notes; deferred items.
