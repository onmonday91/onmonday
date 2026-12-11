# onmonday.net

The On Monday website. Plain HTML and CSS, hosted on Cloudflare Pages from this repository.

## Folders

- `public/` is the live website. Cloudflare publishes this folder.
- `src/` holds the page sections, articles and the Systems Review page that `public/` is built from.
- `build.py` rebuilds `public/` from `src/` (`python3 build.py`).

## Cloudflare Pages settings

- Framework preset: None
- Build command: leave empty
- Build output directory: `public`

## Settings to fill in

- Booking link: `public/assets/js/site.js`, first line, `OM_BOOKING_URL`. Until it is set, the booking buttons scroll to the booking section.
- Email, LinkedIn, Upwork and monday.com partner links: marked with [brackets] in the footer, the About section and the booking band.

## Before going live

- Replace or remove every figure and the quote marked "Sample" in the Clients section.
- Confirm or change every price marked "Proposed", on the home page and the Systems Review page.
- Confirm the "Proposed schedule" for the Systems Review week.
- Add Mike's photo in place of the MB circle in the About section.
- Read and approve the two articles in `src/articles/`.

## Photos and font

- Workshop photos are from Unsplash (free licence, no credit required). Replace them with your own when you have them: `public/assets/img/`, same file names.
- Geist font by Vercel, SIL Open Font License, included in `public/assets/fonts/`.
