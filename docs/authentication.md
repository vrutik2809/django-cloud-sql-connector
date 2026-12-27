# Google authorization and database login

Enable the Cloud SQL Admin API and grant the application principal
`roles/cloudsql.client` on the instance project. Both login modes use
[Application Default Credentials](https://cloud.google.com/docs/authentication/application-default-credentials).
For development run `gcloud auth application-default login` with the intended
identity. For workloads use an attached service account or workload identity.

## Built-in PostgreSQL user

Create a database user, grant the required schema and table privileges and
supply USER and PASSWORD as shown in the [quick start](../README.md).
Load the password from a secret manager or protected environment variable.

## Automatic IAM login

Enable the instance flag `cloudsql.iam_authentication`, add the IAM database
user and grant `roles/cloudsql.instanceUser` to the connecting identity.
Grant PostgreSQL privileges separately. The ADC identity must match the IAM
login. Use the full email for a human user. For a service account remove the
`.gserviceaccount.com` suffix from its email.

```python
DATABASES = {
    "default": {
        "ENGINE": "django_cloud_sql_connector.backends.postgresql",
        "NAME": "inventory",
        "USER": "app@my-project.iam",
        "OPTIONS": {
            "cloud_sql": {
                "instance_connection_name": "my-project:us-central1:inventory",
                "enable_iam_auth": True,
                "ip_type": "PRIVATE",
            }
        },
    }
}
```

Google manages short-lived credentials. Never set a password or inject a
token for this mode. See [Google's IAM login guide](https://cloud.google.com/sql/docs/postgres/iam-logins).
