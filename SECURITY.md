# Security Policy

Aquinas consists of Markdown skill instructions, static HTML/Markdown templates, and small Python standard-library scripts. It runs no remote server, holds no user accounts, stores no API keys, and collects no telemetry. Security and integrity risks here concern what skill instructions, ingested documents, or helper scripts could cause an assistant to do.

## What to report

- **Prompt injection:** any flaw where untrusted text inside an uploaded syllabus, fetched web page, paper PDF, search snippet, or `.bib` file can override skill rules, exfiltrate local files, or trigger unwanted commands.
- **Learner and author privacy:** any instruction, template, or script that saves, repeats, or publishes private learner records, grades, unpublished manuscripts, or personal details without explicit agreement, or that infers/labels a learner's health or learning condition.
- **Academic integrity bypasses:** any prompt pattern or template flaw that causes `assignment`, `writing`, or `lab` to leak hidden answers or ghostwrite submittable graded coursework.
- **Template and script vulnerabilities:** XSS, unsafe HTML injection, command injection, or path traversal in `templates/`, `examples/`, or `scripts/`.
- **Private data in the repository:** anything resembling real learner data, private course material, restricted exams, or personal identifiers.

Factual or formatting bugs in reference material (for example, an outdated citation rule or broken open-source URL) are ordinary issues rather than security vulnerabilities; open a standard GitHub issue for those.

## How to report

Use GitHub's private vulnerability reporting on this repository:

1. Open the repository's **Security** tab on GitHub (`Students-of-Local/aquinas`).
2. Select **Report a vulnerability**.
3. Include the skill or file path, the exact input or reproduction steps, the assistant/runtime used, and the observed outcome. Use synthetic examples rather than real personal or student data.

## Supported versions

Only the latest commit on `main` and the latest tagged release receive security fixes.
