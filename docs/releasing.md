# Beta release checklist

Current status is **0.1.0b1, unreleased**. Real Cloud SQL validation is pending.

## One-time setup

1. In GitHub, configure the `pypi` environment to allow only the
   `release/` branches you intend to publish from. Configure
   required reviewers so an authorized maintainer approves each upload.
2. In [PyPI Trusted Publishers](https://docs.pypi.org/trusted-publishers/adding-a-publisher/),
   register the GitHub owner and repository, workflow filename `publish.yml`
   and environment `pypi`. For the first release use a pending publisher for
   `django-cloud-sql-connector`. No API token secret is needed.

## Publishing a beta

Only pull requests merged into branches starting with `release/` trigger
publishing. The workflow runs reusable CI on the merged revision.
Direct pushes, unmerged closures and merges into `main` skip publishing.
After the matrix and quality checks pass, the publishing job uses GitHub OIDC
to upload the verified wheel and source archive. Only that job can request
an identity token. Confirm the distribution license before approving publication.

After PyPI succeeds, the GitHub release job verifies both SHA-256 digests
against PyPI and attaches the same wheel and source archive to a prerelease
with generated notes. It tags the merged commit as `v<version>`, for example
`v0.1.0b1`. Allow GitHub Actions to create these tags and releases with
`contents: write`. Only the release job requests that permission.

Existing PyPI filenames and GitHub releases are skipped. A merge with an unchanged version cannot
replace an existing release. For a failed upload, rerun the failed job within
seven days while the artifact is available.

1. Keep the Beta classifier and increment the PEP 440 beta number in
   pyproject.toml for each new beta. Run `uv lock`. Update README examples
   and CHANGELOG.md including breaking changes.
2. Run the checks in [AGENTS.md](../AGENTS.md) and confirm CI across the
   supported Python and Django matrix. Install the built wheel in a clean app.
3. Record [live results](testing.md) for both login modes, network paths,
   migrations and rollback, reconnects, credential refresh, multiple workers
   and resource cleanup under sustained traffic. Include version, platform,
   date, duration and any open defects. Omit identifiers and credentials.
4. Stay in beta until these checks pass and critical issues are resolved.
   Obtain explicit approval before promotion to 0.1.0rc1 and then 0.1.0.
   Revalidate the candidate before updating the stable classifier.

Manual tagging and pushing require separate authorization. Update the workflow's
beta restriction only after explicit approval to change release channels.
