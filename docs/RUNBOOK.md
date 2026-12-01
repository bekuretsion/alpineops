# Incident drill: configuration failure

Use synthetic data only.

## Local drill

1. Start `python3 -m app.server` from the repository root.
2. Back up `app/services.json` outside the repository.
3. Replace its content with `invalid`.
4. `/readyz`, `/api/services` and `/metrics` return 503. `/healthz` remains 200 because the process is alive. The dashboard reports information unavailable.
5. Restore the original file; readiness and API recover without restarting. Record actual recovery time.

## Kubernetes diagnosis

```sh
kubectl -n alpineops get pods
kubectl -n alpineops describe deployment alpineops
kubectl -n alpineops logs deployment/alpineops --tail=50
kubectl -n alpineops get events --sort-by=.lastTimestamp
kubectl -n alpineops rollout history deployment/alpineops
```

Check image availability, ConfigMap content, probe failures, resource pressure and NetworkPolicy. During a failed rollout, old ready pods can still serve traffic: inspect individual pods.

Recovery: revert the bad configuration in Git and reapply or sync it. A local imperative lab can use `kubectl -n alpineops rollout undo deployment/alpineops` if the previous ConfigMap still exists. With GitOps, also revert Git so reconciliation does not restore the fault. Verify rollout status, readiness and expected API output before closing the incident.

## Incident record

- ID and start/end timestamps (UTC)
- Impact and severity rationale
- Detection method and evidence
- Hypothesis, diagnosis and action
- Measured recovery time and verification
- Root cause and preventive follow-up

Do not include personal data or credentials.
