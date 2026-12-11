---
name: mi-jornada
description: Check your own workday and activities in Tweem, clock in, start or stop an activity, or confirm the end of your workday. Use for personal time-tracking requests (fichar, fichaje, mi jornada, empezar o terminar una actividad, cerrar la jornada).
---

# My workday

Apply [Language and business context](references/language-and-business-context.md).

1. Call `my_contexts` and reuse the conversation's selected `contextId`. Ask only when several contexts are possible, the user requests a change, or the server invalidates it. The server determines effective permissions.
2. Read a day with `my_workday_summary` and an ISO date; pass `year` and `month` together for a monthly query. A null `workdayId` means no recorded workday, not a closed workday. `my_workday_activities` lists recorded activities. `my_workday_options` supplies current transitions and paginated type/project catalogs; follow offsets until the required option is found.
3. Before proposing or executing each transition, refresh `my_workday_options`. Use only the server's allowed action and returned catalog IDs:
   - `START_WORKDAY` → `my_workday_start(contextId, operationId)`.
   - `START_ACTIVITY` → `my_activity_start(contextId, operationId)`. Start the timer without assigning a type or project.
   - `FINISH_ACTIVITY` → `my_activity_finish(contextId, typeId, projectId, operationId)`. Select an allowed type and include a project when the options/calendar require it. This finishes the activity, not the workday.
   - `CONFIRM_WORKDAY` → `my_workday_confirm(contextId, operationId)`. Confirm and close the workday only when allowed.
4. These actions happen now. Do not invent past times or describe a read as recorded time.
5. Generate a new canonical UUID for each new write intent. A retry preserves the UUID and exactly the same arguments. For an uncertain result query `my_workday_operation(contextId, operationId)`; a missing receipt does not prove that the action did not run. Do not resolve uncertainty by retrying with another UUID.
6. After an action, refresh options and report only what its response and updated state establish. Claim completion only when a receipt or state confirms the transition.
