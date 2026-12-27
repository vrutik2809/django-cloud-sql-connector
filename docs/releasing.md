# Releasing from main

Work on short-lived branches and squash reviewed PRs into `main`. The
[Release Please action](https://github.com/googleapis/release-please-action)
reads the squash commits and opens or updates a single release PR.
**Merging the release PR authorizes both GitHub and PyPI publication.**

## One-time setup

1. Install a dedicated GitHub App on this repository only. Grant read/write
   access to contents, pull requests and issues. Set the Actions variable
   `RELEASE_APP_ID` to the App's **client ID** and the Actions secret
   `RELEASE_APP_PRIVATE_KEY` to its private key. The workflow uses a short-lived
   installation token so PR checks start automatically.
2. Protect `main`. Require reviewed PRs and passing CI (title, quality and
   every test matrix job). Enable squash merging only and use the PR title
   as the commit subject. Allow the App to create version tags and releases.
3. Restrict the GitHub environment `pypi` to the `main` branch. The release
   PR review is the approval step, so no additional deployment reviewer is
   needed.
4. In [PyPI Trusted Publishers](https://docs.pypi.org/trusted-publishers/adding-a-publisher/),
   configure project `django-cloud-sql-connector`, owner `vrutik2809`,
   repository `django-cloud-sql-connector`, workflow `release.yml` and
   environment `pypi`. Replace any old workflow registration. Use a pending
   publisher for a new project. Only the PyPI job requests an OIDC token.

## Versioning

| Squash commit | From 0.1.0 | From 1.0.0 |
| --- | --- | --- |
| `fix:`, `perf:`, `revert:` | 0.1.1 | 1.0.1 |
| `feat:` | 0.2.0 | 1.1.0 |
| `feat!:`, `fix!:` or a breaking change footer | 0.2.0 | 2.0.0 |

Maintenance commits such as `docs:`, `ci:`, `build:`, `test:`, `style:`,
`refactor:` and `chore:` do not trigger a release on their own. Include a
scope if useful, for example `fix(postgresql): preserve isolation level`.
Keep any `BREAKING CHANGE:` details in the squash commit body.
To deliberately move to 1.0, include a `Release-As: 1.0.0` footer in a
reviewed feature or fix squash commit.

The initial empty manifest and unpublished package version `0.0.0` let
the Python strategy propose `0.1.0` on the first feature merge. Check for
existing remote tags and PyPI versions before that merge. Use a `feat:`
title for the initial connector PR so the feature survives squashing.

## Reviewing and publishing

- Review the generated changelog, migration guidance, version and distribution
  license. Release Please updates the manifest, `pyproject.toml` and the
  project's entry in `uv.lock`. Its TOML updater wraps scalar values, so
  the lockfile selector filters on `name.value`. Check locked CI when
  upgrading the action.
- Confirm the CI matrix and installed wheel check pass. See the
  [testing guide](testing.md) for optional live validation in a disposable
  environment. Record results and known limitations without credentials.
- Merge the release PR when ready. Keep its generated title, body and labels.
  The Release workflow creates the GitHub Release and tag (such as
  `v0.1.0`), then reruns CI on the tagged SHA. It checks the version and
  uploads the tested wheel and source archive to PyPI. Once their SHA-256
  digests match PyPI, it attaches the same files to the GitHub Release.

## Recovery

A GitHub Release can exist before PyPI publication completes. Inspect the
original Release run and **rerun failed jobs** within seven days to reuse
the release outputs and retained distributions. Rerunning the entire workflow
may skip publication because the release already exists.

Existing PyPI files are skipped. The assets job checks both digests and
uploads only missing GitHub assets. On a mismatch, stop and investigate.
Never overwrite a published file or move a tag. If the build needs correcting
or the original artifacts have expired, use a reviewed fix and a new version.
