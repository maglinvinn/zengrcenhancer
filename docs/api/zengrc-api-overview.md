# ZenGRC API — Working Notes

**Status: unofficial notes, not the spec itself.** This file was compiled from
search-engine snippets of ZenGRC's public API reference
(`https://docs.api.zengrc.com/`), because the environment that produced this scaffold
couldn't execute JavaScript or make live outbound requests to pull the full
OpenAPI/Swagger document. Treat everything here as a reasonable starting point, and
replace it with content generated from the real spec as soon as you can fetch one
(see `scripts/fetch_openapi_spec.py` and `CLAUDE.md` §5).

## Source

- Official docs: <https://docs.api.zengrc.com/>
- The docs are rendered with Redoc from an OpenAPI 3 (OAS3) definition.
- Some individual ZenGRC tenants appear to host their own mirror of the same docs at a
  tenant-specific subdomain (e.g. `https://gitlab.api.zengrc.com/`,
  `https://aiven.api-eu.zengrc.com/`) — this may just be the tenant's actual API host
  self-documenting via Redoc when visited in a browser, rather than a separate doc site.

## Base URL

The ZenGRC web app for a given organization lives at:

```
https://<tenant>.zengrc.com
```

Based on the tenant-specific doc mirrors observed, the API for that same organization is
hypothesized to live at:

```
https://<tenant>.api.zengrc.com        # US-hosted tenants
https://<tenant>.api-eu.zengrc.com     # EU-hosted tenants
```

**This pattern is inferred from two examples and is not independently confirmed.**
Verify it against your own tenant with a real request before relying on it (see
`docs/setup.md`).

All resource paths appear to be versioned under `/api/v2/`, e.g.:

```
GET https://<tenant>.api.zengrc.com/api/v2/programs
```

## Authentication

ZenGRC's API uses API keys rather than OAuth:

- API keys are generated inside the ZenGRC web app, and only by admin users.
- Path: log into `https://<tenant>.zengrc.com` → **Settings** (left nav) → **Developers**
  section → generate a key. This produces a `key_id` and `key_secret` pair.
- A generated key inherits the full permissions of the user who created it — anything
  that user can do in the UI, the key can do via the API, including write operations.
  Actions performed via the key are attributed back to that user in ZenGRC's event/audit
  log.
- To authenticate a request, build an `Authorization` header as HTTP Basic auth:
  1. Concatenate `key_id:key_secret`.
  2. Base64-encode the result.
  3. Send `Authorization: Basic <encoded string>` on every request.

Example (PowerShell, conceptually):

```powershell
$pair = "$keyId`:$keySecret"
$bytes = [System.Text.Encoding]::UTF8.GetBytes($pair)
$b64 = [Convert]::ToBase64String($bytes)
$headers = @{ Authorization = "Basic $b64" }
Invoke-RestMethod -Uri "https://<tenant>.api.zengrc.com/api/v2/programs" -Headers $headers
```

## Entities observed (via changelog snippets — likely incomplete)

The following object types appear to have read/write REST endpoints, based on changelog
entries surfaced in search results. This list should be treated as a floor, not a
ceiling — the real spec will have the authoritative list:

- Audits
- Clauses
- Contracts
- Controls
- DataAssets
- Deviations
- Facilities
- Issues
- Markets
- Objectives
- OrgGroups
- People
- Policies
- Processes
- Products
- Programs
- Risks
- Sections
- Standards
- Systems
- Tasks
- Threats
- Vulnerabilities

Each entity generally supports the standard CRUD verbs (GET / POST / PUT / DELETE), plus
a consistent set of sub-resources per entity:

- `Links` — relationships/mappings to other objects
- `Files`
- `Attachments`
- `Comments`

Risk objects specifically appear to expose a `risk_score_values` field that's writable.
Several entities' `GET` responses appear to include mapped related objects (e.g. a Risk's
response body including its mapped Audits, Controls, Deviations, Objectives, OrgGroups,
Products, Programs, and Tasks) — useful context for the `transform` step, since it means
some relationship data may not require a separate request.

## Custom attributes

ZenGRC supports org-defined custom attributes per object type, configured by end users
in the app rather than fixed in the schema — so they can't be fully documented ahead of
time. To discover what custom attributes exist for a given object type at runtime:

```
GET /api/v2/<object_type>/custom_attributes
```

e.g. `GET /api/v2/programs/custom_attributes`.

This matters directly for the "derive → load back" half of this project: if the plan is
to write computed values back into ZenGRC, the natural place to put them is a custom
attribute, and this endpoint is how the toolkit should discover (or verify the existence
of) the target attribute before writing to it, rather than assuming its ID.

## Open questions for Phase 2

- What does pagination look like on list endpoints (page/limit params? cursor-based?
  response envelope with a total count?).
- What's the rate limit, if any, and how are 429s signaled?
- What does the error response body look like (status codes, error schema)?
- Is there a bulk/batch write endpoint, or is it strictly one object per request?
- Are webhooks available (for reacting to changes instead of polling)?

All of these should fall out of the real OpenAPI spec once it's pulled — see
`scripts/fetch_openapi_spec.py`.
