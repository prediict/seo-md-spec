<p align="center">
<img src="https://github.com/prediict.png" width="72" alt="Prediict">
</p>

<h1 align="center">seo-md-spec</h1>

<p align="center">
An open format for SEO action briefs: one Markdown file, one change, ready for a person or an AI agent to execute and check.
</p>

<p align="center">
<a href="SPEC.md"><b>Read the spec</b></a> ·
<a href="README.fr.md">Français</a> ·
<a href="examples/">Examples</a> ·
<a href="schema/brief.schema.json">JSON schema</a> ·
<a href="AGENTS.md">Use with an agent</a>
</p>

---

SEO audits end in PDFs that nobody executes. AI agents can now edit a WordPress page or a Shopify theme, but they need instructions precise enough to follow without guessing, and a way to tell whether they got it right.

A brief in this format says which page, which field, which value to paste, why (the Search Console numbers behind it), how to do it in the site's CMS, how to check it on the live page and how to undo it. It refuses the two classic mistakes of generated SEO advice: pointing at a URL that does not exist, and recommending a redirect or a noindex without proof that the page is gone.

```markdown
---
spec: "0.1"
id: debouchage-laval-metas
site: https://www.plomberie-riviere.example
cms: wordpress
action: metadata
target:
  status: existing
  url: https://www.plomberie-riviere.example/services/debouchage-laval/
evidence:
  source: [search-console]
  period: 2026-09-01/2026-11-30
# ...other fields: title, language, scope, priority, created
---

## Why
## Changes      | Element | Current | New |
## Steps        1. 2. 3.
## Acceptance   - [ ] checks on the live page
## Rollback
```

Full example: [examples/wordpress-metadata.fr.md](examples/wordpress-metadata.fr.md).

## What is in this repository

| Path | What it is |
|---|---|
| [SPEC.md](SPEC.md) | The format: front matter fields, actions, body sections, rules for agents. |
| [schema/brief.schema.json](schema/brief.schema.json) | JSON Schema (draft 2020-12) for the front matter. |
| [seomd/](seomd/) | `seomd`, a validator in Python with no dependencies. It checks the front matter, the sections, title and description lengths, JSON-LD syntax, internal link targets and the proof required for destructive actions. |
| [examples/](examples/) | Six briefs in French and English for WordPress, Shopify, Webflow, Wix and Squarespace, on fictional sites. All pass the validator. |
| [TEMPLATE.md](TEMPLATE.md) | A blank brief to copy. |
| [AGENTS.md](AGENTS.md) | Instructions to give an AI agent that executes briefs. |

## Validate a brief

```bash
pip install git+https://github.com/prediict/seo-md-spec
seomd examples/
seomd my-brief.md --json
```

```
ok   examples/wordpress-redirect.fr.md  (0 errors, 0 warnings)
FAIL drafts/redirect-old-page.md  (1 error, 0 warnings)
     error   destructive.proof      a redirect is only allowed from a URL answering 404 or 410 (got 200)
```

As a pre-commit hook:

```yaml
- repo: https://github.com/prediict/seo-md-spec
  rev: v0.1.0
  hooks:
    - id: seomd
```

## What the format enforces

| Rule | Why |
|---|---|
| The target is a URL on the site, or a page to create with its parent and slug. | Generated advice often points at URLs that were never checked. |
| Every value to paste is written in full in the `Changes` table. | The executor should never have to invent wording. |
| The evidence and its period are in the front matter. | A reviewer can refuse a brief without opening another tool. |
| A redirect needs a recorded 404 or 410 and the date it was checked. A noindex needs a recorded status. | A page that still earns clicks must not be redirected because its name looks like another one. |
| Acceptance checks must be observable on the live page. | "Looks better" cannot be verified. |
| One action, one target per brief. | Small briefs can be reviewed, scheduled and rolled back one by one. |

## Who writes these briefs

The format comes from the action briefs that [Prediict](https://prediict.ai/en/) writes from 100% of a site's Search Console data: one target page, values ready to paste, steps for the site's CMS. The analyses and prompts that decide what to change stay inside Prediict; this repository publishes the shape of the output so that any tool can produce it and any agent or person can check it.

You can write briefs by hand, generate them with your own scripts or ask an LLM to fill [TEMPLATE.md](TEMPLATE.md). The validator does not care where they come from.

## Status

Version 0.1. Fields may still be added before 1.0; nothing will be renamed without a major version. Proposals and real-world briefs that the validator gets wrong are welcome in [issues](https://github.com/prediict/seo-md-spec/issues).

## License

The specification, schema and examples are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The validator code is under the MIT license. See [LICENSE](LICENSE).

Related work by the same team: [leak-atlas](https://github.com/blackcat-seo/leak-atlas) and [seo-humanizer](https://github.com/blackcat-seo/seo-humanizer) at [BlackCat SEO](https://github.com/blackcat-seo).
