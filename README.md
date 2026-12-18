# Arzen Deploy Guard Free

Catch a missing Dockerfile, a forgotten configuration key or a tracked `.env` before deployment. Runs on your GitHub Actions runner with Python 3 and Git. No Arzen account, API token, package installation or telemetry.

## Try it in a pull request

Create `.github/workflows/deploy-guard.yml`. Replace the example keys and files with your requirements. Omit either input to skip that list.

```yaml
name: Check deployment configuration
on: [push, pull_request]
permissions:
  contents: read
jobs:
  deployment-config:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803
        with:
          persist-credentials: false
      - uses: Arzen-Automation/deploy-guard-free@v1.0.0
        with:
          required-keys: DATABASE_URL, API_KEY
          required-files: Dockerfile, deploy/config.json
```

The action always requires a regular UTF-8 `.env.example` in the root (up to 1 MiB). For the example above, include these names and commit both required files.

```dotenv
DATABASE_URL=
API_KEY=
```

Remove `API_KEY=` to see a failed check. Restore the line to clear it. The check reports missing names and paths, never template values. Use only nonsecret names in the inputs.

## What it covers

- Checks comma-separated variable names, with optional `export` in the template.
- Checks relative regular files. Use letters, numbers, dots, underscores, hyphens and forward slashes. Symlinks are rejected.
- Fails for files named exactly `.env` anywhere in the Git index. It does not inspect history, validate live credentials or scan every possible secret.
- Runs on Ubuntu with a full working tree. Configure branch rules or workflow dependencies if deployment must wait for this check.

## Need a shared history?

Free runs entirely in CI. [Try the interactive demo](https://deploy.arzenautomation.com/demo/) or [explore Developer](https://deploy.arzenautomation.com/#pricing) for a private reporting workspace and up to five active repository tokens at US$19/month. The paid workflow requires separate setup. Installing Free never subscribes you.

For feedback, open an issue with a minimal fictional example. Keep secrets and private project details out of issues.
