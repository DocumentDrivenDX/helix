---
ddx:
  id: example.runbook.database-care.svc-01
  type: runbook
  scope: procedure
  activity: deploy
  authoring:
    home: repo
  links:
    - {id: example.scope-catalog.database-care, kind: informed_by}
    - {id: example.risk-and-access-model.database-care, kind: informed_by}
---

# Runbook - SVC-01 Restore Test

This example describes a fictional provider. All facts and figures are invented.

## Service Summary

- Service item: SVC-01 Restore test
- Purpose: show that the latest backup of one client database can be restored.
- Trigger or cadence: monthly, per database instance.
- Performed by: restore automation. The primary engineer handles every failure
  and checks one pass a quarter; the second engineer is the backup.
- Expected duration: one hour.

## Before You Start

| Needed | Where it comes from | Check |
|--------|---------------------|-------|
| A restore target in the client's account | The client, at onboarding | The target is empty and on the isolated network |
| A backup less than 24 hours old | The client's managed database | The backup list shows it as complete |
| The restore automation's access | Risk and access model, Access Matrix | The identity is in the client's access group |

## Procedure Steps

1. Open a ticket for the database and month - the ticket has the instance label.
2. Start the restore of the latest backup to the isolated target - the job
   reports that it started. Stop if the target is not on the isolated network.
3. Wait for the restore to finish - the new instance accepts connections.
4. Count the rows in the agreed tables - each count is within the agreed range
   of the count taken at backup time.
5. Delete the restored instance - it no longer appears in the client's account.

## Verification

- Every agreed table has a row count in range.
- The restored instance is gone, so no second copy of the data remains.
- The restore record is attached to the ticket with the backup time, duration,
  and row counts. The monthly service report shows the date and duration.

## If a Step Fails

| Failure | What to do | Safe state to leave |
|---------|------------|---------------------|
| No backup in the last 24 hours | Stop and tell the client platform lead the same day | Nothing was created |
| The restore does not finish in four hours | Cancel it, then retry once with the previous backup | The partial instance is deleted |
| A row count is out of range | Keep the instance, and have the primary engineer compare the tables | The instance stays isolated until the cause is known |

## Escalation and Communications

1. Primary engineer, then the second engineer.
2. Service lead, when a second attempt fails. The service lead tells the client
   platform lead the same working day.
3. Cloud vendor support, opened by the client, when the backup is damaged.
