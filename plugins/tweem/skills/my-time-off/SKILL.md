---
name: my-time-off
description: Check your own Tweem leave balance and holiday requests, request days off, or cancel your own pending holiday request. Use for personal holiday and leave requests.
---

# My holidays

Apply [Language and business context](references/language-and-business-context.md).

Show every hour duration (worked, target, adjustment, extra, leave and balance hours) as `H:mm`, as Tweem does: whole minutes rounded from the full-precision value, no leading zero (`157.4833333` → `157:29`). Convert only final figures, use decimal hours only if asked, and keep days in days.

Keep this workflow for own holiday balance, holiday requests and requesting or
cancelling days off. Other procedure/document status queries follow
[Request routing](references/request-routing.md); assigned decisions belong to approvals.

1. Call `my_contexts` and reuse the selected context; ask only for ambiguity, a requested change, or an invalidated context. The server enforces permissions and scope.
2. Query balances and requests with `my_leave_summary(contextId, exercise, offset, limit)` and follow `nextOffset` to cover the request. The balance belongs to an accounting exercise; requests have their own status. Available balance does not mean a request exists or is approved.
3. Before requesting leave, read `my_vacation_options(contextId)`. Use only an available day-based definition and hours bag. If the required definition appears in `openInClient` or is unsupported, direct the user to Client.
4. Request only the user's interval, using ISO `YYYY-MM-DD` dates and the options' `definitionId` and `hoursBagType`. Call `my_vacation_request(contextId, definitionId, fromDate, toDate, hoursBagType, operationId)`. The result creates a request pending business approval; it does not establish approved holidays or already consumed balance.
5. Cancel only an own request that is still pending. Verify identity and status with `my_procedure_status(contextId, requestId)` and use that request ID in `my_vacation_cancel(contextId, requestId, operationId)`. This deletes the pending request; it neither cancels an approval nor reverses a resolved request.
6. Generate a new canonical UUID for each new write. Preserve the UUID and arguments for retries. For uncertainty, query `my_vacation_operation(contextId, operationId)`; a missing receipt does not prove non-execution. Do not retry with another UUID to settle uncertainty.
7. Report the queried balance, created/cancelled request, and the server's actual approval status separately.
