# onmonday.net

The On Monday website. Plain HTML, CSS and a little JavaScript, hosted on Cloudflare Workers from this repository.

## Folders

- `public/` is the live website. Cloudflare serves this folder (see `wrangler.jsonc`).
- `src/` holds the home page sections, the other pages, the articles and the shared header, footer, logo and icons that `public/` is built from.
- `build.py` rebuilds `public/` from `src/` (`python3 build.py`).

## Settings

- Booking link: `public/assets/js/site.js`, first line, `OM_BOOKING_URL` (currently the Calendly 30-minute call).
- Email, LinkedIn and Upwork links are in the footer and on the About page.

## To add later

- Client quotes, once Duralock, Systematics Solutions and Artisan Kraft send them: add them back on the home page and the Case studies page.
- Read and approve the articles in `src/articles/`.

## Photos, video and font

- Mike's photo is `public/assets/img/mike-basa.webp` (and `mike-basa-2x.webp`).
- Production-floor photos are from Unsplash (free licence, no credit required). Replace them with your own when you have them: `public/assets/img/`, same file names.
- The order animation is `public/assets/video/order-flow.mp4`, with a voiceover. It plays only when a visitor presses play.
- Geist font by Vercel, SIL Open Font License, included in `public/assets/fonts/`.
