# Field Printed: things to confirm before this goes live (29 Nov 2026)

**Change prices on the staff page:** fieldprinted.co.uk/staff > sign in > **Prices**. Every number below is there.
Press Save and the shop, the estimator, Fit-slice and the made-to-measure pages use it within a minute, with no deploy.
"Back to starting prices" clears your changes. The starting prices are `03-website/source/prices.json`, used until you save,
or if the price store can't be reached. The staff page edits numbers only: to add a new shop item or material, it goes in
site_build.py / prices.json and needs a deploy.

## 1. Prices

**Your pricing rule (set 29 Nov), used by the rough-price estimator and the drawer baseplates**

price = filament cost × 2.5 + print hours × hourly rate + £2 setup, never less than £5. Then design work if any, then postage.

| Material | Hourly rate | Filament £/kg (used in the sums, never shown) |
|---|---|---|---|
| PLA | £2.00 | £20 |
| PETG | £2.50 (needs drying) | £22 |
| Carbon-fibre PETG | £3.00 | £40 |
| ASA | £2.50 (my guess: like PETG) | £28 |
| TPU | £3.00 (my guess: slow and needs drying) | £35 |

Assumptions to check: markup 2.5 (middle of your 2 to 3); setup £2; minimum £5 before postage; filament £/kg figures above;
UK postage £4 on estimates; design work £30/hour; quantity discount (5% at 5+, 10% at 10+, 15% at 25+, 20% at 50+) on the printing part only.
The old research items (£2/h machine rate for everything, £0.50 handling per part, £15 minimum) are gone.

Customers see the printing total with grams and hours, plus setup, design, discount and postage. They never see the filament cost or the markup.

Example: a 60 × 40 × 25 mm part in PETG is £12.82 with postage. Ten in carbon-fibre PETG is about £92.

**Shop prices now follow the rule** (grams and hours estimated from Mr. Fixit's STLs at everyday strength; replace them with Bambu Studio's figures on the staff page).
**Luke gets 15% of the profit on each sale (confirmed by Josh, 29 Nov).** Profit = price less postage and filament.
The suggested price is the one that still leaves you your normal rule price after Luke's share, rounded up to the pound.
If you'd rather count machine time as a cost too, tick that box on the staff page (Prices > Shop kit): Luke's share gets smaller and prices drop £3–4.
The staff page shows what Luke gets per sale next to each price.
| Item | Was (PETG / CF) | Now (PETG / CF) | Luke gets (PETG / CF) |
|---|---|---|---|
| M249 rail + lock | £30 / £35 | £32 / £44 | £3.73 / £5.12 |
| HK21 rail | £40 / £45 | £46 / £64 | £5.55 / £7.61 |
| Revolver barrel | £10 / £15 | £14 / £17 | £1.38 / £1.72 |

**Drawer baseplates** now follow the same rule in PETG (3 g and 4 minutes per cell, both guesses) plus postage: £2.50 Large Letter, £4 parcel.
A 400 × 300 mm drawer (63 cells) = £25.40. Starter bins (12) stay £25 and "fill the drawer" £25 to £60.

**Fit-slice:** £4 (2nd class) / £6 (1st class), credited to the order within 90 days. Free second slice if it's out by more than 0.3 mm.

**Rack faceplates** are still fixed prices because there's no print data for them yet: 1U £14 (device in the list) / £19 (customer's own measurements). 2U £24 / £29. Postage included. Time one 1U plate.

## 2. Defaults I picked for the research's open questions
- **Faceplate height:** panels are made **0.8 mm under** the nominal 44.45 mm per U (1U = 43.65 mm), the same as metal panels, so stacked plates don't bind. Setting: `rack.panelUnderMm`.
- **Pi preset:** both are offered: "Raspberry Pi in a case" 61 × 28 mm (yours) and "bare board on a tray" 57 × 22 mm. The case one is first.

## 3. Other things to check
- **Materials offered in the estimator:** PETG, carbon-fibre PETG, PLA, ASA, TPU. Carbon-fibre nylon is in the file but switched off (`"offered": false`). Turn things on or off there.
- **Part codes** on the shop kit: M249 rail FP-AIR-0001-R1, HK21 rail FP-AIR-0002-R1, revolver barrel FP-AIR-0003-R1. The site says codes are on the bag label and order email, so start putting them there.
- **Tolerance and material tables** on the Shop page are typical figures from the research (±0.2 mm and so on). Change any you don't agree with in `site_build.py` (search "Tolerances").
- **Made-to-measure orders** go straight to "Pay with PayPal", like the shop. The page promises you check every layout before printing and email if something's off.
- **Rack faceplates** say screws, cage nuts and keystone jacks are not included.
- **Campaign tracking** keeps the campaign name (e.g. reddit / post / launch) in the visitor's browser for 90 days, no ids. It's light, but if you add a privacy page, mention it.
- **STL uploads** go with the request only if the customer presses "Add this to my request" and the file is 5 MB or less.

## 4. Added later the same evening
- **Tools page** (/tools, in the menu): one place linking every tool from the research: rough price, print a link, Fit-slice, drawer baseplates, rack faceplates, reorder by part code, specs, project gallery and the request form. Campaign (UTM) tracking has no page of its own: it runs quietly on every page.
- **Fit-slice page** (/fit-slice): how it works, the credit sums, and a "how did it fit?" form for customers who've got their slice. Reports arrive as "Fit report: ..." with category "Fit report".
- **Print a link** (Custom parts, "Print a file I found"): link to MakerWorld, Cults3D, Printables or Thingiverse, plus a required tick that the licence allows someone else to print it. Always sent as a quote request, never an instant price. The wording says you check every licence and won't print non-commercial or personal-use files without the designer's OK. Check you're happy with it.
