# Request routing

Use the user's actor and intended outcome to choose a workflow. Preserve an
already selected authorized context of the right kind. Ask only when the
distinction changes scope or effects.

| User intent | Owning workflow | Boundary |
| --- | --- | --- |
| Own holiday balance, holiday requests, requesting or cancelling days off | My holidays (`mis-vacaciones`) | Own-worker context; requesting is not approval. |
| Own other procedure status or an authorized team's procedure/document progress | Request follow-up (`seguimiento-tramites`) | Read-only; choose own or administrative tools by actor. |
| Record an approval or rejection assigned to the caller | Assigned approvals (`aprobaciones`) | Read the assigned queue and current detail; administrative visibility alone does not grant a decision. |
| Review an assigned administrative task or record its authorized status change | Administrative tasks (`tareas-administrativas`) | A task is not a procedure decision; recording completion does not execute its description. |

For "what is pending?", reuse a clear conversational actor/topic. If it is
unclear whether the user means their own procedures, assigned approvals, tasks
or document requests, ask one focused question before broadening a query.
Do not silently search every context. A signature request is a metadata query;
"sign it" is unsupported, not an approval or task-status substitute.
