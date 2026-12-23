# Security and private material

The Dashboard runs locally and defaults to read-only access. The [optional local interaction mode](docs/LOCAL_INTERACTION.md) can record decisions in the current project. Keep the default loopback binding. The service does not provide network authentication, tenancy or remote sharing. Treat project documents and logs as untrusted input. Display them as text and access them within the workspace boundary.

The CLI executes project Python only when the user requests the run workflow. It is not a sandbox for untrusted source code. Review a downloaded example before executing it. Credentials, private paths, contest identities and unreleased problem material belong outside a public patch or issue.

For a suspected vulnerability, preserve a minimal reproduction using synthetic data. Do not post sensitive details, actual workspaces or keys publicly. The current GitHub Preview has no dedicated private reporting address. If you already have a private contact with the maintainer, use it. Otherwise, request a private contact without disclosing technical details.

This document does not claim a security audit, identity authentication, continuous maintenance or a response-time commitment. See [support and limitations](docs/SUPPORT_MATRIX.md) and [release scope](LICENSE_SCOPE.md).
