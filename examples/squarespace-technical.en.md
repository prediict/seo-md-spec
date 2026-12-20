---
spec: "0.1"
id: villa-pages-canonical
title: Stop the villa pages from declaring the gallery page as their canonical
site: https://www.island-villas.example
cms: squarespace
language: en
action: technical
scope: section
priority: P1
effort: hours
target:
  status: existing
  url: https://www.island-villas.example/villas/villa-corossol
evidence:
  source: [crawl, search-console]
  period: 2026-10-01/2026-11-30
  note: The crawl found 18 villa pages whose canonical points to /villas. Search Console reports them as Alternate page with proper canonical tag, so none of them is indexed.
created: 2026-12-19
---

## Why

Each villa page carries a `rel="canonical"` link to the gallery page /villas instead of to itself. Google follows the hint: Search Console lists the 18 villa pages under Alternate page with proper canonical tag, and none of them appears in search for its villa name. The cause is a line of code injected in the page header of the Villas collection. Removing it lets each villa page declare itself again.

## Changes

| Element | Current | New |
|---|---|---|
| canonical on each villa page | https://www.island-villas.example/villas | The page's own URL (Squarespace default) |
| Code injection, Villas collection, page header | `<link rel="canonical" href="https://www.island-villas.example/villas">` | Empty |

## Steps

1. In Squarespace, open Pages, then the Villas collection, and click the gear icon.
2. Open Advanced, then Page Header Code Injection.
3. Delete the `link rel="canonical"` line and save. Leave any other code in place.
4. Open two villa pages in a private window and view the source.

## Acceptance

- [ ] The source of https://www.island-villas.example/villas/villa-corossol contains `<link rel="canonical" href="https://www.island-villas.example/villas/villa-corossol">`.
- [ ] A crawl of the 18 villa URLs finds every canonical self-referencing.
- [ ] Use URL Inspection in Search Console on two villa pages and request indexing.
- [ ] Within 30 days, the Alternate page with proper canonical tag report no longer lists the villa pages.

## Rollback

Paste the removed line back into Page Header Code Injection for the Villas collection and save.
