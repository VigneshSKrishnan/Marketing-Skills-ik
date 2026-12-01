# Templates

## Research (gate 1)

Every table uses only sources read in this session. A page that wasn't read shows "not read", never an inferred value.

```
# Research: <post title or topic>

> **Evidence check:** SERP set = <N> pages (from Ahrefs: <date 1>, <date 2>, <date 3>). Read in full: <X>. Partly read: <Y> (<page: why>). Not read: <Z> (<page: why>). Every table below uses only pages read in full or partly read, and says which.

## Search Console
<page trend: months, clicks, impressions, avg position>

| Query | Impressions | Position | Page Google shows |
|---|---|---|---|

## Keywords (Ahrefs, <country>)
| Keyword | Vol. | Global | KD | Parent topic |
|---|---|---|---|---|

## SERP history (Ahrefs top 10)
| Page | Type | Ranked on (date: position) | Read? |
|---|---|---|---|
<✓ full | partly (why) | ✗ (why: 403, 503, paywall…)>

## Gap table
| Topic | Covered by (pages read) | Our post today | In new outline? |
|---|---|---|---|

## Cannibalisation
<other ImageKit posts on the same queries, positions, and what to do; or "none found">

## ImageKit facts checked
<fact → doc page>

## What the data means
<3–6 lines>

Build the outline?
```

## Outline with plan (gate 2)

Headings are the exact text that will appear in the post, in the blog's sentence case, each labelled with its level. They are not placeholders.

```
# Outline: <title>

## Plan
- Mode: guide | listicle (<why, from the SERP>)
- Scale: light update | section-level update | rewrite (<why>)
- Target keyword: <keyword> (<vol, global, KD, why>)
- Title: <…> (<n> chars)
- Meta title: <…> (<n> chars)
- Meta description: <…> (<n> chars)
- Slug: <keep | new>
- FAQ: yes | no (<how many of the pages read have one>)
- CTA: <"Sign up for ImageKit's Agentic DAM" | "Try ImageKit for free">
- Sources beyond ImageKit and vendor pages: <each, for approval, or "none">
- Word count: <target and why>

## Headings
H1: <exact title>
Intro (no heading): <what it says; where the answer and keyword land>

H2: <exact heading> [new | changed | kept]
  Covers: <one or two lines>. ImageKit claims: <doc page, or "none">
  H3: <exact heading> [new | changed | kept]
    Covers: <one line>
...
H2: <exact conclusion heading> [new | changed | kept]
  Covers: <wrap-up; ImageKit case; CTA>

## Removed
<section: why>

## Locked tool list (listicles only)
<tool: inclusion reason, pricing page read>

Approve the outline? And should I write the full draft, or one section at a time?
```

## Draft file (`drafts/<slug>.md`)

Front matter in the blog's format, then the body. Nothing else goes in this file.

```
---
title: "<title>"
description: "<blog-card / meta description>"
pubDate: "<original pubDate for a refresh>"
updatedDate: "<today, YYYY-MM-DD>"
author: "<existing author id>"
featuredImage: "<existing URL, or leave for the editor>"
tags: [<existing tags>]
meta_title: "<meta title>"
meta_description: "<meta description>"
---

<body>
```

These are the fields in the blog's schema (`src/content/config.ts`). `meta_title` and `meta_description` are optional and fall back to `title` and `description`; set them when they differ.

## Notes file (`drafts/<slug>.notes.md`)

```
# Notes: <slug>

Target URL: https://imagekit.io/blog/<slug>/
Target keyword: <keyword>

## Sources used
<claim → source URL>

## Doubts to verify in the product
<numbered>

## Before publishing
- Images (at least 3, placed next to the text they explain, descriptive alt text and file names)
- Internal links (at most 5)
- Convert to Markdoc: <callouts, tables, embeds to convert>
- Screenshots and featured image current
```

## Handover

```
**Draft:** <path>, sent in the chat (<word count> words, target <n>). Not pushed anywhere.
**Final check:** <verdict and the open items, separating expected-later items from real issues>
**Self-review fixes:** <list>
**Doubts to verify:** <list>
**Still to do before publishing:** <images, internal links, Markdoc conversion, screenshots>
```
