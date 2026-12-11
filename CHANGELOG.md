# Changelog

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
