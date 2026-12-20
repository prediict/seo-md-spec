---
spec: "0.1"
id: yoga-prenatal-internal-links
title: Link the prenatal yoga page from the three pages that already rank for pregnancy queries
site: https://www.studio-lotus.example
cms: wix
language: en
action: internal-links
scope: section
priority: P2
effort: minutes
target:
  status: existing
  url: https://www.studio-lotus.example/prenatal-yoga
evidence:
  source: [search-console, crawl]
  period: 2026-09-01/2026-11-30
  queries:
    - query: prenatal yoga near me
      clicks: 3
      impressions: 1210
      position: 14.6
  note: The crawl found no internal link to the prenatal yoga page other than the footer menu.
created: 2026-12-19
---

## Why

The prenatal yoga page sits on page two for its main query, with 1,210 impressions and 3 clicks over three months. The crawl shows it receives no contextual internal link: only the footer points to it. Three blog posts about pregnancy already rank on page one and earn clicks. Linking from them, with anchors that describe the class, passes relevance to the page that should rank.

## Changes

| Element | Current | New |
|---|---|---|
| Contextual links to /prenatal-yoga | 0 | 3, listed in Internal links |

## Internal links

| From | Anchor | To |
|---|---|---|
| https://www.studio-lotus.example/post/exercise-during-pregnancy | prenatal yoga classes in our studio | https://www.studio-lotus.example/prenatal-yoga |
| https://www.studio-lotus.example/post/back-pain-third-trimester | gentle prenatal yoga sessions | https://www.studio-lotus.example/prenatal-yoga |
| https://www.studio-lotus.example/post/breathing-for-labour | prenatal yoga course | https://www.studio-lotus.example/prenatal-yoga |

## Steps

1. In the Wix dashboard, open Blog, then Posts, and open the first post in the table.
2. Select the anchor text in the paragraph where the topic comes up, click the link icon, choose Page, then Prenatal Yoga.
3. Publish the post. Repeat for the two other posts.

## Acceptance

- [ ] Each of the three posts contains a link to https://www.studio-lotus.example/prenatal-yoga with the anchor from the table, in the body text and not in a widget.
- [ ] The three links are plain `<a href>` links in the published HTML (no JavaScript navigation).
- [ ] After 28 days, compare the position of prenatal yoga near me in Search Console with 14.6.

## Rollback

Remove the three links from the posts and publish again.
