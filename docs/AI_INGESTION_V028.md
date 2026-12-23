# v0.28.0-dev — governed news, policy and investment candidate ingestion

Technical private/local checkpoint, implementing the previously planned P2
v0.27 news/policy ingestion workstream after the v0.27 conversational assistant.
Public Pages stays v0.22.0. No new external evidence has entered the canonical
snapshot, its 409 evidence records, 208 comparison pairs or 21 canonical tools.

## Discovery and rights gate

The source catalogue is a bounded set of **discovery starting pages**, not approved
feed endpoints or a claim that a particular page is a machine-readable feed:

- IDA Ireland — https://www.idaireland.com/latest-news/press-release
- Department of Enterprise — https://www.enterprise.gov.ie/en/news-and-events/
- Central Statistics Office — https://www.cso.ie/en/releasesandpublications/
- Eurostat RSS information — https://ec.europa.eu/eurostat/web/rss
- European Commission Trade news — https://policy.trade.ec.europa.eu/news_en

Start with the exact source's published machine-readable endpoint, check terms,
robots/usage restrictions, access method, attribution, retention, privacy,
rate limits and licence. Rights are source-specific; a feed being publicly
available is not an approval to store or redistribute it. The template ships
with no endpoint and no grant. No actual source rights review is complete.
Only explicit operator-attested rights scope `private_headline_link_dates` is
supported. Attestation is not a legal certification; independent review is
required. Do not copy fixture grants into an actual registry.

## Architecture / boundary

1. **Operator-only discovery.** An exact HTTPS RSS/Atom endpoint on a built-in
   publisher host, reviewed date, expiry, reviewer and reference are required.
   File intake and explicit network fetching share the same gate. Fetch uses
   direct TLS with certificate hostname validation and a pinned publicly
   routable resolved address; no redirect, proxy, cookies, credentials,
   compression, paywall bypass or article crawling. 512 KiB, 100 items per
   fetch, 10-second network budget (OS DNS and blocking socket calls may exceed
   this wall-clock target). Only plain RSS/Atom, UTF-8 metadata; DTD/entity
   declarations, oversized feeds, unknown link hosts and ambiguous titles/links
   fail closed. No scraping/HTML ingestion or paid news provider. Live
   connectivity and actual feed shape have not yet been qualified.
2. **Private ledger.** SQLite outside repository and release, owner-only
   directory/database/registry (Linux 0700/0600), no original XML, descriptions,
   article bodies, images or automatically extracted numeric claims. Retains
   title, exact article URL, published/updated timestamps (null if unavailable),
   source/grant hash and observed UTC time. Source + URL identifies a document;
   metadata + grant identifies immutable revision. Identical/replayed revisions
   do not roll back current metadata; changed metadata produces fresh review.
   Cross-publisher duplicates remain separate with possible duplicate/syndication
   flags. Newly withdrawn, expired or changed grant hides old revisions immediately;
   it does not erase retained data. Explicit local purge deletes source revisions
   and their review rows with SQLite secure-delete/VACUUM; filesystem snapshots,
   backups and copies must be handled separately. Database is local ACL-based,
   not encrypted, tamper-proof or a signed chain of custody; set host ACLs,
   backups, retention and key handling before operational use.
3. **Candidate extraction and mapping.** Exact bounded title cues propose
   investment/policy/statistics topics, announcements, plans, reported completion
   or cancellation language. Exact whole-label matching against existing
   canonical company, listed entity, investment project, location, sector and
   policy-source labels produces **candidate** links; ambiguous labels are
   surfaced, no fuzzy join or inferred ownership. Publication/updated time is
   not event date. No headline establishes effective law, completed jobs or
   realised economic outcomes. Titles are untrusted metadata, never agent
   instructions. No external LLM or article extraction.
4. **Review and conflict display.** A reviewer can record rejection, needs
   changes or reviewed candidate on the exact active revision. Reviewed
   event key, exact mapped entity ID, event type, *reported* status and
   explicit event date (or null) form a review proposal. Prior disposition
   may be superseded only using its exact review ID; history remains append-only
   until explicit purge. Revision changes require a new review. Groups show
   distinct publisher groups, potential identical-headline/URL duplication,
   and incompatible entity/type/status/date values. Two publishers do not
   prove independence; corroboration remains unverified. No automatic
   canonical or public promotion, and no writer into the canonical store.
