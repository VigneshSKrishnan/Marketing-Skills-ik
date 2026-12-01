# Research

Research happens before any plan. Start from data, not the old draft: the data often shows that an angle the old post leaned on isn't what earns its rankings.

Use whichever of these tools are connected. If one is missing, say which data you couldn't get and ask whether to continue.

| Data | Where |
|---|---|
| Search Console clicks, impressions, position, queries | Ahrefs GSC tools (`gsc-page-history`, `gsc-keywords`, `gsc-pages`, `gsc-keyword-history`), or an export from the editor |
| Keyword volume, difficulty, variants | Ahrefs Keywords Explorer (`keywords-explorer-overview`, `-matching-terms`, `-related-terms`) |
| Top 10 results, SERP features | Ahrefs `serp-overview`, and a live web search |
| AI Overview, AI citations | Live search, Ahrefs Brand Radar where available |
| Other ImageKit posts on the same queries | Ahrefs `gsc-keywords` filtered by query, the blog clone (`src/content/blog/`), `keywords.csv` |
| ImageKit facts | ImageKit docs search, imagekit.io product and pricing pages, `positioning.md` |
| Competitor prices and features (listicles) | Each vendor's own pricing and product pages, rendered in a browser if the tabs load with JavaScript |

Call Ahrefs `doc` before using an Ahrefs tool for the first time.

## 1. The existing post (refresh)

- Read the whole post. Note its title, meta, headings, word count, the claims it makes about ImageKit, its links, images and embeds.
- Flag outdated facts, product names, prices, screenshots, infographics and banners, and anything that shows features ImageKit's docs don't support.

## 2. Search Console

- Page performance over at least 12 months: clicks, impressions, CTR, average position. Note when it rose or decayed.
- The queries the page ranks for, with impressions and position. Group them by theme.
- Map query groups to the sections that answer them. **Sections that earn impressions are kept** unless the editor agrees otherwise.
- Questions in the queries ("how much does…", "what is…") are candidates for headings.

## 3. Keyword choice

- Choose the target from Search Console impressions and the current top results, not from the post's old target.
- For each candidate: volume, difficulty, intent, and how clearly the term means our topic.
- If the generic keyword attracts the wrong audience, propose a business-fit variant (for example "X for marketing teams").
- If `keywords.csv` already assigns a keyword to this URL, start from it and explain any change.
- **Cannibalisation:** check whether another ImageKit post targets or ranks for the same queries (`keywords.csv`, Search Console by query, a search of the blog repo). If one does, don't target the same keyword. Pick another, or recommend merging, and say which post wins.
- Don't propose links to posts in `killed-posts.txt`.

## 4. SERP

For the top 10 organic results, record format (guide, listicle, comparison, pricing page, tool page), approximate length, the topics they cover, whether they have an FAQ, and whether they use a year in the title.

Also record:

- People Also Ask questions.
- The AI Overview: what it says, and which pages it cites.
- AI citations for the topic where you can check them, and whether ImageKit is cited.

Use competitors' pages **only to find gaps**: what topics readers expect. Never take their data, statistics, examples, framings, headings or structure. The post must be original.

## 5. Gap table

**Read every page you put in the gap table in full** (headings, FAQ, and what it actually says on each topic). Never infer coverage from titles or search snippets. Check the SERP at two or three dates over the last three months as well as today, because the top 10 can change a lot; include pages that ranked consistently.

| Topic or question | Covered by (how many of top 10, PAA, AI Overview) | In our post? | Fits this post? |
|---|---|---|---|

Only add a gap if it serves the reader's goal for this keyword. Side topics get a paragraph, not a section.

## 6. ImageKit facts

- For every ImageKit feature the post will mention, find the doc page that describes it, and note the exact scope (which plans, add-on or not, needs enabling, limits). Don't describe a feature more broadly than the docs do.
- Read the right product and tab: ImageKit has separate plans for media processing and for the DAM. Check which product a price belongs to.
- Keep the positioning statement from `positioning.md` to hand.

## Presenting research

Show tables first (Search Console queries, keyword candidates, SERP summary, gap table), then a short "What this means" list of 3–6 points. Keep conclusions for the plan.
