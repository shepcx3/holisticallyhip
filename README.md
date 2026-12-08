# Holistically Hip: website redesign prototype

A static design prototype for the [Holistically Hip](https://holisticallyhip.ca/) website redesign. The shop is at 233 Princess Street in Kingston, Ontario. The look follows SKIMS: full-bleed photography, a quiet off-white canvas, small tracked uppercase type, underlined text links and square-cornered buttons. The logo's forest green is the only accent colour.

The live site runs on Shopify. This prototype is for getting the design approved first; once it is, it gets converted into a Shopify theme.

## Run it

Open `index.html` in a browser. There is no build step and no dependencies. Fonts load from Google Fonts (Jost for headings, Hanken Grotesk for body text).

## Pages

| File | Page |
| --- | --- |
| `index.html` | Home |
| `shop.html` | Shop landing (all categories) |
| `collection.html#<handle>` | Collection template: `health`, `wellness`, `home`, `snacks`, `supplements`, `sale` |
| `product.html#<handle>` | Product template |
| `about.html` | About Us |
| `journal.html` | Blog & Recipes |
| `services.html` | Services & Events |
| `visit.html` | Visit, hours, delivery, contact |

## Structure

- `assets/css/styles.css`: design tokens (colour, type, spacing) and all components.
- `assets/js/site.js`: renders the shared announcement bar, header, mega menu, mobile menu, cart drawer, search panel, newsletter and footer. It also holds the store info (`STORE`), the collections (`COLLECTIONS`) and a few sample products (`PRODUCTS`).
- `assets/img/`: the client's photos and a transparent logo and wordmark traced from their logo.
- `assets/video/`: the home page hero video, web-compressed from the 4K source. Large or high-density screens get a 2560px version, other desktops 1920px, and phones a 1080×1350 (4:5) crop. Each has an MP4 and a smaller WebM, plus a still that shows while the video loads and for visitors with reduced motion or data saver on.
- `media-source/`: the original uploaded footage and stills, kept for re-editing. The site doesn't use these files.

## Moving to Shopify

The Shopify theme is in [`shopify-theme/`](shopify-theme/README.md). It uses the same design and reads the store's real products, so nothing needs re-adding. Its README covers installing it as an unpublished preview and the set-up steps in Shopify admin.

| Prototype | Shopify |
| --- | --- |
| `STORE` | Theme settings |
| `NAV` and `COLLECTIONS` | The main menu and collections |
| `PRODUCTS` | The live catalogue (1,004 products) |
| Header, footer and drawers | Theme sections |

The cart, search, accounts and newsletter sign-up are visual only in the prototype.

## To confirm with the client

- Store hours. The current site lists two different schedules.
- Free-shipping threshold, local delivery area and the return policy.
- The About copy, which is a draft written from public information.
- Services, events and blog posts. Those sections use placeholders.
- More photography. Snacks, Supplements and Sale have no category images yet.

## Matching product pictures

`tools/match_images.py` lines up a folder of downloaded product pictures with the store's products. It writes a spreadsheet with each product's title, product link, picture link and matching file, plus lists of products with no picture and pictures with no product. Run it with `--help` for usage.
