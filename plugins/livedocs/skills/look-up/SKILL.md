---
name: look-up
description: "Use when answering questions about any library, framework, SDK, API, CLI tool, or cloud service — how to use it, its config, its latest version, API signatures, migration, or CLI usage. Routes the question to the highest-fidelity PRIMARY source via the LiveDocs MCP (llms.txt / package registry / repo / OpenAPI / GraphQL / CLI introspection) instead of relying on possibly-stale training data or a lossy pre-built index. Use when the user asks for look-up or needs this workflow's documented capabilities."
---

# look-up

You have the **LiveDocs** MCP — it fetches the *latest* docs from each library's
canonical **primary source**, live. Everything LiveDocs returns is fetched on
demand; it never serves a pre-built index. Your job is to route a question to the
right tool, and prefer LiveDocs primary sources over training memory (which lags).

## Step 0 — Classify the query (per-question): has-local or web-only?

Before routing, ask of **this specific query** (classify per-question, NOT per-target —
the same tool can be both): **is there a LOCAL, version-matched authoritative source
for what's being asked?**

- **web-only** — the authoritative docs live only online: a hosted tool's features/config
  (e.g. "how do I configure MCP in Claude Code"), a SaaS/REST API, a docs site. → go to
  **Decision flow** and answer from web-latest. **No version reconciliation, no upgrade
  prompt** — you don't "install" web docs, and you make **no** `introspect`/installed call.
- **has-local** — the answer depends on an installed artifact: an installed package's
  API/behavior, an installed CLI's flags, or the **effective language runtime** version. → go to
  **Version reconciliation**: **detect** (eager, cached, silent) anchors the answer to the local
  version; **offer** an upgrade only when it's relevant. A bare conceptual query with no
  consuming project falls through to web-latest.

Same tool, split per-question: "how do I configure Claude Code" = web-only;
"what flags does the installed `claude` take" = has-local.

## Version reconciliation (has-local) — detect, then offer

Two phases, so reconciliation can be **proactive without being noisy**.

**Detect — eager, cached, silent.** When a query is inside a project with a resolvable local
target (installed package, CLI, or **language runtime**), resolve the local version *once* and
silently anchor every answer to it. Cache the detect result **per project working directory**
(key it on the relevant pin files) so you don't re-introspect on every turn. Web-latest stays
current cheaply because `latest_version` sits behind an ETag conditional-revalidation cache —
when nothing changed, staying up to date costs almost nothing.

**Offer — lazy, only when relevant.** Offer an *upgrade* only when the answer is
version-sensitive OR an actual skew/error shows up ("why doesn't X work", "should I upgrade",
"does my version have Y"). When the version gap doesn't affect the answer, stay silent — no
upgrade prompt. A bare conceptual question with no consuming project → skip the local lookup.

**Local sources:**
1. installed **package**: `introspect{kind:"r-pkg", target:"<pkg>"}` (R; npm/pip to come) —
   `resolved_env` says which library answered.
2. installed **CLI**: `introspect{kind:"cli", target:"<cmd>"}`.
3. **language runtime** (Python / Node / Go / Rust / Java / .NET / Swift / R;
   `javascript` aliases to node):
   `introspect{kind:"runtime", target:"<language>" or "auto"}` → the *effective* runtime version.
   Active toolchain is authoritative; declared pins (`.python-version`, `go.mod` `go`,
   `swift-tools-version`, …) only cross-check; a bare constraint or a language-mode declaration
   returns **not resolved** rather than a guessed version. Anchor stdlib/syntax/API answers to
   the effective version — a project pinned to Python 3.11 gets 3.11 answers, not 3.13.

