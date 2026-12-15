# Tweem for Claude

![Tweem](plugins/tweem/.claude-plugin/icon.png)

**Everyday HR, just by asking.** This plugin connects Claude to your
[Tweem](https://www.tweem.com/) account so you can manage people, time and
expenses in a conversation: ask for this month's hours by department, a team's
absences or anyone's remaining leave; see where expenses go by person,
department or project; follow your requests and the documents awaiting
signature; keep your assigned tasks up to date; onboard or update employees
from a pasted table; and plan shifts and projects for a whole team, previewing
the impact before anything changes. Employees clock in and request time off
without opening another app, and approvers clear the requests waiting for
them in a few messages.

Ask in your own language. Answers follow your company's calendar, time zone
and the permissions of your Tweem profile.

## Install

**Claude Code**

```text
/plugin install tweem --marketplace TweemHR/tweem-claude-plugin
```

Or in two steps:

```text
/plugin marketplace add TweemHR/tweem-claude-plugin
/plugin install tweem@tweem
```

Then run `/mcp`, select `tweem` and sign in with your Tweem account.

**Claude apps (claude.ai, desktop, Cowork)**: install Tweem from the plugin
directory once it is listed, then connect it and sign in with your Tweem
account when Claude asks.

You need an active Tweem account. Everything the plugin can read or change is
limited by your Tweem profile and permissions, which the Tweem server checks on
every call.

## Skills

| Skill | What it does | Who |
| --- | --- | --- |
| `my-workday` | Check your workday, clock in, start or finish an activity, confirm the end of the day | Employee |
| `my-time-off` | Leave balance and holiday requests; request or cancel days off | Employee |
| `assigned-approvals` | Review requests assigned to you and record your approval or rejection | Approver |
| `request-follow-up` | Read-only status of your requests, team procedures and documents awaiting signature or forms | Employee / admin |
| `assigned-tasks` | Review assigned administrative tasks and record a status change | Admin |
| `people-management` | Onboard workers or update employee data, including from a table or CSV, with a result per row | Admin |
| `hours-and-absences` | Hours, workdays, absences and leave balances by period, person, department or workplace | Admin |
| `expense-analysis` | Expense analysis by period, person, department or project, with sheet and receipt detail | Admin |
| `work-planning` | Query, preview, apply or delete team planning: shifts, projects, calendars, workplaces | Admin |

In Claude Code the skills appear as `tweem:<skill>`; Claude also picks them
automatically from what you ask.

Try:

- "Summarise this month's hours, absences and expenses by department."
- "Which of my requests and documents are still pending?"
- "How many holiday days do I have left? Request next Friday off."

## How it works and what it sends

The plugin contains instructions (skills) and one remote MCP server
declaration. It runs no local code, hooks or scripts on your machine.

- **MCP server**: `https://mcp.tweem.com/mcp` (Streamable HTTP), operated by
  Tweem. Claude sends the requests you make, and the data needed to answer
  them, to this server; the server returns data from your Tweem company.
- **Sign-in**: OAuth 2.1 with PKCE against Tweem's identity server
  (`https://id.tweem.com/auth/realms/worktime`) with the public client
  `tweem-claude-plugin` (no client secret). In the Claude apps the sign-in
  returns to Claude; in Claude Code it returns to
  `http://localhost:47823/callback`, so that port must be free while you sign
  in. The Tweem connector added on its own from the Claude directory uses a
  separate client held by Anthropic. Claude requests the `mcp:tools` scope plus `offline_access` to stay
  signed in; a session unused for 10 days asks you to sign in again. No
  passwords or tokens are stored in this repository or in the plugin.
- **Writes**: actions that change data (clocking in, leave requests, approvals,
  task status, employee records, planning) happen only when you ask for them.
  Planning is previewed before it is applied, and every result is reported from
  the server's actual response.

**Not supported**: granting permissions or access to other companies,
permanently deleting employees, sending or signing documents, filling in
forms, creating or reassigning tasks, creating expense receipts or making
payments. Claude explains the limit and points you to Tweem instead.

How Tweem processes your data is described in the
[privacy policy](https://tweem.com/legal/privacy-policy); terms of use
are [here](https://tweem.com/legal/website-usage-policy).

## Support

Contact Tweem at <https://tweem.com/tweem-contact> or open an issue in
this repository.

## Development

- Shared references live in `references/` and are copied into each skill's
  `references/` folder, because a skill can only rely on files inside its own
  folder. After editing a shared reference run `python3 scripts/validate.py --sync`.
- Validate before every push:

  ```bash
  python3 scripts/validate.py
  claude plugin validate plugins/tweem --strict
  ```

- Raise `version` in `plugins/tweem/.claude-plugin/plugin.json` with every
  release and note it in `CHANGELOG.md`.

### Trying changes against stage or dev

The directory reads `plugins/tweem` from `main`, so test changes before they
reach `main`. `scripts/make-dev-plugin.py` builds a copy of the plugin called
`tweem-dev` that points to a non-production Tweem environment. The build goes
to `dev/build/`, which git ignores, and it can be installed next to the
published plugin without clashing.

| Environment | Build command | MCP server | MCP name in Claude | Sign-in |
| --- | --- | --- | --- | --- |
| Production | (the published plugin) | `https://mcp.tweem.com/mcp` | `tweem` | `id.tweem.com`, realm `worktime` |
| Stage | `make-dev-plugin.py` (default) | `https://mcp.stage.tweem.com/mcp` | `tweem-stage` | `id-dev.tweem.com`, realm `worktime-dev` |
| Dev | `make-dev-plugin.py --env dev` | `https://mcp.dev.tweem.com/mcp` | `tweem-dev-env` | `id-dev.tweem.com`, realm `worktime-dev` |

Stage and dev share the same identity server, so both show the `worktime-dev`
sign-in page; user accounts may differ between them. The dev server is called
`tweem-dev-env` so it is not confused with the `tweem-dev` plugin.

```bash
python3 scripts/make-dev-plugin.py            # stage
python3 scripts/make-dev-plugin.py --env dev  # dev
claude --plugin-dir dev/build/tweem-dev
```

The display name shows the environment ("Tweem (stage)", "Tweem (dev)"). To
keep it installed instead, add `./dev/build` as a marketplace in Claude Code,
install `tweem-dev@tweem-dev`, and update that marketplace after each rebuild.
In Claude Code the skills show as `tweem-dev:<skill>`. `--url` points the build
at any other server and names it after the address (for example
`--url http://localhost:8080/mcp` gives `tweem-localhost`); `--label` sets the
name explicitly.

### Releasing

1. Work on a branch; build the dev plugin and try the change against stage.
2. Open a pull request to `main`. The `validate` check must pass; `main` is
   protected and only changes through pull requests.
3. Raise the version and update `CHANGELOG.md` in the same pull request.
4. After the merge the directory scans the new commit within minutes. New
   versions are not published automatically: once the scan passes, check it
   and choose Publish in the directory portal.

The skills are ported from the Tweem ChatGPT plugin (1.2.0) and keep its tool
contracts; only host-specific packaging, links and skill descriptions changed.

## En español

Tweem para Claude: la gestión diaria de personas, en una conversación. Consulta
horas, ausencias y gastos, ficha y pide vacaciones, aprueba solicitudes, sigue
trámites y documentos, da de alta trabajadores desde una tabla y planifica
turnos y proyectos de tu equipo. Pregunta en tu idioma: las respuestas siguen el
calendario, la zona horaria y los permisos de tu empresa en Tweem.

## License

[MIT](LICENSE) © vBote. Tweem and its logo are trademarks of their owner and
are not covered by the license.
