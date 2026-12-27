# Troubleshooting

| Symptom | What to check |
| --- | --- |
| Backend import fails | Install the postgresql extra into the interpreter running Django. Verify ENGINE against the README. |
| ImproperlyConfigured | Check the instance name and remove HOST, PORT, pool, SSL and duplicate connection options. |
| ADC error or 403 | Verify the workload identity, Cloud SQL Admin API and Cloud SQL Client role in the instance project. |
| Login rejected | Check the password or IAM identity, instance flag, database user and Cloud SQL Instance User role. |
| Connection timeout | Check outbound 443 and 3307, IP type, routes and private DNS. |
| Migration permission denied | Grant appropriate PostgreSQL privileges to the migration role. |
| Too many sessions | Reduce worker concurrency or persistent session lifetime. |
| dbshell fails | Run psql separately through a temporary Cloud SQL Auth Proxy. |

Inspect the underlying exception in a controlled environment. Redact tokens,
passwords, hostnames and user identities before sharing a traceback.
