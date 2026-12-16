---
name: my-workday
description: Check your own workday and activities in Tweem, clock in, start or stop an activity, or confirm the end of your workday. Use for personal time-tracking requests.
---

# My workday

Apply [Language and business context](references/language-and-business-context.md).

Show every hour duration (worked, target, adjustment, extra, leave and balance hours) as `H:mm`, as Tweem does: whole minutes rounded from the full-precision value, no leading zero (`157.4833333` → `157:29`). Convert only final figures, use decimal hours only if asked, and keep days in days.

1. Call `my_contexts` and reuse the conversation's selected `contextId`. Ask only when several contexts are possible, the user requests a change, or the server invalidates it. The server determines effective permissions.
2. Read a day with `my_workday_summary` and an ISO date; send `year` and `month` together for a monthly query. A null `workdayId` means no recorded workday, not a closed workday. `my_workday_activities` lists recorded activities. `my_workday_options` supplies current transitions and paginated type/project catalogs; follow offsets until the required option is found.

   For “how much have I worked today?”, use `requestedDay.hours` for exactly the requested local date. The top-level state can describe a pending earlier workday, and `month.days` contains closed days only. Use `recordedWorkHours` for recorded work activity. Show `adjustmentWorkHours` with its sign and use the returned `countedWorkHours` as the computable total. It already includes the adjustment, so never add the adjustment to it again. `targetWorkHours` (legacy `workHours`) is the calendar target, and `leaveHours` (legacy `nonWorkHours`) is time off. Neither is recorded work.

   Durations are decimal hours. Convert small durations to seconds before rounding for display: seven recorded seconds are about 0.001944 hours, even on a day with an eight-hour target. Use `requestedDay.workdayOpen` and `requestedDay.activityOpen` for this date. On an open workday, report recorded and counted values as provisional. A timer still running is outside those figures. Activity timestamps can explain the record. Do not sum timers to reconstruct counted work or fill a missing total. If the requested day or a value is unavailable, including on an older server without the explicit fields, state what is unknown. Use zero only when the server actually returns zero.

3. Before proposing or executing each transition, refresh `my_workday_options`. Use only the server's allowed action and returned catalog IDs:
   - `START_WORKDAY` → `my_workday_start(contextId, operationId)`.
   - `START_ACTIVITY` → `my_activity_start(contextId, operationId)`. Start the timer without assigning a type or project.
   - `FINISH_ACTIVITY` → `my_activity_finish(contextId, typeId, projectId, operationId)`. Select an allowed type and include a project when the options/calendar require it. This finishes the activity, not the workday.
   - `CONFIRM_WORKDAY` → `my_workday_confirm(contextId, operationId)`. Confirm and close the workday only when allowed.
4. These actions happen now. Do not invent past times or describe a read as recorded time.
5. Generate a new canonical UUID for each new write intent. A retry preserves the UUID and exactly the same arguments. For an uncertain result query `my_workday_operation(contextId, operationId)`; a missing receipt does not prove that the action did not run. Do not resolve uncertainty by retrying with another UUID.
6. After an action, refresh options and report only what its response and updated state establish. Claim completion only when a receipt or state confirms the transition.

