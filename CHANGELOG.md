# Changelog

## 1.0.0 — 2026-12-11

First Claude plugin, ported from the Tweem ChatGPT plugin 1.2.0
(Bitbucket `vbote/tweem-chatgpt-plugin`, commit `90b9aef`).

- Nine skills with the same workflows and tool contracts: `mi-jornada`,
  `mis-vacaciones`, `aprobaciones`, `seguimiento-tramites`,
  `tareas-administrativas`, `gestion-trabajadores`, `analisis-horas-ausencias`,
  `analisis-gastos`, `planificacion`.
- Skill descriptions mention Tweem and add Spanish trigger terms; links between
  skills now name the skill instead of a file path.
- Shared references bundled inside each skill; added a "Tweem connection"
  section for missing or expired sign-in.
- Remote MCP server `https://mcp.tweem.com/mcp` over HTTP with OAuth (dynamic
  client registration, scope `mcp:tools`). ChatGPT-only metadata
  (`agents/openai.yaml`, `extensions.com.openai`) is not carried over.
