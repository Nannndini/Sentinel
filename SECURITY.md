# Security Policy

## Supported versions

Sentinel is under active development and has not published a stable release. Security fixes are currently handled on the `main` branch. No older release or branch is currently designated as supported.

## Reporting a vulnerability

**Do not report security vulnerabilities in public GitHub issues, pull requests, or discussions.** Please use GitHub's private vulnerability reporting feature for this repository (the **Report a vulnerability** option on the repository's Security tab), if it is enabled.

If private vulnerability reporting is unavailable, contact the repository maintainers privately through a verified contact method listed on the maintainers' GitHub profiles. Do not include exploit details or sensitive data in a public message.

When reporting, include (where safe):

- A concise description and potential impact.
- Affected commit, branch, component, and version (if known).
- Reproduction steps or a minimal proof of concept that does not expose real credentials or data.
- Any suggested mitigation.

Please allow maintainers reasonable time to investigate and coordinate a fix before public disclosure. We will acknowledge reports as soon as practical; response and remediation timelines are not guaranteed while the project is pre-release.

## Safe handling of secrets and security reports

- Never commit real API keys, passwords, tokens, private keys, cloud credentials, or production data.
- Use clearly fake test credentials and synthetic repositories in issues, tests, screenshots, logs, and examples.
- If a real secret is exposed, revoke or rotate it immediately with the issuing provider. Removing it from a later commit does not make it safe; it may remain in Git history, forks, caches, or logs.
- Do not paste secrets into GitHub issues, pull requests, chat, CI output, or this repository's test fixtures.
- Redact credentials, personal information, repository URLs containing credentials, and other sensitive values from diagnostic output before sharing it.
- Share proof-of-concept material privately and only to the extent needed to reproduce the issue.

## Scope

Please report vulnerabilities in Sentinel's code, workflows, and supported configuration. Findings in dependencies may also be reported when they create a concrete security impact in Sentinel. This policy is not a request to scan systems or repositories you do not own or have explicit permission to test.
