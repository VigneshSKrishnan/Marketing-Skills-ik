# Templates

## Plan

```
# Plan: <post title or topic>

**Post:** <path or URL> · **Mode:** guide | listicle · **Scale:** light update | section update | rewrite. <one-line reason>

## Target keyword
| Keyword | Volume | KD | Intent | Why |
|---|---|---|---|---|
<chosen keyword first, then 1–3 alternatives considered>
Cannibalisation: <other ImageKit posts on these queries, and what to do about them, or "none found">

## Title and meta
- Title: <…> (<n> chars)
- Meta title: <…> (<n> chars)
- Meta description: <…> (<n> chars)
- Blog-card description: <…>
- Slug: <keep current | new>

## What the data says
<3–6 points from Search Console and the SERP: what earns impressions, what decayed, what the top results do>

## Gaps to close
<gap table rows that fit this post>

## AEO/GEO
- Direct answer: <where and what>
- Questions answered in headings: <list>
- FAQ: <yes/no and why>

## Keep / change / cut
<sections that earn impressions and stay; what changes; what goes>

## Sources beyond ImageKit and vendors' own pages
<each proposed source and what it supports, or "none">

## CTA
<"Sign up for ImageKit's Agentic DAM" | "Try ImageKit for free">

## Length
<target word count and reason>

## Open questions
<numbered; will be asked one at a time>

Approve this plan, or tell me what to change?
```

## Outline

```
# Outline: <title>

H1: <title>
Intro: <what it says; where the keyword and answer land>

H2 <heading> [new | changed | kept]
  <one line on what it says>
  H3 <heading> [new | changed | kept]
...
H2 Final thoughts / Conclusion: <heading> [new | changed | kept]
  <wrap-up angle; ImageKit case; CTA>

Removed: <sections cut and why>
Locked tool list (listicles): <tool: inclusion reason, source page>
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
**Draft:** <path> (<word count> words, target <n>)
**Final check:** <verdict and the open items, separating expected-later items from real issues>
**Self-review fixes:** <list>
**Doubts to verify:** <list>
**Still to do before publishing:** <images, internal links, Markdoc conversion, screenshots>
```
