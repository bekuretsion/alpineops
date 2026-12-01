# AlpineOps — Kubernetes Service Operations Lab

A portfolio lab connecting Linux, Kubernetes security and IT service management with reproducible delivery and incident response. Uses synthetic service data only.

## Run locally

Requires Python 3.12+; no external dependencies.

```sh
python3 -m unittest discover -s tests -v
python3 -m app.server
```

Open http://127.0.0.1:8080. Endpoints: `/api/services`, `/metrics`, `/healthz`, `/readyz`. Edit `app/services.json` to change the demo status.

## Swiss employer alignment

Selected vacancy examples checked 1 December 2026, not a market-wide survey:

| Role | Requirements | Lab evidence |
| --- | --- | --- |
| SIX Kubernetes Platform Engineer, ref 8316 | AKS/OpenShift, security, automation, observability | Hardened Kubernetes configuration, metrics and recovery drill |
| SIX DevOps Software Engineer (Gitlab), ref 8112 | CI/CD, scripting, runbooks and support | Python, GitHub Actions and incident runbook |
| Swisscom Kubernetes & Managed Services, R-0006090 | Kubernetes resilience, monitoring and security; CKA/CKAD advantageous | Probes, replicas, resource limits and restricted pod settings |

Sources: [SIX platform role](https://jobs.six-group.com/job/Zurich-Kubernetes-Platform-Engineer-(80-100)/1450290133), [SIX DevOps role](https://jobs.six-group.com/job/zurich-devops-software-engineer-(gitlab)/1411694233), [Swisscom role](https://swisscom.wd103.myworkdayjobs.com/en-US/SwisscomExternalCareers/job/DevOps-Engineer-Kubernetes---Managed-Services_R-0006090-1). Vacancies can change.

## Local Kubernetes

Requires Docker, kind and kubectl. Use a disposable lab cluster.

```sh
kind create cluster --name alpineops
docker build -t alpineops:0.1.0 .
kind load docker-image alpineops:0.1.0 --name alpineops
kubectl apply -k k8s
kubectl -n alpineops rollout status deployment/alpineops
kubectl -n alpineops port-forward service/alpineops 8080:80
```

Browser → ClusterIP service → two Python pods → read-only ConfigMap. A NetworkPolicy-capable CNI is required to enforce the policy; do not assume default kind enforces it. Port-forward is diagnostic access, not a network-policy test. Change `k8s/services.json` and reapply to roll out the generated ConfigMap hash. Old ConfigMaps need separate cleanup.

## Monitoring and GitOps

Prometheus examples are in `monitoring/`; install Prometheus separately in namespace `monitoring` and mount the alert file. Metrics summarize configured synthetic status, not actual downstream availability. Initial degraded state intentionally triggers the warning. The unavailable alert detects failing configured targets, not deletion of the scrape job. Use `max by (state) (alpineops_services)` in Grafana to avoid replica double counting.

Optional: register this repository, path `k8s`, in an existing Argo CD installation. Start with manual sync. Publish an image and update its reference for remote clusters; the supplied image is loaded locally only. Argo CD and Grafana are not installed by this lab.

## Azure follow-up

Future work: Terraform-managed AKS in Switzerland North, Entra integration, Azure RBAC, workload identity, registry integration and private connectivity. Check current region support, pricing and quotas before provisioning; establish a budget and teardown plan. No Azure resources or Terraform implementation are included. Region choice alone does not establish data-residency compliance.

## Limits and validation

The local application has five integration tests. Container, cluster and CI execution must be checked in their respective environments. This is a lab, not a production service: no real identity connection, authentication, TLS, persistent incident store or installed monitoring stack. Keep access local. Non-root execution, read-only filesystem, dropped capabilities, no API token mount and bounded resources demonstrate baseline controls; two replicas alone do not guarantee availability.

## Interview demonstration

1. Run tests and show the dashboard and metrics.
2. Change degraded status to operational.
3. Follow `docs/RUNBOOK.md` to break and restore configuration.
4. Explain readiness versus liveness and review Kubernetes security controls.
5. State what you personally verified and which extensions remain.

Cleanup: `kind delete cluster --name alpineops`; Ctrl+C stops the local server.
