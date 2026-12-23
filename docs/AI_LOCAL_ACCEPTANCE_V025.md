# v0.25.0-dev local release and acceptance handoff

**Decision (22 Dec 2026): keep MCP local/private until independent review is
complete.** No remote host provisioned, no external endpoint, no change to
public dashboard release v0.22.0. All data remains the existing canonical
snapshot. This checkpoint does not approve any methodology or reuse rights.

## Local release artifact

The dedicated AI CI workflow builds a deterministic ZIP of the read-only Python
runtime, exact canonical snapshot, pinned MCP requirement and hash-locked Linux runtime dependencies. It excludes
credentials, generated caches, Git metadata and irrelevant files.
`private-ai-local-release-manifest.json` contains the exact checked-out commit,
snapshot SHA-256, runtime file digests, runtime SHA-256 and archive SHA-256.
The MCP release manifest also reports its runtime SHA-256, allowing verified
local smoke to match the staged files, not only the data.
The ZIP and checksums are **not a digital signature**. Obtain the manifest from
a trusted successful GitHub workflow; do not trust a digest provided with an
untrusted archive. Use a private, operator-controlled directory and a trusted
Python environment. The Linux x86_64 CPython 3.12 lock covers all 29 runtime
distributions with SHA-256 wheel hashes, and the dedicated advisory gate fails
closed. See [technical assurance](AI_TECHNICAL_ASSURANCE_V025.md) for the
installation and scan requirements. Independent security approval is still pending.

Example, from the reviewed checkout (replace placeholders with exact values in
the successful action artifact; the operator supplies the SHA out of band):

```bash
python -m ai_workflow.release_ops install private-ai-local-release.zip \
  --sha256 <verified_archive_sha256> --directory "$HOME/.ire-private"
python -m ai_workflow.release_ops activate --directory "$HOME/.ire-private" \
  --commit <verified_commit>
python -m ai_workflow.release_ops verify "$(realpath "$HOME/.ire-private/current")"
```

Install refuses overwrite, unexpected or duplicate archive members, traversal,
symlinks, oversized archives, digest mismatch and tampered installed runtime.
Release directories are versioned; only the local 'current' pointer is changed
atomically. Stop the old process before switching and run the new process from
the resolved current release directory. Use a Python 3.12 virtual environment
with hash-locked requirements installed for each approved release; no automatic package
installation or network access by the packaging code. Generate a random bearer
secret and inject it from your local secret manager; never save it in source,
ZIP, logs, chat or the public site.

```bash
cd "$(realpath "$HOME/.ire-private/current")"
python -m ai_workflow.private_http --port 8765
```

In a second authorised terminal (same environment and securely injected token),
run from the candidate management checkout:

```bash
python -m ai_workflow.release_smoke smoke --port 8765 \
  --manifest "$HOME/.ire-private/current/release.json"
```

The smoke probes authentication, origin and oversized-body denial, exact 21
MCP tools, live snapshot and runtime identity, retrieval, comparison,
historical benchmark and no public release. The service is loopback-only.
No persistent service is configured, and no secret is retained by CI.

If smoke fails, stop the process, restore the previous release, restart from
its resolved path with the correct local environment and rotate the secret if
appropriate. Never reinstate a vulnerable SDK; use only a separately validated
non-vulnerable environment or stop the service. Use the same smoke and independently verified manifest. The
previous P1 release did not advertise runtime identity; its reviewed archive
membership and canonical snapshot are checked before its legacy smoke.
Do not start a failed or unreviewed deployment on a public interface.

```bash
python -m ai_workflow.release_ops rollback --directory "$HOME/.ire-private"
```

CI checks out the **actual P1 merge** ed659218e66b29d28428a45564b3d7b91714458a,
packages it and the checked-out candidate, installs both and launches a real
loopback MCP process for baseline, candidate and restored baseline. Each uses
a separate ephemeral random secret; the local rollback must restore the
baseline pointer and produce the same smoke report using the candidate
CI Python environment; it does not recreate a historical dependency environment. It does not claim a
remote rollback or persistent deployment. See `local-rollback-drill.json`.

## Independent acceptance

The artifacts from the AI workflow include:

- `review-queue.json`: evidence references and methodological caveats.
- `independent-review-template.json`: 157 URL-reference decisions, 17 comparison
  group decisions and four empirical/analytical/security/retrieval gate decisions.
  The form binds to the exact runtime and snapshot. All entries are pending.
- `independent-labels-template.json`: blank retrieval-evaluation form. Reviewers
  supply independent questions and complete relevance sets before viewing results.
- `independent-review-status.json`: machine-readable incompleteness status.
- `retrieval-benchmark.json`: prior developer-authored regression evidence.
- `local-rollback-drill.json`: real local process verification.

Named reviewers must document evidence references, approval decisions, notes,
and dates; never enter a placeholder reviewer or equate syntactic completeness
with independent approval. In the rights section, review each URL and record
permitted reuse/storage/attribution, including restrictions. Denial requires
exclusion or remediation rather than a blanket approval. Comparison review
must consider actual source definition and vintage. Methodology review covers
forecast calibration and holdout, allocation assumptions, security/privacy,
and retrieval quality. Reviewers must examine the benchmark limits, not
promote hypothetical models to validated economic estimates.

For retrieval, label at least 20 positive and 5 negative questions,
using exact evidence IDs and an optional collection filter, no developer-fixture
questions. Record reviewer, date, independence declaration and provenance.
Score results at k=5 for lexical, semantic and hybrid. Candidate acceptance
thresholds: macro recall >=0.85 and negative abstention >=0.8. The minimum
sample and negative threshold are proposed engineering defaults, not a
statistical guarantee; a reviewer may require a larger or harder corpus.
Exact duplicate detection cannot prove blinding; human review is mandatory.
The CLI never labels any result as production-ready. Review records must
be authenticated and approved out of band; store them privately.

```bash
python -m ai_workflow.acceptance validate-reviews review-submission.json
python -m ai_workflow.acceptance score-labels independently-labelled.json
```

## Current production gate

Local/private operation only. No durable external VM, no remote smoke or
rollback required until the user authorises a host following independent review.
Keep release status `v0.25.0-dev`. After genuine independent review, reconcile
required changes, rerun test/rollback gates, verify operator authorization and
then consider private hosting. No public AI endpoint enabled.
