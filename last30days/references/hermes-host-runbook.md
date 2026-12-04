# last30days on the Hermes TUI host: proven run pattern

Topical depth for running this skill on THIS user's host. The skill's own
references govern the general flow; this file records what was actually
exercised and verified across four research runs.

## Environment facts (re-resolve cheaply, don't assume)

- Interpreter is already resolved once and stable: the Hermes generation venv
  python3.14 (`--resolve-save-dir` works with it). Keep using that exact
  assignment in every shell call; do not re-run the preflight each time.
- Save dir: `~/Documents/Last30Days` (default). Raw files land as
  `<topic>-raw-v3.md`; a generic Chinese-only topic may collide into
  `last30days-raw-v3.md` — check the saved-path line before appending
  supplements.
- Config gate behavior AFTER first-run skip + `--no-reddit-session`:
  the gate prints `1` when `FROM_BROWSER=off` is set, else `REDDIT_OFFER`.
  `REDDIT_OFFER` is not a re-ask — handle it once via the reddit-session
  reference, record the answer, continue.

## Host capability mapping

- "WebSearch" = the session's `web_search` tool. "AskUserQuestion" = the
  `clarify` tool. Non-modal prose flow applies.
- Isolated web search: dispatch ONE `delegate_task` subagent for all
  pre-engine lookups, and ONE for post-engine supplements — the subagent's
  searches don't pollute the main conversation's tool-call budget, and results
  return as one message. Brief it to return data only (title/URL/date/1-2
  lines + a Resolved section), max ~7 searches, no page extraction.

## Recurring engine behavior on this host

- Reddit site search is 403-blocked from this network; Arctic Shift is slow
  (deadline-reached partials). Treat Reddit as partially covered and say so —
  the keyless fallback still finds on-topic threads sometimes.
- `EXCLUDE_SOURCES=jobs` for Chinese companies with no public ATS — the jobs
  lane otherwise burns 45 s timing out on lever probes.
- Plan validation: `polymarket_hints.related` only accepts relation values
  player/person/product — anything else exits 2 with a clear message; fix and
  rerun, no information is lost.

## Chinese-entity research pattern (verified twice)

Chinese B2B companies have ZERO English community footprint. Expect the
nothing-solid floor; the report's value comes from the supplement lane:

1. Pre-research subagent: entity confirmation (registration info, official
   site, same-name disambiguation), recent 30-day events, industry context.
2. Engine run with bilingual anchor query (`English Chinese name`) and
   identity anchors naming the entity to dodge same-name pollution (e.g. a
   Shanghai SOE dominating the query). Unlisted → no ticker, no GitHub,
   generic broad subreddits only.
3. When the engine returns nothing-solid: DO NOT quote rejected Reddit
   items. Verify the pre-research's flagged items (truncated titles, polluted
   mirror sources) with 1-2 direct web searches, then write the report from
   the verified Chinese-news evidence, stating plainly that English community
   evidence was zero and Reddit coverage was partial.
4. Always note a polluted-mirror finding if the company's own site has one
   (spam-injected port-mirror) — it is actionable intelligence for the user.

## Patent-digest check on this host

When the engine emits a Patent Digest, the two strongest concrete candidates
go back through the Step-2 supplement dispatch for product/coverage checks
(a shipped open-source product line matching the filing's subject, or sibling
filing attribution, are the two usual outcomes that kill a signal). No match
found → no patent section; the footer keeps its patent line as-is.
