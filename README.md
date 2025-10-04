# Tutor Watchdog

A Tutor plugin to monitor Open edX platform.

## Deployment

```sh
docker plugin install grafana/loki-docker-driver:latest --alias loki --grant-all-permissions
```

```json
# /etc/docker/daemon.json
{
  "log-driver": "loki"
  "log-opts": {
    "loki-url": "http://127.0.0.1:3100/loki/api/v1/push",
    "loki-retries": "5",
    "loki-batch-size": "400"
  }
}
```
