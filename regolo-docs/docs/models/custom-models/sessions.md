---
description: "Track GPU sessions, investigate startup failures, stop a deployment, and understand replica-hour billing."
---

# Sessions and billing

Use **Inference** to see open deployments and **Archive** to review current and past sessions. Each deployment has its own `session_id`. Keep this ID when troubleshooting or comparing costs across deployments of the same model.

## Check a session

| Runtime status | Next step |
| --- | --- |
| `pending` | The session is starting. Wait before sending requests. Check open sessions before repeating a load command. |
| `running` | [Send a request](inference.md). If the deployment scaled to zero, allow extra time for the first response. |
| `failed` or `error` | Open **Archive** and inspect the error details. Check engine compatibility, file selection, and GPU memory before deploying again. |
| `completed` or `stopped` | The session has ended. Start a new deployment to serve the model again. |

A failed deployment can disappear from the open list. When searching [session history](api.md#session-history), use the history filter `status=error` for runtime failures.

## Stop a session

Select **Stop Model** beside the model in **Your Models Library** and confirm if prompted. Check **Archive** to verify that the session ended. With the [CLI](client.md), use `regolo inference unload 42`, replacing `42` with your session ID.

Stopping releases the deployment and keeps the model in your library. **Delete Model** removes a registration. Always stop an active session before removing its registration.

## Understand the cost

The GPU plan displays an hourly rate in euros per replica. Pending startup time before the model starts running does not count as running time. A running replica accrues usage even when it receives no requests. Time spent at zero replicas contributes zero replica-seconds.

For a session, add the time used by all replicas, then round the combined usage up to whole replica-hours. For example, at an illustrative €2 per replica-hour:

| Interval | Replicas | Replica-minutes |
| --- | ---: | ---: |
| First 30 minutes | 1 | 30 |
| Next 20 minutes | 2 | 40 |
| Last 10 minutes | 0 | 0 |
| **Total** | | **70** |

The session lasted one hour. Its 70 replica-minutes round up to **2 billable replica-hours**, for a total of **€4**.

## Reconcile a report

Use **Archive** for a selected period or [runtime billing](api.md#session-history) for one session's lifetime. Compare `duration_seconds` (elapsed time), `replica_seconds` (combined usage), `billable_replica_hours` (rounded usage), and `cost_euro` (reported cost).

An open session's cost can change. Check `billing_state` before treating a value as final. A missing cost is not a zero charge. For a session spanning two months, use each month's reported usage to avoid counting the full lifetime cost twice.
