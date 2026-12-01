# AlpineOps — Kubernetes Service Operations Lab

A service-health dashboard with a Python API, Prometheus metrics, container packaging, and Kubernetes deployment configuration. Uses synthetic service data.

## Run locally

Requires Python 3.12+; no external dependencies.

```sh
python3 -m unittest discover -s tests -v
python3 -m app.server
```

Open http://127.0.0.1:8080. Endpoints: `/api/services`, `/metrics`, `/healthz`, `/readyz`. Edit `app/services.json` to change the demo status.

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

## Limits and validation

GitHub Actions validates the five integration tests, Docker build, and Kubernetes manifest rendering. Cluster deployment remains unverified. This is a lab, not a production service: no real identity connection, authentication, TLS, persistent incident store or installed monitoring stack. Keep access local. Non-root execution, read-only filesystem, dropped capabilities, no API token mount and bounded resources demonstrate baseline controls; two replicas alone do not guarantee availability.

## Recovery drill

Follow `docs/RUNBOOK.md` to test configuration failure, readiness, and recovery.

Cleanup: `kind delete cluster --name alpineops`; Ctrl+C stops the local server.
