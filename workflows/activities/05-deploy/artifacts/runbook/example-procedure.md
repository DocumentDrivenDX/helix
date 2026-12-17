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

A passing test needs no engineer access. After a failure, the primary engineer
requests administrator access to the restored instance only, for four hours.

## Procedure Steps

1. Open a ticket for the database and month - the ticket has the instance label.
   Stop if any check in Before You Start fails.
2. Start the restore of the latest backup to the isolated target - the job
   reports that it started. Stop if the target is not on the isolated network or
   the job does not start.
3. Wait for the restore to finish - the new instance accepts connections. Stop
   if it has not finished in four hours.
4. Count the rows in the agreed tables - each count is within the agreed range
   of the count taken at backup time. Stop if a count is out of range or cannot
   be taken. Do not go on to step 5, because the instance is the evidence.
5. Attach the restore record to the ticket - it shows the backup time, duration,
   and row counts. Stop if it is incomplete; the next step removes the source.
6. Delete the restored instance - it no longer appears in the client's account.
   Stop and keep the ticket open if it still appears after 30 minutes.

## Verification

- Every agreed table has a row count in range.
- The restored instance is gone, so no second copy of the data remains.
- The restore record is attached to the ticket. The monthly service report shows the date and duration.

## If a Step Fails

| Failure | What to do | Safe state to leave |
|---------|------------|---------------------|
| Before the start: no backup in the last 24 hours, or the target or access is not ready | Stop and tell the client platform lead the same day | Nothing was created |
| Step 2: the target is not isolated, or the job does not start | Cancel the job and have the primary engineer check the target and access | No instance exists outside the isolated network |
| Step 3: the restore does not finish in four hours | Cancel it, delete the partial instance, then retry once with the previous backup | The partial instance is deleted |
| Step 4: a row count is out of range or cannot be taken | Keep the instance, and have the primary engineer compare the tables | The instance stays isolated until the cause is known, then step 6 deletes it |
| Step 5: the record is incomplete | Collect the missing values from the instance and the job log | The instance stays isolated until the record is complete |
| Step 6: the instance is not deleted | Retry once, then ask the client platform lead to delete it, because it holds client data and adds cost | The instance stays isolated and the ticket stays open until it is gone |

## Escalation and Communications

1. Primary engineer, then the second engineer.
2. Service lead, when a second attempt fails. The service lead tells the client
   platform lead the same working day.
3. Cloud vendor support, opened by the client, when the backup is damaged.
