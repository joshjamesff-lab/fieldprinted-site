FIELD PRINTED SITE - pages for Netlify

  index.html     Home: logo and link buttons
  shop.html      Shop: kit for sale, with photos and an Order and pay panel
  request.html   Custom parts: what you make, Meshtastic and ATAK, rough-price estimator
                 (STL or size), the request form with Fit-slice option
  minis.html     Miniatures: resin-printed tabletop figures, quoted by email
  jobs.html      Recent jobs: filter by group, project cards that open photo albums with notes
  tools.html     Tools hub: links to every tool (estimator, print a link, Fit-slice, drawer,
                 rack, reorder by code, specs, gallery, request form)
  fit-slice.html Fit-slice: how it works, credit sums, and the "how did it fit?" report
  drawer-baseplates.html  Made to measure: Gridfinity-compatible drawer baseplates, priced live
  rack-faceplates.html    Made to measure: 10-inch rack faceplates, priced live
  staff.html     Staff sign-in (fieldprinted.co.uk/staff). Not linked from the menu
  _headers       security headers Netlify applies (keep it with the pages)
  img/           product and gallery photos

TO UPDATE THE LIVE SITE
  Best: run 03-website/deploy.sh. It builds, checks and deploys the pages AND the
  staff sign-in function.
  Dragging this folder onto Deploys in Netlify still works for the public pages,
  but that kind of deploy has no functions, so staff sign-in stops working until
  the next deploy.sh.

KIT FOR SALE
  The list of items is the block marked "APPROVED KIT". It appears in BOTH
  shop.html and request.html, and the two copies must match exactly. The build
  writes both from site_build.py, and tests/check-pages.mjs fails if they differ.
  Only set "canSell": true for your own designs, or ones the designer has
  agreed you can sell.

JOBS GALLERY
  Edit PROJECTS in source/site_build.py: one entry per job, with its photos and
  optional notes (material, print, design, fits). The build stops with a clear
  message if a photo is missing or alt text is empty.

REQUESTS AND ORDERS
  Arrive in Netlify under Forms > part-request, and by email.
  Orders from the shop start with "Order:" (with quantity and total), and also
  carry order_item, order_option, order_colour and order_total.
  Enquiries about Meshtastic, ATAK or miniatures start with "Enquiry:".

PRICES
  Change prices on the staff page (/staff > Prices). They're saved in Netlify Blobs and
  served to every page by /api/prices (netlify/functions/prices-api.mjs), within a minute.
  source/prices.json holds the starting prices and the shape: the pages carry a copy so
  they work even if /api/prices can't be reached. Shop kit prices are in prices.json
  "shop" (matched by part code); names, photos and options stay in APPROVED KIT.

PART CODES
  Format FP-<AIR|TAB|LAB|REP|PRO>-<4 digits>-R<revision>, e.g. FP-AIR-0001-R1.
  Shop kit gets its code from the "code" field. Past custom parts people can reorder go
  in PARTS in site_build.py. Shop page lookup: shop.html?code=FP-AIR-0001 also works
  (handy for a QR code on the bag label).

NEW FORM FIELDS (all on the one part-request form)
  quote_estimate  the rough price they worked out, if they added it
  model_file      their STL, if attached (5 MB max; bigger ones you ask for by email)
  file_link, licence_ok  "Print a file I found": the MakerWorld/Cults link and their licence tick
  fit_report      from the Fit-slice page: too tight / just right / too loose, by how much
  fit_slice       No thanks / Fit-slice 2nd class / 1st class
  age_check       "Confirmed 18 or over" on airsoft requests and orders
  part_code       on shop orders
  utm_first, utm_last  which campaign link first and last brought them, e.g.
                  reddit / post / launch · /request · 2026-11-29
  Made-to-measure orders arrive with category "Made to measure" and the usual "Order:" line.
  The staff board shows all of these on each card.

CAMPAIGN LINKS
  https://fieldprinted.co.uk/request?utm_source=reddit&utm_medium=post&utm_campaign=launch
  Works on any page (/shop, /drawer-baseplates ...). Normal paths, never # links.
