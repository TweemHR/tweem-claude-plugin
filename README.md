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
  (`https://id.tweem.com/auth/realms/worktime`). The Claude apps use the Tweem
  connector from the Claude directory. Claude Code uses the public client
  `tweem-claude-plugin` (no client secret) and receives the sign-in on
  `http://localhost:47823/callback`, so that port must be free while you sign
  in. Claude requests the `mcp:tools` scope plus `offline_access` to stay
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
  claude plugin validate . --strict
  ```

- Raise `version` in `.claude-plugin/plugin.json` with every release and note
  it in `CHANGELOG.md`.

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
