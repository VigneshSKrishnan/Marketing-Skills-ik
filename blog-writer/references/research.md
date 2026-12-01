# Research

Research happens before any plan. Start from data, not the old draft: the data often shows that an angle the old post leaned on isn't what earns its rankings.

Use whichever of these tools are connected. If one is missing, say which data you couldn't get and ask whether to continue.

| Data | Where |
|---|---|
| Search Console clicks, impressions, position, queries | Ahrefs GSC tools (`gsc-page-history`, `gsc-keywords`, `gsc-pages`, `gsc-keyword-history`), or an export from the editor |
| Keyword volume, difficulty, variants | Ahrefs Keywords Explorer (`keywords-explorer-overview`, `-matching-terms`, `-related-terms`) |
| Top 10 results (today + 2 earlier dates in the last 3 months), SERP features | Ahrefs `serp-overview` with `date`; read every page with a page-fetching tool or agent |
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

## 4. SERP (mandatory, no shortcuts)

### Identify the top 10 from Ahrefs over the last 3 months

The top 10 changes a lot from month to month, so one snapshot isn't enough.

1. Use Ahrefs (Keywords Explorer → SERP overview; via the API, `serp-overview` for the target keyword and country).
2. Pull the top 10 organic results for **today and at least two earlier dates in the last 3 months** (for example, about 30, 60 and 90 days ago, using the `date` parameter).
3. The set of pages to read is **every organic URL that appeared in the top 10 on any of those dates**. Ignore PAA boxes, sitelinks and video results as pages, but record the PAA questions.
4. Show the editor a table: date × position × URL, so they can see what ranked consistently and what came and went.

If Ahrefs isn't available, stop and tell the editor. Don't substitute a web search for the Ahrefs SERP list.

### Read every one of those pages in full

- **Every page in the set is read in full.** No page is judged from its title, meta description or a search snippet. Use a page-fetching tool or agent, and ask it for the headings (verbatim, in order), approximate word count, page type, whether there's an FAQ (and its questions), and what the page actually says on each topic.
- If a page can't be fetched (blocked, paywalled, login), say so in the table and mark its coverage "not read". Never fill it in from memory or a snippet.
- Landing pages and review sites (for example a product page or Gartner) are read too: they show what the SERP rewards, even if the post won't copy their format.

For each page, record format (guide, listicle, comparison, pricing page, landing page, review site), approximate length, the topics they cover, whether they have an FAQ, and whether they use a year in the title.

Also record:

- People Also Ask questions.
- The AI Overview: what it says, and which pages it cites.
- AI citations for the topic where you can check them, and whether ImageKit is cited.

Use competitors' pages **only to find gaps**: what topics readers expect. Never take their data, statistics, examples, framings, headings or structure. The post must be original.

## 5. Gap table

Build the gap table only from the pages read in full in section 4. Every cell is something a page actually says; if a page wasn't read, its column says "not read".

| Topic or question | Page 1 | Page 2 | … | PAA / AI Overview | Our post today | Fits this post? |
|---|---|---|---|---|---|---|

Only add a gap if it serves the reader's goal for this keyword. Side topics get a paragraph, not a section.

## 6. ImageKit facts

- For every ImageKit feature the post will mention, find the doc page that describes it, and note the exact scope (which plans, add-on or not, needs enabling, limits). Don't describe a feature more broadly than the docs do.
- Read the right product and tab: ImageKit has separate plans for media processing and for the DAM. Check which product a price belongs to.
- Keep the positioning statement from `positioning.md` to hand.

## Presenting research

Use the research template in `templates.md`: evidence check line first, then Search Console, keywords, SERP history, gap table, cannibalisation, ImageKit facts checked, and 3–6 lines on what the data means. End with "Build the outline?" and wait.

Before sending, go through every table row: if any cell rests on a title, snippet, summary or memory instead of a source read in this session, delete it or mark it "not read". No exceptions.
