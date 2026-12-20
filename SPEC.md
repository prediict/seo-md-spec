# SEO Action Brief, version 0.1

An SEO action brief is one Markdown file that tells a person or an AI agent exactly what to change on one website, where, and how to check that it worked. It is written to be executed, not read once and filed.

The format has two parts: a YAML front matter that a program can check, and a Markdown body with fixed section names that a human can read and an agent can follow.

The key words MUST, MUST NOT, SHOULD and MAY are used as in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

## 1. Principles

A brief carries one action on one target. Two unrelated fixes are two briefs.

Every value a person would paste is written in full in the brief: the new title, the meta description, the heading plan, the JSON-LD block, the anchor text and the destination of each link. The executor never has to invent wording.

The target is a URL that exists on the site today, or a page marked as one to create with the place where it goes. A brief MUST NOT point at a URL that nobody checked.

The evidence comes before the change. A brief says which data triggered it (Search Console queries, a crawl finding, an HTTP status) so that a reviewer can refuse it.

Destructive actions need proof. A redirect, a removal or a noindex is only allowed when the brief records the HTTP status that justifies it, checked on a stated date.

## 2. File

A brief is a UTF-8 text file with the extension `.md`. The file name SHOULD be `<id>.md`.

The file starts with a front matter block between two lines that contain only `---`, followed by the body.

## 3. Front matter

The front matter is a YAML mapping. Its machine-readable definition is [schema/brief.schema.json](schema/brief.schema.json). The validator in this repository reads a small, safe subset of YAML (mappings, lists, quoted or plain scalars), which is enough for every field below.

| Field | Required | Type | Meaning |
|---|---|---|---|
| `spec` | yes | string | Version of this specification, `"0.1"`. |
| `id` | yes | string | Stable identifier, lowercase letters, digits and dashes. |
| `title` | yes | string | One line saying what the brief does. |
| `site` | yes | string | Origin of the site, for example `https://www.example.com`. |
| `cms` | yes | enum | `wordpress`, `shopify`, `wix`, `webflow`, `squarespace`, `umbraco`, `drupal`, `joomla`, `static` or `other`. |
| `cms_detail` | no | string | Theme, builder or SEO plugin when it changes the steps, for example `Yoast SEO` or `Elementor`. |
| `language` | yes | string | Language of the target page, BCP 47 (`fr-CA`, `en`). |
| `action` | yes | enum | See section 3.1. |
| `scope` | yes | enum | `element` (one field of one page), `page`, `section` (a group of pages) or `site`. |
| `priority` | yes | enum | `P1` (do this week), `P2` (this month), `P3` (when time allows). |
| `target` | yes | mapping | See section 3.2. |
| `evidence` | yes | mapping | See section 3.3. |
| `effort` | no | enum | `minutes`, `hours` or `days`. |
| `depends_on` | no | list | Ids of briefs that must be done first. |
| `created` | yes | date | `YYYY-MM-DD`. |
| `author` | no | string | Person or tool that wrote the brief. |

### 3.1 Actions

| Value | What changes |
|---|---|
| `metadata` | Title tag, meta description, Open Graph fields. |
| `content-update` | Text, headings or media of an existing page. |
| `content-create` | A new page or article. |
| `internal-links` | Links added, changed or removed between pages of the same site. |
| `structured-data` | JSON-LD added or corrected. |
| `technical` | Canonical, hreflang, robots directives, sitemap, performance, markup errors. |
| `redirect` | A 301 or 308 from a URL that no longer answers. |
| `deindex` | A noindex or a removal. |

`redirect` and `deindex` are destructive. Section 3.3 says what they need.

### 3.2 Target

| Field | Required | Meaning |
|---|---|---|
| `status` | yes | `existing` or `to-create`. |
| `url` | if `existing` | Absolute URL on `site`. It MUST have been seen on the site (inventory, sitemap, crawl or Search Console). |
| `parent_url` | if `to-create` | Existing page the new page hangs under, or the listing that will link to it. |
| `slug` | if `to-create` | Proposed path, starting with `/`. |
| `template` | no | Page type or template the new page reuses, by its name in the CMS. |

### 3.3 Evidence

| Field | Required | Meaning |
|---|---|---|
| `source` | yes | List drawn from `search-console`, `crawl`, `http-check`, `analytics`, `serp`, `manual`. |
| `period` | if `search-console` or `analytics` | `YYYY-MM-DD/YYYY-MM-DD`. |
| `queries` | no | List of mappings `{query, clicks, impressions, position}` for the target URL. |
| `http_status` | if `redirect` or `deindex` | Status code returned by the URL. |
| `checked_on` | if `http_status` | Date the status was checked. |
| `note` | no | One or two sentences a reviewer needs. |

A `redirect` brief MUST have `http_status` equal to 404 or 410. A `deindex` brief MUST have `http_status` and SHOULD have `search-console` evidence showing the URL earns no clicks over the period.

## 4. Body

The body uses level-two headings with the exact names below, in this order. Sections marked optional may be left out. Any other level-two heading is allowed after `Rollback`.

### `## Why`

Required. Two to six sentences that link the evidence to the change. Numbers come from the front matter or from a table in this section.

### `## Changes`

Required. A Markdown table with the columns `Element`, `Current` and `New`. One row per field that changes. `New` holds the exact value to paste. Use `-` in `Current` when the element does not exist yet.

These limits apply when the element appears in the table:

| Element | Rule |
|---|---|
| `title` | 70 characters or fewer, SHOULD be 60 or fewer. |
| `meta description` | 70 to 160 characters. |
| `h1` | Exactly one row, never empty. |
| `url` / `slug` | Lowercase, no spaces, starts with `/`. |

Longer values (an article body, a full heading plan) go in a fenced block under a level-three heading inside this section and the table cell points to it.

### `## Structured data`

Optional. One fenced code block with the language `json`, holding a JSON-LD object or a `@graph`. It MUST parse as JSON and MUST have `@context`.

### `## Internal links`

Optional. A table with the columns `From`, `Anchor` and `To`. `From` and `To` are absolute URLs on `site` or the `slug` of the page this brief creates.

### `## Steps`

Required. A numbered list the executor follows in the CMS named in `cms`, using the names of its menus and fields. When a step depends on a plugin or a theme, the brief says which one.

### `## Acceptance`

Required. A task list (`- [ ]`) of checks that a person or a script can verify after publishing: the live title, the status code, the rich result test, the link present in the HTML. Each item is observable; "looks better" is not.

### `## Rollback`

Required for every action except `content-create`. How to undo the change, with the previous values when they are not already in the `Changes` table.

## 5. Agents

An AI agent that executes a brief:

1. MUST stop if the front matter fails validation.
2. MUST open the target URL first and compare the live values with the `Current` column; if they differ, it reports the difference and does not overwrite.
3. MUST NOT change anything that is not in `Changes`, `Structured data` or `Internal links`.
4. MUST NOT execute a `redirect` or a `deindex` without a human confirmation, even when the evidence is valid.
5. SHOULD report each `Acceptance` item as passed or failed, with what it observed.

## 6. Versioning

The `spec` field carries the version. A minor version adds optional fields or actions. A major version may rename or remove fields. Validators MUST reject a version they do not know.
