# v0.25.0 private AI runtime technical assurance

Scope: Linux x86_64, CPython 3.12. This stage does not change the public
dashboard version, provision infrastructure or approve public AI access.

## Dependency and advisory gate

- The previous CI-tested runtime had 29 distributions. The first dependency
  scan on 23 December 2026 identified five known advisories affecting MCP
  1.29.0 (CVE-2026-59951, CVE-2026-116685, CVE-2026-116684,
  CVE-2026-116686, CVE-2026-115563). The scanner recommended 1.30.0
  or 2.2.0; use the minimal 1.x upgrade and test compatibility.
- The authoritative Linux CPython 3.12 runtime dependency lock is
  `requirements-ai-lock-linux-py312.txt`. Do not use the single direct
  dependency file for a promoted release. Wheels must match the committed
  SHA-256 lock, all exact pins must be present, installation is offline from
  verified wheels, and `pip check` must succeed.
- CI runs pip-audit in a separate environment, scans every locked distribution,
  and rejects missing, skipped, mismatched or vulnerable packages; scanner errors
  also fail the gate. Audit evidence is retained for 14 days. Results are
  point-in-time known-advisory checks, not a penetration test or approval.
- The release archive and runtime manifest include the dependency lock, so
  modifying it invalidates the candidate identity. Previously packaged
  baselines are backwards compatible for local rollback drills only.
- Private HTTP accepts only explicit loopback authorities, rejects duplicate
  security/framing headers, incompatible encodings, conflicting transfer and
  length headers, and body length mismatches.

## Local installation and verification

Use a fresh virtual environment outside the immutable installed release tree,
on the same supported Python/platform. From the verified candidate release:

```bash
python3.12 -m venv /path/to/private-venv
/path/to/private-venv/bin/python -m pip download --only-binary=:all: --no-deps --require-hashes -r requirements-ai-lock-linux-py312.txt -d /path/to/private-wheelhouse
/path/to/private-venv/bin/python -m pip install --no-index --find-links /path/to/private-wheelhouse --only-binary=:all: --no-deps --require-hashes -r requirements-ai-lock-linux-py312.txt
/path/to/private-venv/bin/python -m pip check
```

The operator must verify the candidate manifest and the latest advisory scan
before starting the service using this environment; never restore a vulnerable
SDK just to roll back application code. A release pointer rollback does not
by itself recreate the old Python environment. Stop the service and keep it
private if no validated, non-vulnerable rollback combination exists. Do not mix
the audit scanner's dependencies with the private runtime.

## Not approved by this stage

Independent evidence, model/analytical review, security review, acceptance
sign-off, and any persistent remote deployment remain separate gates. The
private runtime is loopback-only; no remote host or public MCP endpoint is
authorized. The static public dashboard serves only its existing validated
data and UI.