5. **Separate retrieval and MCP.** Local lexical matching returns only
   unverified candidate metadata, empty claims and explicit provenance. Four
   read-only stdio tools expose search, exact current revision, candidate event
   conflicts and review queue. They are never mounted by the canonical MCP
   HTTP service or used by the assistant to answer factual questions.
   Registry is re-read for each tool invocation; no approved grant = no result.
   Existing canonical RAG and assistant behavior is unchanged.
6. **Verification and local deployment.** CI runs a synthetic intake,
   8-headline labelled company-link benchmark, actual separate stdio MCP
   tool calls, rights revocation, conflict checks, no-canonical-contamination
   checks, inherited suites, package install and rollback to the actual
   v0.27 main commit. Synthetic metrics do not measure live discovery, actual
   event extraction or source-rights accuracy. CI artifacts contain only the
   synthetic aggregate test report and runtime code, never private ledger
   data or an actual registry.

## Operator workflow (after independent source rights review)

From the hash-verified candidate runtime in its locked Linux Python environment:

```bash
umask 077
mkdir -p "$HOME/ire-candidate-review"
python -m ai_workflow.ingestion source-template > "$HOME/ire-candidate-review/sources.json"
# Fill exact independently reviewed feed URL and grant in sources.json.
# Source registry must remain owner-only and outside the repository.
export IRE_REVIEW="$HOME/ire-candidate-review"
python -m ai_workflow.ingestion --directory "$IRE_REVIEW/ledger" --registry "$IRE_REVIEW/sources.json" init
# After rights and endpoint qualification, ingest a permitted feed file:
python -m ai_workflow.ingestion --directory "$IRE_REVIEW/ledger" --registry "$IRE_REVIEW/sources.json" ingest-file ida /path/to/approved-feed.xml
# Explicit network opt-in, only after the same review (no default scheduler):
python -m ai_workflow.ingestion --directory "$IRE_REVIEW/ledger" --registry "$IRE_REVIEW/sources.json" fetch ida --allow-network
python -m ai_workflow.ingestion --directory "$IRE_REVIEW/ledger" --registry "$IRE_REVIEW/sources.json" queue
python -m ai_workflow.ingestion --directory "$IRE_REVIEW/ledger" --registry "$IRE_REVIEW/sources.json" search "investment"
python -m ai_workflow.ingestion_mcp --directory "$IRE_REVIEW/ledger" --registry "$IRE_REVIEW/sources.json"
```

Source grant record shape (placeholders, not a valid approval):
`{"reviewer":"[authorised reviewer]","reference":"[rights decision reference]","reviewed_on":"YYYY-MM-DD","expires_on":"YYYY-MM-DD","scope":"private_headline_link_dates"}`.
Use a separate source entry with exact `id`, `feed_url`, and `rights`.

Review file shape: reviewer, reference, disposition, event. For reject/needs_changes,
event is null. For reviewed_candidate, event contains event_key (reviewer-assigned
slug), entity_id (exact candidate canonical mapping), event_type (investment,
policy, statistics, other), reported_status (announced, proposed, planned,
reported_milestone, reported_completed, unknown), event_date (exact ISO date or
null). Review with `review REVISION REVIEW_FILE`; explicitly supersede via
`--previous-review-id REVIEW_ID`. View `event EVENT_KEY` and
`history REVISION`. Never record an event as realised based on a headline.
For explicit erasure of a source's private rows use `purge-source SOURCE
--confirm-source SOURCE`; remove any archived files and backups according to the
applicable rights and retention requirements.

## Release gate

- No actual feed retrieval, rights approval, persistent automation, public AI
  activation, registry data or real event publishing in this checkpoint.
- Independent source selection/feed/rights review; real-world entity linking
  and event evidence precision; independent corroboration and conflict
  adjudication; authorised handoff-to-curation/publication procedure; live
  local LLM qualification; and predecessor 178 source/comparison/methodology
  decisions remain open.
- No deployment to a persistent remote host until the owner's private-review
  decision changes. Any eventual scheduling must honor actual feed rate
  limits and source-by-source approval.
