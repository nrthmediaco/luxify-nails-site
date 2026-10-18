# Luxify Nails — website

Static, mobile-first site for Luxify Nails (Etobicoke and North York). No framework, no database, no Lovable credits: a small Python script turns the files below into plain HTML, and GitHub publishes it for free.

## Change something

| To change… | Edit this file |
|---|---|
| **Booking links** (one per salon), Google review links, gift card link, emails, Instagram, hero video, Google Analytics | `site.config.json` |
| Hours, phone, parking notes, team, FAQs, intro text | `content/locations.json` |
| Services and prices (Etobicoke / North York columns) | `content/services.json` |
| Gallery photos, service names, technicians | `content/gallery.json` + photos in `assets/img/gallery/` |
| Client reviews (real ones only, per salon) | `content/reviews.json` |

Edit any of these on github.com (pencil icon → Commit). The site rebuilds and goes live in about a minute.

## Photos and video

Placeholder artwork lives in `assets/img/`. To use real photos, add a `.jpg` and point the content file at it (gallery), or save over the same name:

- `assets/img/hero.svg` — hero still (or set `hero_video` in `site.config.json` to an `.mp4`, e.g. `assets/media/hero.mp4`; the still is used as the poster)
- `assets/img/house.svg`, `etobicoke.svg`, `north-york.svg`, `gift.svg`, `groups.svg`

If you swap an `.svg` for a `.jpg`, update the file name in `build.py` (search for the old name).

## Preview on your computer

```
python3 build.py --serve
```
Then open http://localhost:8000.

## Pages

Home, Services & Pricing, Locations, Etobicoke, North York, Gallery, About, Policies, Careers, Gift Cards, Group & Corporate Bookings, plus 404, `sitemap.xml` and `robots.txt`. Each salon page has its own map, hours, tap-to-call, reviews, FAQs and NailSalon/LocalBusiness schema.

## Rules the design keeps

- Every booking button names its salon. The generic "Book" opens a chooser showing each salon's name and address.
- Buttons, prices and the booking path never animate. Only text and images fade; parallax is subtle and switches off for people who prefer reduced motion.
- White, black and soft gold only.
