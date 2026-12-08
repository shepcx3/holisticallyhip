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
| `collection.html#<handle>` | Collection template: `all`, `health`, `wellness`, `home`, `snacks`, `supplements`, `sale`. `#q=<words>` shows search results |
| `product.html#<handle>` | Product template |
| `about.html` | About Us |
| `journal.html` | Blog & Recipes |
| `services.html` | Services & Events |
| `visit.html` | Visit, hours, delivery, contact |

## Structure

- `assets/css/styles.css`: design tokens (colour, type, spacing) and all components.
- `assets/js/site.js`: renders the shared announcement bar, header, mega menu, mobile menu, cart drawer, search panel, newsletter and footer. It also holds the store info (`STORE`) and the collections (`COLLECTIONS`), and builds the product cards, collection pages, search and product pages from the product list.
- `data/products.csv`: the store's products, one row each: title, product link, picture link.
- `assets/data/products.js`: the product list the pages load, generated from the CSV by `tools/build_products.py`.
- `assets/img/`: the client's photos and a transparent logo and wordmark traced from their logo.
- `assets/video/`: the home page hero video, web-compressed from the 4K source. Large or high-density screens get a 2560px version, other desktops 1920px, and phones a 1080×1350 (4:5) crop. Each has an MP4 and a smaller WebM, plus a still that shows while the video loads and for visitors with reduced motion or data saver on.
- `media-source/`: the original uploaded footage and stills, kept for re-editing. The site doesn't use these files.

## Moving to Shopify

The Shopify theme is in [`shopify-theme/`](shopify-theme/README.md). It uses the same design and reads the store's real products, so nothing needs re-adding. Its README covers installing it as an unpublished preview and the set-up steps in Shopify admin.

| Prototype | Shopify |
| --- | --- |
| `STORE` | Theme settings |
| `NAV` and `COLLECTIONS` | The main menu and collections |
| `assets/data/products.js` | The live catalogue |
| Header, footer and drawers | Theme sections |

The cart, accounts and newsletter sign-up are visual only in the prototype. Search works on product names and brands.

## Products

The prototype shows the store's real products (708) with their pictures. To update them, edit `data/products.csv` and run:

```
python3 tools/build_products.py
```

- **Pictures** load from the store's Shopify image server, resized to fit. If one fails to load, the page tries a local copy at `assets/products/<product-handle>.<ext>` and then shows the leaf placeholder. To work offline, copy the downloaded pictures folder to `assets/products/`.
- **Brand** is read from the start of each title.
- **Categories** are a best guess from the brand and the words in the title, because the list has no category column. The Shopify theme uses the store's real collections instead.
- **Prices** aren't in the list, so cards show none and Sale is empty. Add a `Price`, `Compare At Price`, `Brand` or `Collections` column to the CSV and the build script picks it up.

## To confirm with the client

- Store hours. The current site lists two different schedules.
- Free-shipping threshold, local delivery area and the return policy.
- The About copy, which is a draft written from public information.
- Services, events and blog posts. Those sections use placeholders.
- More photography. The Home, Snacks and Supplements tiles and three blog posts use stand-in photos (below). Sale is a plain green tile.

## Stand-in photos

These fill spots that had no photo, so the site looks finished. Swap them for the shop's own photos when there are some. The same files are bundled in `shopify-theme/assets/`, where the theme uses them only until a collection or blog post has its own image.

| File | Used for | Source |
| --- | --- | --- |
| `assets/img/journal-salad.jpg` | Salad recipe post | Frame from the client's footage (`media-source/`), brightened |
| `assets/img/journal-smoothie.jpg` | Smoothie recipe post | Frame from the client's footage, brightened |
| `assets/img/tile-snacks.jpg` | Snacks tile | Frame from the client's footage, brightened |
| `assets/img/journal-herbs.jpg` | Herbal tea guide post | Unsplash, photo `1563822249366-3efb23b8e0c9` |
| `assets/img/tile-supplements.jpg` | Supplements tile | Unsplash, photo `1608571423902-eed4a5ad8108` |
| `assets/img/tile-home.jpg` | Home tile | Unsplash, photo `1603905179139-db12ab535ca9` |

Unsplash photos are free to use under the Unsplash licence. The three blog posts they sit on are sample posts, written to match the photos.

## Matching product pictures

`tools/match_images.py` lines up a folder of downloaded product pictures with the store's products. It writes a spreadsheet with each product's title, product link, picture link and matching file, plus lists of products with no picture and pictures with no product. Run it with `--help` for usage.
