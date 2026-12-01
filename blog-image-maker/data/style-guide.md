# ImageKit blog image house style

Distilled from the team's reference images in `/Graphics/IK Blogs/DAM GUIDE` and the website landing-page graphics. Open the references when unsure:

| Reference | Layout it shows |
|---|---|
| [DAM_features.png](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/DAM%20GUIDE/DAM_features.png) | Hub |
| [DAM benefits.png](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/DAM%20GUIDE/DAM%20benefits.png) | Hub with numbered feature cards |
| [Delivery_DAM_Guide.png](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/DAM%20GUIDE/Delivery_DAM_Guide.png) | Hub as a numbered process |
| [Version_control_DAM_Guide.png](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/DAM%20GUIDE/Version_control_DAM_Guide.png) | Hub with mini UI inside cards |
| [Metadata in DAM.png](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/DAM%20GUIDE/Metadata%20in%20DAM.png) | Product annotation |
| [AI in DAM.png](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/DAM%20GUIDE/AI%20in%20DAM.png) | Product annotation inside product UI, with title |
| [DAM pricing.png](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/DAM%20GUIDE/DAM%20pricing.png) | Person + concept cards |
| [DAM comparison.png](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/DAM%20GUIDE/DAM%20comparison.png) | Person + concept cards (comparison) |
| [DAM implementation.png](https://ik.imagekit.io/ikmedia/Graphics/IK%20Blogs/DAM%20GUIDE/DAM%20implementation.png) | Roadmap |
| [Metadata LP](https://ik.imagekit.io/ikmedia/Graphics/New%20website%20LP%20images/Organization%20and%20search/1%20Ask%20questions,%20get%20structured%20metadata%20and%20tags.jpg?tr=w-1250) | Browser window + photo + cards (AI) |
| [RBAC LP](https://ik.imagekit.io/ikmedia/Graphics/New%20website%20LP%20images/Governance%20in%20DAM/6%20Role-based%20access%20control.png?tr=w-1250) | Browser window + photo + dialog |
| [Visual search LP](https://ik.imagekit.io/ikmedia/Graphics/New%20website%20LP%20images/AI%20Agent/visual%20search.jpg?tr=w-1250) | Browser window + chat panel |

## The look, in one paragraph

A calm, airy canvas in the **ImageKit blue theme** (light blue `#E1EAFF` background, white cards, Azure accents) with **real e-commerce photography** (products on clean backgrounds, or a model cut out of their background) at the centre, and **floating white UI cards** around it that carry the explanation. Cards have soft shadows, 20–28px rounded corners, a coloured **icon tile** on the left, a **Poppins SemiBold title** and one short line of grey description. Thin **Azure connector lines** with small dots link each card to the part of the photo or UI it explains. Lots of white space. Small decorative touches only: a faint dot grid, a soft blurred circle behind the subject.

## Ingredients

- **Photo**: real e-commerce photography only: fashion, footwear, eyewear, bags, jewellery, beauty, home decor, furniture. Products on a plain studio background, or a person (thinking, looking at cards) cut out with a transparent background. Never illustrations, abstract art or 3D renders.
- **Feature card**: white, radius 22px, shadow `0 12px 40px rgba(11,27,54,.10)`, padding 26–32px. Icon tile 64px, radius 16px, Azure fill with a white line icon (or another palette color when it carries meaning). Title: Poppins 600, 30px, Space. Description: 22–24px, Space 75, max two lines. Optional number prefix ("1. Faster Search").
- **Attribute card** (product annotation): label in grey (Space 75, 26px) above a large value (Poppins 500–600, 40px, Space), soft-tint icon tile on the left, optional small badge ("99% Confidence", "Verified") in a light-tint pill.
- **Mini UI inside cards**: a search field, a row of thumbnails, a version list, a comment, a price with "/month", a sparkline. Keep it legible; no more than 3–4 rows.
- **Product UI mock** (hub layout): a simplified ImageKit DAM window: `imagekit.io` wordmark in Azure top-left, sidebar (Home, Assets, Collections, Tags, Analytics, Trash), a search field, an Azure "+ New Asset" button, an asset grid of product thumbnails with small green check badges, a tag row. Stylized, not a pixel copy.
- **Browser window**: white, radius 32px, three pastel dots top-left (`#F38BA8`, `#F9E27D`, `#7FE0A0`).
- **Connectors**: 3px Azure lines with right-angle bends and rounded corners, ending in a 12px Azure dot (white ring) on the subject. AI images may use the AI gradient.
- **Badges**: small pills: light tint background, full-strength text (e.g. green "Approved", blue "Auto-generated").
- **Titles**: optional. When used: Poppins 700, 64px, centred at the top, key words in Azure, optional grey subtitle. Most in-article images have no title because the blog caption sits under the image.

## Layouts

| Layout | Use when the text… | Template |
|---|---|---|
| **Hub** | lists features, benefits or capabilities of a product or approach; or a 4–6 step process around one system | `templates/hub.html` |
| **Product annotation** | explains attributes, metadata, tags, AI detection, or anything "about" one asset | `templates/product-annotation.html` |
| **Person + concept cards** | explains a decision, options, pricing components, "X vs Y vs Z", or questions a buyer asks | `templates/person-cards.html` |
| **Roadmap** | describes ordered steps or phases (4–8) | `templates/roadmap.html` |
| **Comparison** | contrasts two things: before/after, manual vs automated, format A vs format B | `templates/comparison.html` |

Pick the layout from what the paragraph explains, not from what looks nice. Keep one idea per image.

## Composition rules

1. Canvas 1600 × 900 (16:9). Use 1600 × 1200 only when the content truly needs height.
2. The photo or product UI is the focal point and sits near the centre; cards never cover the main product.
3. 3–6 cards per image. Equal spacing, aligned to an invisible grid, 48px minimum outer margin.
4. Text in cards is short: title of 1–4 words, description of up to ~10 words, values of 1–3 words.
5. Every label, number and value comes from the blog post. Placeholder data (file names, emails, SKUs) must be clearly fictional (`mary@brand.com`, `IK-WJ-1048`).
6. Keep the blue theme on every image of a post (same light-blue background); vary the product category instead.
