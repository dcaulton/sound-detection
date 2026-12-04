# Sound Detection - Birdsong Deployment

## How to Share / Sync Birdsong deployment

There is a separate docker image available that just serves up the minimal api/v2 stuff above that supports Birdsong.  This is used for a local read-only k8s deployment that is perfect for serving the Birdsong UI without heavier capabilities
The lightweight read-only API used by Birdsong is `src/sound_detection/share.py`.
It only mounts the `/api/v2` BirdNET-compatible routes.

Build the share image with, this, then push to dockerhub:

```bash
docker build -f Dockerfile.share -t dcaulton/sound-detection-api:share .
```

```markdown
## Syncing data to the homelab (chakakhan)

The share scripts (`bin/export_share.sh` / `bin/import_share.sh`) target Docker Compose.
On the Kubernetes cluster use the steps below.

### Export (on jamesbrown)

```bash
cd ~/repos/sound-detection
./bin/export_share.sh share
scp -r share dcaulton@chakakhan.local:~/
```

### Import (on chakakhan)

#### Postgres

```bash
kubectl exec -i -n databases postgres-0 -- psql -U postgres -d sound_detection -c \
  "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"

kubectl exec -i -n databases postgres-0 -- psql -U postgres -d sound_detection < ~/share/postgres.sql
```

#### Neo4j

ArgoCD will fight a scale-down, so stop the controller first.

```bash
# Pause ArgoCD
kubectl scale statefulset argocd-application-controller -n argocd --replicas=0

# Stop Neo4j
kubectl scale statefulset neo4j -n databases --replicas=0
kubectl get pods -n databases -l app=neo4j   # wait until gone

# Load the dump (hostPath must match the STS volume)
kubectl run neo4j-load --rm -it --restart=Never \
  --image=neo4j:5.20 \
  --overrides='
{
  "spec": {
    "containers": [{
      "name": "neo4j-load",
      "image": "neo4j:5.20",
      "command": ["neo4j-admin", "database", "load", "neo4j", "--from-path=/backups", "--overwrite-destination=true"],
      "volumeMounts": [
        {"name": "data", "mountPath": "/data"},
        {"name": "backups", "mountPath": "/backups"}
      ]
    }],
    "volumes": [
      {"name": "data", "hostPath": {"path": "/mnt/data/neo4j"}},
      {"name": "backups", "hostPath": {"path": "/home/dcaulton/share"}}
    ]
  }
}' -n databases

# Fix ownership (load runs as root; Neo4j container is uid 10001)
sudo chown -R 10001:10001 /mnt/data/neo4j

# Start everything back up
kubectl scale statefulset neo4j -n databases --replicas=1
kubectl scale statefulset argocd-application-controller -n argocd --replicas=1
```

Restart the API afterward:

```bash
kubectl delete pod -n sound-detection -l app=sound-detection-api
```

Confirm Neo4j came online:

```bash
kubectl exec -n databases neo4j-0 -- cypher-shell -u neo4j -p 'YOUR_PASSWORD' -d system "SHOW DATABASES;"
```
