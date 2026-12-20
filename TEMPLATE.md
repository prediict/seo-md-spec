---
spec: "0.1"
id: short-id-of-the-brief
title: One line saying what this brief changes
site: https://www.example.com
cms: wordpress
language: en
action: metadata
scope: element
priority: P2
target:
  status: existing
  url: https://www.example.com/page/
evidence:
  source: [search-console]
  period: 2026-09-01/2026-11-30
  queries:
    - query: main query of the page
      clicks: 0
      impressions: 0
      position: 1.0
created: 2026-12-19
---

## Why

Link the evidence to the change in a few sentences, with the numbers that matter.

## Changes

| Element | Current | New |
|---|---|---|
| title | Current title | New title, ready to paste |
| meta description | Current description | New description, ready to paste, written for the searcher, between 70 and 160 characters long. |

## Steps

1. Where to go in the CMS, by the names of its menus and fields.
2. What to paste where.
3. How to publish and clear the cache.

## Acceptance

- [ ] Something a person or a script can observe on the live page.

## Rollback

How to put the previous values back.
