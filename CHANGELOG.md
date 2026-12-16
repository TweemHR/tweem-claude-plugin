# Changelog

## 1.0.6 — 2026-12-16

- Durations in hours are shown as `H:mm`, as in Tweem's interface and reports:
  whole minutes rounded from the full-precision value, no leading zero
  (`157.4833333` → `157:29`), negative values keep their sign, sums are done
  before rounding, and decimal hours only when asked. Days stay in days.
  The rule is stated in the SKILL.md of hours-and-absences, my-workday,
  my-time-off and work-planning, and in full under "Duration display" in the
  language and business context reference.

Repository only (no change to the plugin):

- `make-dev-plugin.py --env dev` for Tweem dev (`tweem-dev-env`); with `--url`
  the server is named after the address instead of `custom`. README lists the
  production, stage and dev servers and their sign-in.
- `scripts/make-dev-plugin.py` builds `tweem-dev`, a copy of the plugin that
  uses the stage MCP server, for trying changes before they reach `main`.
- README: development, stage and release steps; sign-in section corrected
  (the plugin signs in with `tweem-claude-plugin` in the Claude apps too).

## 1.0.5 — 2026-12-13

- Directory policy: plugin text no longer contains web addresses, slash
  commands or download/command wording. The connection guidance now points to
  the plugin or connector settings; the server address stays in `.mcp.json`
  and in the repository README.

## 1.0.4 — 2026-12-13

- Plugin moved to `plugins/tweem/` so the directory submission contains only
  the plugin; repository tooling (`scripts/`, shared `references/`, CI) stays
  at the root. The marketplace source is now `./plugins/tweem`.
- Icon moved to `.claude-plugin/icon.png`, the directory's default location.
- my-workday wording adjusted ("send `year` and `month`").

## 1.0.3 — 2026-12-13

Aligned with the current Tweem ChatGPT plugin (`main` 60fa27a):

- My workday: answer "how much have I worked today?" from `requestedDay`,
  distinguishing recorded, adjusted, counted and target hours, and treating
  open workdays as provisional.
- People management: send requests involving government identity documents
  to Tweem Administration; `idType` and `idNumber` are no longer updated, and
  spreadsheet rows with those details stay pending.
- Work planning: explain new workdays, materialized defaults, assignment
  effects and `absentEmployeeDays` before applying, and verify stored values
  afterwards.

## 1.0.2 — 2026-12-12

- Explain access problems clearly: what the `families` access levels mean
  (0 none, 1 read only, 2 read and write), no writes below level 2, and what
  to tell the user when their account has no context enabled for Claude
  (connector disabled for the company, no AI access assigned or another
  account), pointing them to their company's Tweem administrator.
- Access requests: when the server marks access as requestable, offer to send
  a request to the company's Tweem administrators with `access_request`, only
  after the user confirms what will be sent, and report the status of their
  last request.

## 1.0.1 — 2026-12-12

- Final support, privacy policy and terms of service URLs on tweem.com.
- README: how the Claude apps and Claude Code sign in, and the 10-day session.
- Removed `docs/review-cases.md`, written for the ChatGPT review; the Claude
  directory review uses its own submission material.

## 1.0.0 — 2026-12-11

First Claude plugin, ported from the Tweem ChatGPT plugin 1.2.0
(Bitbucket `vbote/tweem-chatgpt-plugin`, commit `90b9aef`).

- Nine skills with the same workflows and tool contracts, renamed to English
  identifiers (Claude shows the skill name itself; ChatGPT showed a separate
  English display name):

  | Claude skill | ChatGPT skill |
  | --- | --- |
  | `my-workday` | `mi-jornada` |
  | `my-time-off` | `mis-vacaciones` |
  | `assigned-approvals` | `aprobaciones` |
  | `request-follow-up` | `seguimiento-tramites` |
  | `assigned-tasks` | `tareas-administrativas` |
  | `people-management` | `gestion-trabajadores` |
  | `hours-and-absences` | `analisis-horas-ausencias` |
  | `expense-analysis` | `analisis-gastos` |
  | `work-planning` | `planificacion` |

- Skill descriptions mention Tweem; links between skills name the skill
  instead of a file path.
- Shared references bundled inside each skill; added a "Tweem connection"
  section for missing or expired sign-in.
- Remote MCP server `https://mcp.tweem.com/mcp` over HTTP with OAuth: public
  Keycloak client `tweem-claude-plugin` with PKCE S256, fixed Claude Code
  callback port 47823 and scope `mcp:tools` (separate from the ChatGPT client). ChatGPT-only metadata
  (`agents/openai.yaml`, `extensions.com.openai`) is not carried over.
