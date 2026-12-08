# Holistically Hip Shopify theme

This is the prototype's design rebuilt as an Online Store 2.0 theme. It reads the store's real products, collections, menus, blog and pages, so all 1,004 products show up without re-adding them.

## What comes from where

| On the site | Comes from (Shopify admin) |
| --- | --- |
| Products, prices, photos, variants, stock | Products |
| Health, Wellness, Home, Snacks, Supplements, Sale | Collections, linked as sub-items of **Shop** in the main menu |
| Header and mobile menu | Online Store → Navigation → Main menu |
| Footer link columns | The Main menu (Shop column), the Footer menu, and an optional third menu |
| Collection filters (availability, price, brand…) | The free **Search & Discovery** app |
| About, Services & Events, Visit pages | Online Store → Pages, with the matching template (below) |
| Blog & Recipes | Online Store → Blog posts |
| Address, hours, phone, free-shipping amount | Theme editor → Theme settings → Store info |
| Ingredients and How to use tabs | Product metafields `custom.ingredients` and `custom.directions` (optional) |

## Install for preview (doesn't touch the live site)

You need Shopify collaborator access to the store, or a development store with the products imported from a CSV export.

1. Install [Shopify CLI](https://shopify.dev/docs/api/shopify-cli).
2. From this folder, run:

   ```
   shopify theme push --unpublished --store your-store.myshopify.com
   ```

   This uploads it as a new, unpublished theme. Customers keep seeing the current one.
3. In Shopify admin → Online Store → Themes, choose **Preview** or **Customize** on the new theme.

To edit with live reload while working: `shopify theme dev --store your-store.myshopify.com`.

## Set-up checklist in Shopify admin

1. **Main menu.** Make **Shop** a menu item with Health, Wellness, Home, Snacks, Supplements and Sale as its sub-items. They become the mega menu, the category links and the "Shop" tiles.
2. **Pages.** For each page, open it in Online Store → Pages and pick its template:
   - About Us → `page.about`
   - Services & Events → `page.services`
   - Visit (create it if it doesn't exist; handle `visit`) → `page.visit`
3. **Home page links** point to `/pages/about-us`, `/pages/visit` and `/pages/services-events`. Change them in the theme editor if the page handles differ.
4. **Blog.** The home page shows the blog with the handle `news` by default. Pick the right blog in the theme editor (Home → Blog posts).
5. **Filters.** Install Search & Discovery and choose the filters (for example Availability, Price, Brand, Product type).
6. **Theme settings → Store info.** Confirm the hours and the free-shipping amount. The amount only drives the progress bar in the bag; the real rule is set in Settings → Shipping and delivery.
7. **Customer accounts.** The theme uses Shopify's hosted customer accounts. If the store uses classic (legacy) accounts, account templates still need adding.

## Files

- `layout/theme.liquid`: page shell, fonts, the home page intro overlay.
- `sections/`: every block of the site. `main-*` sections are the page templates; the rest can be added, removed and reordered in the theme editor.
- `snippets/`: product card, price, cart lines, pagination and icons.
- `assets/theme.css`: the prototype's stylesheet plus theme-only styles at the end.
- `assets/theme.js`: menus, drawers, video hero, product form, AJAX cart, filters, recommendations.
- `assets/intro.js`: the sliding-leaf intro, shared with the prototype.
- `templates/*.json`: which sections each page type uses, with the prototype's copy as defaults.

The hero video, still images and logos are bundled in `assets/` so the theme looks right on first upload. Alex can swap the video in the theme editor (Home → Video hero); videos uploaded there are served by Shopify in several sizes.

## Checks

`shopify theme check` passes, apart from warnings about loading the fonts from Google Fonts rather than Shopify's CDN.