**Latest, then defer to local:**
- `latest_version{library, ecosystem}` → web-latest (for a runtime, the language's latest release).
- Compare — the local version is **always the answer**; web only gates the upgrade:
  - local **==** latest → answer from local.
  - web newer, user **declines** → answer from local.
  - web newer, user **confirms** → **you** (not the MCP) run the install/upgrade
    (`install.packages(...)` / `npm i` / `pip install -U` / a runtime version-manager), then
    answer from the now-updated local.
  - **Invariant**: every branch ends "answer from local". Never present web-latest as the
    answer to a has-local query.

**Install is a confirmed mutation** — never install or upgrade without **explicit user
confirmation**; if not given, nothing changes. The MCP stays **read-only** (it introspects,
never installs).

## Decision flow

1. **Identify the entity** in the question: the library/tool/API, and — if it's a
   package — its **ecosystem** and, if the question is version-specific, the
   **version**. This is the one fuzzy step; the tools take it from there.
   - Ecosystems + library format: `npm` (`react`, `@scope/name`), `pypi` (`fastapi`),
     `crates` (Rust: `serde`), `go` (full module path `github.com/gin-gonic/gin`),
     `rubygems` (`rails`), `jsr` (Deno: `@std/assert`), `packagist` (PHP: `vendor/package`),
     `maven` (JVM: `group:artifact`), `cran` (R: `dplyr`).
   - `npm`/`pypi` auto-detect if you omit ecosystem; the others **must** be named.

2. **Pick the tool by question type:**

   | The question is about… | Call |
   |---|---|
   | "what's the latest version / did X change / what's new" | `latest_version` (exact version + changelog URL) |
   | a **specific version** (e.g. React 18 vs 19) | any of the below + `version:"18.3.1"` (honored for npm/pypi/crates/go/rubygems — see `latest_version`'s `pin_honored`; llms.txt/repo URLs are always latest and get labeled) |
   | how to use / configure / general docs | `resolve_source{..., fetch_top:true}` — ranked list + the top result's raw content in ONE call. On a `top_content` miss (note in the response), descend the list with `fetch_docs` |
   | exact API surface — endpoints, request/response shape | `introspect` (kind=openapi or graphql) |
   | a CLI's flags / subcommands / installed version | `introspect` (kind=cli, target = bare command) |

3. **One call, not two**: `resolve_source{fetch_top:true}` returns the ranked
   sources `{kind,url,fidelity,freshness,version}` AND the top result's verbatim
   content (`top_content`) in the same call — prefer it for docs/config questions
   (saves a whole round-trip). If `top_content` is missing (the response says so
   explicitly), descend the ranked list with `fetch_docs` on the next `url`. For
   exactness-critical answers (config keys, API signatures) always use the **raw**
   content rather than paraphrasing a snippet.

4. **When there's no primary source.** If `resolve_source` returns `{"sources":[]}`,
   LiveDocs found no live primary source. Prefer another *dynamic* route first
   (name the ecosystem, try the repo directly, or a live web search + fetch the real
   page). Only as a last resort consult **context7** — and treat it strictly as an
   external **reference index**, not part of LiveDocs: it's a periodically-recrawled,
   LLM-summarized snapshot (snippets are generated by a model and can be weeks old),
   so label any answer from it as lower-fidelity and non-live. LiveDocs itself never
   serves that index under its own name.

## Explicit invocation (`/livedocs:look-up`)

The user can invoke this skill directly: `/livedocs:look-up <target> [topic...]`.
Invocation arguments (empty when the skill fired implicitly): the arguments supplied with the skill invocation

Classify the **first** argument token into exactly one of four shapes — **URL**,
**ecosystem-hint**, **Language**, **Package** — in this precedence order (CLI
introspection is a resolution-time fallback inside the Package shape, not a
separate classification); any remaining tokens are a **topic filter** applied
when reading the fetched docs:

1. **URL** — token starts with `http://` or `https://` (scheme match is
   case-insensitive). Default route: `resolve_source{docs_url}` → `fetch_docs`.
   Route to `introspect{kind:"openapi"|"graphql"}` instead only when the path is
   a named API schema/endpoint (case-insensitive: `/graphql` → graphql;
   `/openapi.json`, `/openapi.yaml`, `/swagger.json`, `/swagger.yaml` → openapi),
   or as a **best-effort fallback** when docs-site resolution returns
   `{"sources":[]}` (`/graphql` paths → graphql, everything else → openapi; if
   that introspection fails to validate, report that no docs source was found —
   never claim the URL is an API schema).
2. **Ecosystem hint** — split the token **once at the first `:`** into a prefix
   and a remainder; it is a hint only when **all** hold: (a) the prefix matches
   (**case-insensitively**) one of the known ecosystem ids (`npm`, `pypi`,
   `crates`, `go`, `rubygems`, `jsr`, `packagist`, `maven`, `cran`); (b) the
   remainder is **non-empty**; (c) the remainder's first character is **not** `/`.
   (c) separates a hint from a URL scheme (`npm://x`'s `:` is followed by `//`);
   (b) means a bare `npm:` / `cran:` is **not** a hint; a non-ecosystem prefix
   (`foo:bar`, `C:\path`) is **not** a hint. In every not-a-hint case pass the
   **whole** token (colon included) through to Language then Package. When it IS a
   hint, lowercase the prefix as the named ecosystem and resolve the remainder as
   a **Package** in that ecosystem, applying rule 4's `name@version` parsing to the
   remainder **only**. The remainder is otherwise the package identifier
   **verbatim**, never re-checked as a URL/hint/Language, and the **rule-4 CLI
   fallback does NOT apply** — a hint committed to a package ecosystem, so
   `npm:make` resolves the npm package `make`, never the CLI. A remainder with
   colons (a Maven coordinate `maven:com.google.guava:guava`) stays intact; the
   only pin form on a hinted remainder is `@version` (`maven:g:a@1.0`), so a native
   `maven:group:artifact:version` colon-version is part of the coordinate, not a
   pin. This is the explicit
   **escape hatch**: it *overrides* Language-set shadowing (`npm:go` → the npm
   package `go`, **not** the Go runtime) and names the ecosystem for named-only
   registries (`cran:dplyr`). The hint selects a package ecosystem only; it never
   routes to a URL, a CLI, or a runtime.
3. **Language** — token matches (case-insensitively) one of: r, python, node,
   javascript, go, rust, java, dotnet, swift. The engine treats `javascript` as
   an alias of `node` — pass the requested identifier through; the resolution
   source discloses the node probe. Route to `introspect{kind:"runtime",
   target:<language>}` and anchor language/stdlib answers to the effective local
   version per **Version reconciliation** above. When the runtime comes back
   **not resolved** (no version source in the project, or a language the engine
   has no runtime adapter for — today it probes
   Python/Node/Go/Rust/Java/.NET/Swift/R), say so explicitly and answer from
   web-latest language docs.
   Never present a guessed version as the local one. A bare first token equal to a
   language name always routes as Language — to look up a **package** that shares
   a language name, prefix it with the ecosystem hint (rule 2): `npm:go`,
   `cran:r`, `crates:swift`.
4. **Package** — any other token, optionally version-pinned as `name@version`.
   An `@` counts as a version separator only when it is not the first character
   and the suffix after the **LAST** `@` is non-empty — a leading `@` is part of
   the name (`@types/node` has no pin; `@scope/pkg@1.2.3` pins 1.2.3;
   `foo@bar@baz` → name `foo@bar`, version `baz`; `react@` with an empty suffix
   means no pin and the trailing `@` is stripped → library `react`). Route:
   `resolve_source{library, ecosystem, version?}` → `fetch_docs` on the top
   result. Identifying the ecosystem is **your** fuzzy step per **Decision flow**
   step 1: npm/pypi auto-detect, every other ecosystem must be named by you in
   the call (e.g. `dplyr` → `ecosystem:"cran"`). The **ecosystem hint** (rule 2)
   is the user-facing form of naming it — when the user writes `cran:dplyr` the
   ecosystem is already chosen for you. Version pins are honored by the
   npm/pypi/crates/go/rubygems registry legs (each confirmed at its per-version
   endpoint); jsr/packagist/maven/cran serve latest only. `latest_version`
   returns `pin_honored` (true = the pin was confirmed and `version` is exactly
   the pin; false = latest-only ecosystem, version not found, or a non-exact
   token such as an npm dist-tag / partial version). On `false`, `version` is the
   registry's current resolution — which may be the latest OR the concrete
   version a tag/partial resolved to (e.g. a prerelease), so don't present a
   `pin_honored:false` version as the latest stable. Trust that boolean rather
   than guessing, and say when a pin was not applied. Either way the docs/repo
   URLs remain latest (default-branch), so llms/repo sources stay labeled
   not-pinned even for a honored registry pin.
   **CLI fallback**: package resolution returned `{"sources":[]}` AND the token
   names an installed command → `introspect{kind:"cli", target:<token>}`.

With **no arguments**, this invocation simply loads the routing guidance — behave
exactly as when the skill fires implicitly, answering subsequent questions per the
Decision flow. Never error or demand an argument.

URL and CLI targets remain subject to the MCP engine's own guards (SSRF host
classifier on every outbound fetch; CLI command-name shape validation, a
`--help`/`--version` flag allowlist, and argv-only execution) — this section
adds routing, not a bypass of those checks.

Shape examples: `/livedocs:look-up R` → runtime introspect via the R depth
adapter — anchored to the local R toolchain version when R/Rscript is installed;
DESCRIPTION `Depends` is only a lower-bound cross-check (never the effective
version), and with no toolchain the honest not-resolved degrade applies ·
`/livedocs:look-up javascript` → engine alias to the `node` adapter, anchored to
the local Node version · `/livedocs:look-up npm:go` → **ecosystem hint** overrides
language shadowing → the npm package `go` (not the Go runtime) ·
`/livedocs:look-up cran:dplyr` → hint names CRAN → `resolve_source{ecosystem:"cran"}`
for `dplyr` · `/livedocs:look-up crates:serde@1.0.100` → hint + pin →
`ecosystem:"crates"`, `version:"1.0.100"`, confirmed at the per-version endpoint ·
`/livedocs:look-up react@18.3.1` → registry pins the
exact version (`pin_honored:true`); a partial `react@18` or a dist-tag isn't an
exact version and comes back `pin_honored:false` ·
`/livedocs:look-up serde@1.0.100` → you name `ecosystem:"crates"`; the pin is
confirmed at the crates per-version endpoint (`pin_honored:true`, `version` is
1.0.100) while the docs/repo URLs stay latest-labeled ·
`/livedocs:look-up dplyr mutate` → you name `ecosystem:"cran"`, resolve dplyr,
read docs for `mutate` · `/livedocs:look-up https://api.example.com/openapi.json`
→ OpenAPI introspection · `/livedocs:look-up https://hono.dev` → docs-site
resolution → `fetch_docs` · `/livedocs:look-up gh` → package resolution first (a
same-named registry package wins deterministically); on a miss with `gh`
installed → CLI introspection.

## Examples

- *"What's the newest FastAPI and what changed?"* →
  `latest_version{library:"fastapi", ecosystem:"pypi"}` → report version + open the changelog.
- *"How do I set up Hono middleware?"* →
  `resolve_source{docs_url:"https://hono.dev"}` → `fetch_docs` the `llms-full.txt` hit → answer from raw.
- *"What endpoints does this service expose?"* (you have its URL) →
  `introspect{target:"https://api.example.com", kind:"openapi"}`.
- *"What gh subcommands exist for releases?"* →
  `introspect{target:"gh", kind:"cli"}`.
- *"Does React 18 support `use`?"* (version-specific) →
  `resolve_source{library:"react", ecosystem:"npm", version:"18.3.1"}` → the **registry** leg resolves that exact version; the repo/changelog and llms.txt legs are default-branch/latest and get labeled "NOT pinned to 18.3.1" — trust the registry version, not the repo content, for a pinned answer.
- *"Latest tokio (Rust)?"* → `latest_version{library:"tokio", ecosystem:"crates"}`.

## Why this beats guessing or a generic index

Training data lags releases; a pre-built index lags re-crawls and can only return
ranked snippets. LiveDocs reads the **current** primary source and can return it
**raw**, plus the **exact** latest version (registry) and the **API contract
itself** (introspection). When you can reach a primary source, use it.
