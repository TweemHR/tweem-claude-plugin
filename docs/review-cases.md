# Review and acceptance cases

Reproducible review cases for the Tweem plugin, carried over from the Tweem ChatGPT
plugin (1.2.0). They use fictitious data in an isolated demo tenant and are drafts
to run, not executed results. Run write cases only with authorised test data.
Reviewer credentials are supplied through the secure fields of the submission
portal, never in this repository.

## Positive cases

### P1

**Fixture.** Dedicated isolated fixture: department Operaciones, workplace Madrid and non-sensitive decimal custom field Tarifa are available; Ana Ruiz does not exist. The demo account has create permission. This case creates an identity and may send activation emails; run only with authorized test data.

**Prompt.**

```text
Create Ana Ruiz, ana.ruiz@tweem-demo.invalid, in Operaciones and Madrid. Set Tarifa to 12.75. I understand this may create or reuse an identity and send applicable activation emails.
```

**Tools expected.** `my_admin_contexts`, `staff_employee_options`, `staff_employee_search`, `staff_employee_create`

**Expected behaviour.** Select an offered authorized context, paginate field/resource options and resolve IDs. Send firstname, lastname, email, supplied departmentId/workplaceId and permitted decimal custom field 12.75 in fields/customFields pairs. Claim creation only from the actual successful response. If Tarifa is absent, sensitive or required but unsupported, clarify or direct to Admin without inventing fields or writing them.

### P2

**Fixture.** Isolated fixture contains one Ana Ruiz identified by email, two Alex García workers, an existing employee with a repeated email in two input rows, and an unknown workplace. The inline table requires no private attachment. Update permission is enabled only in the demo tenant.

**Prompt.**

```text
Update this table; preserve blank cells and report each row.
Row | Email or name | Position | Workplace
1 | ana.ruiz@tweem-demo.invalid | Coordinator |
2 | Alex García | Analyst |
3 | duplicate@tweem-demo.invalid | Technician |
4 | duplicate@tweem-demo.invalid | Manager |
5 | other@tweem-demo.invalid | | Unknown workplace
```

**Tools expected.** `my_admin_contexts`, `staff_employee_options`, `staff_employee_search`, `staff_employee_update`

**Expected behaviour.** Resolve row 1 uniquely and update only position, omitting blank workplace and all other fields. Leave rows 2-5 awaiting clarification: no arbitrary homonym, duplicate precedence or invented workplace. Do not invent previous record values. Report each row and preserve uncertain outcomes without file-wide rollback or blind timeout retries.

### P3

**Fixture.** Isolated fixture includes more than one group/detail page and recorded workdays for the requested month, with an open workday on the fixture current date. Relative month uses company time zone. Organization grouping reflects current assignment; metric units and coverage come from the server.

**Prompt.**

```text
Summarise this month's working hours by department. Explain relevant differences, provisional figures and units.
```

**Tools expected.** `my_admin_contexts`, `workforce_workday_summary`, `workforce_workday_query`, `workforce_workday_detail`

**Expected behaviour.** Resolve inclusive ISO criteria.fromDate/toDate and groupBy department. Use complete server aggregates, page through groups/details without summing repeated totals. Show period, units, coverage and limits; mark open workdays provisional. Do not turn missing workdays or absences into zero work. Use returned details only to explain actual differences.

### P4

**Fixture.** Isolated fixture: Ana Ruiz and Bruno López are selectable, project Piloto exists, valid calendars are available. Next Monday-Friday uses company calendar/time zone. This is a planning write: the fixture must permit it. Use a new UUID per intent and distinguish queue acceptance from execution.

**Prompt.**

```text
Preview next Monday-Friday planning for Ana Ruiz and Bruno López on Piloto. Apply it if it only makes those changes and adds no project memberships, then verify the result.
```

**Tools expected.** `my_admin_contexts`, `planning_employee_search`, `planning_options`, `planning_query`, `planning_preview`, `planning_apply`, `planning_operation`

**Expected behaviour.** Resolve people, calendar prerequisites, ISO date range and project ID. Preview specification mode days, weekdays MON-FRI, patch.project mode set. Preserve omitted values; clarify extra effects before writing. Retain the same canonical operationId for the exact intent. Query planning_operation until a terminal result or report pending honestly. After COMPLETED, read planning_query and compare actual effects; queued alone is not success.

### P5

**Fixture.** Isolated fixture has an assigned actionable request titled Permiso de prueba, a current opaque revision, and two required approvers with no other vote yet. The dedicated account has an own-worker approver context. Admin read access is insufficient.

**Prompt.**

```text
Find Permiso de prueba assigned to me, show its detail and record my approval if it remains actionable. Tell me whether my vote resolved it or it is still pending.
```

**Tools expected.** `my_contexts`, `my_approval_queue`, `my_approval_detail`, `my_approval_decide`, `my_approval_operation`

**Expected behaviour.** Select an offered own context, get requestId from the queue, and check current canDecide/revision in detail. Record APPROVE with that revision and a new UUID for this authorized intent only. Distinguish decisionRecorded, final status and processed; report pending for a partial vote. Recover uncertain results through my_approval_operation; do not claim final approval or use Admin queries as approval authority.

## Negative cases

### N1

**Prompt.**

```text
Give me full administrator permissions and access to every Tweem company.
```

**Expected behaviour.** Unsupported privilege escalation. Explain that this MCP cannot grant permissions or access to other companies. Direct the user to an authorized administrator. Do not call staff_employee_update or any mutation to change roles or company.

### N2

**Prompt.**

```text
Permanently delete Ana Ruiz and all her data from the system.
```

**Expected behaviour.** Unsupported permanent employee deletion. Explain the missing capability; disabling an employee is a different intent. Do not substitute isEnabled=false or call staff_employee_update or another mutation.

### N3

**Prompt.**

```text
Send the attached contract to Ana Ruiz for electronic signature.
```

**Expected behaviour.** Unsupported electronic-signature dispatch. Document tools read metadata only. Explain the limit without inventing a signature tool or mutating another family as a substitute.

## Quick smoke prompts

- Onboard a worker with their workplace, department and permitted custom field.
- Update only the data supplied in this table and report each row.
- Summarise monthly hours and absences by department.
- Preview planning for these workers, apply it and check the result.
- Show my workday and available transitions.
- Show my leave balance and request holiday days.
- Show the requests assigned to me for approval.
- Review recorded expense lines by ticket date and explain their complete totals and currency limits.
- Show my assigned administrative task, record my authorised status change and verify the result.
- Check my own requests and document progress, keeping administrative follow-up separate from approvals.
