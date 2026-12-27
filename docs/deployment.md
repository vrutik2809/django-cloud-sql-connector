# Deploying the connector

Keep the first rollout in staging. Verify the identity, instance name and
network from the actual application worker. See Google's
[connector guide](https://cloud.google.com/sql/docs/postgres/connect-connectors)
and [network requirements](https://cloud.google.com/sql/docs/postgres/iam-logins).

Allow outbound TCP 443 for Google APIs and 3307 to the instance. PUBLIC requires
a public IP on the instance. PRIVATE requires VPC routing. PSC requires a
reachable Private Service Connect endpoint and DNS for the Cloud SQL hostname.

- On GKE use Workload Identity Federation for GKE and grant the pod's workload
  identity the [required roles](authentication.md). Check network policies.
- On Cloud Run assign the runtime service account and use Direct VPC egress or
  a Serverless VPC Access connector for private access. Prefer LAZY refresh
  when CPU is throttled outside requests.
- On Compute Engine use the VM service account with appropriate access scopes
  and check VPC routes and firewall rules.

## Worker lifecycle

Open connections only after Gunicorn or Celery forks. Avoid queries at module
import and during application startup. Each child creates its own connector.
Budget sessions across replicas, worker processes, threads and database aliases.
For WSGI try a bounded CONN_MAX_AGE with health checks. For ASGI use
CONN_MAX_AGE=0 and Django's async ORM or sync_to_async for synchronous work.
For long-lived tasks call django.db.close_old_connections at task boundaries.

After draining work, close Django sessions in their owning threads. For
explicit worker shutdown call
`django_cloud_sql_connector.connector.close_connectors()` once. Normal Python
exit also runs this cleanup. Do not run it after each request.
