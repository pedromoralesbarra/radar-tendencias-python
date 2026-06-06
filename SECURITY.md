# Security Policy

## Supported Versions

The `main` branch receives security updates.

## Reporting a Vulnerability

Do not publish secrets, tokens, database files, generated reports, or personal data in public issues.

If you find a vulnerability, report it privately to the repository owner and include:

- affected repository and branch
- steps to reproduce
- expected and actual behavior
- any logs without credentials or personal data

## Operational Notes

- Keep `.env`, `data/`, `reports/`, `*.db`, and `*.sqlite` out of Git.
- Set `RADAR_API_KEY` before exposing the API outside localhost.
- Store `GITHUB_TOKEN` only in environment variables or GitHub Secrets.
- Rotate any token immediately if it is accidentally committed.
