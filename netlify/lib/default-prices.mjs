// Made by build.sh from source/prices.json. Don't edit: change prices on the staff page, or in prices.json and deploy.
export default {
 "READ_ME": "Starting prices for everything the site prices: the rough-price estimator, Fit-slice, drawer and rack configurators, and the shop kit. Once the site is live, change prices from the staff page (fieldprinted.co.uk/staff > Prices): that takes effect within a minute with no deploy. This file is the fallback the site uses when nothing has been saved there, and the shape the staff page edits. All prices are GBP.",
 "paypal": "https://paypal.me/JoshJamesff",
 "estimator": {
  "PRICING_RULE": "Josh, 29 Nov: price = filament cost x filamentMarkup + print hours x the material's hourlyRate + setupFee, never below minimumOrder. Then any design work, then postage.",
  "filamentMarkup": 2.5,
  "setupFee": 2,
  "designRatePerHour": 30,
  "wasteFactor": 1.15,
  "minimumOrder": 5,
  "postageUk": 4,
  "maxQuantity": 500,
  "quantityDiscounts": [
   {
    "minQty": 5,
    "rate": 0.05
   },
   {
    "minQty": 10,
    "rate": 0.1
   },
   {
    "minQty": 25,
    "rate": 0.15
   },
   {
    "minQty": 50,
    "rate": 0.2
   }
  ],
  "materials": [
   {
    "id": "PETG",
    "label": "PETG",
    "pricePerKg": 22,
    "density": 1.27,
    "speedFactor": 0.85,
    "hourlyRate": 2.5,
    "offered": true,
    "note": "Tough all-rounder, a little flexible. What the shop kit is printed in."
   },
   {
    "id": "PETG-CF",
    "label": "Carbon-fibre PETG",
    "pricePerKg": 40,
    "density": 1.3,
    "speedFactor": 0.8,
    "hourlyRate": 3,
    "offered": true,
    "note": "Stiffer, matte, hides layer lines. Black or grey."
   },
   {
    "id": "PLA",
    "label": "PLA",
    "pricePerKg": 20,
    "density": 1.24,
    "speedFactor": 1,
    "hourlyRate": 2,
    "offered": true,
    "note": "Indoors only: display pieces, prototypes, jigs. Softens around 55 °C."
   },
   {
    "id": "ASA",
    "label": "ASA",
    "pricePerKg": 28,
    "density": 1.07,
    "speedFactor": 0.85,
    "hourlyRate": 2.5,
    "offered": true,
    "note": "Handles sun and heat. The one for outdoors."
   },
   {
    "id": "TPU",
    "label": "TPU 95A (flexible)",
    "pricePerKg": 35,
    "density": 1.21,
    "speedFactor": 0.4,
    "hourlyRate": 3,
    "offered": true,
    "note": "Rubbery: grips, bumpers, gaskets. Prints slowly."
   },
   {
    "id": "PA-CF",
    "label": "Carbon-fibre nylon",
    "pricePerKg": 70,
    "density": 1.17,
    "speedFactor": 0.7,
    "hourlyRate": 3,
    "offered": false,
    "note": "Strongest and most heat resistant. Has to be dried before printing."
   }
  ],
  "strengths": [
   {
    "id": "cosmetic",
    "label": "Light use",
    "walls": 2,
    "infill": 0.12,
    "note": "Display pieces and light handling. 2 walls, about 12% infill."
   },
   {
    "id": "functional",
    "label": "Everyday",
    "walls": 4,
    "infill": 0.3,
    "note": "Working parts. 4 walls, about 30% infill."
   },
   {
    "id": "heavy",
    "label": "Heavy duty",
    "walls": 6,
    "infill": 0.6,
    "note": "Load-bearing, clamped or knocked about. 6 walls, about 60% infill."
   }
  ],
  "design": [
   {
    "id": "none",
    "label": "I have a print-ready file",
    "hours": 0
   },
   {
    "id": "tweak",
    "label": "Tweak an existing model",
    "hours": 0.5
   },
   {
    "id": "measurements",
    "label": "Design it from my measurements",
    "hours": 1.5
   },
   {
    "id": "broken",
    "label": "Copy my broken part",
    "hours": 2
   }
  ],
  "printer": {
   "name": "Bambu Lab H2S",
   "buildVolume": [
    340,
    320,
    340
   ],
   "lineWidthMm": 0.42,
   "volumeRateCm3PerHour": 22,
   "plateOverheadHours": 0.2,
   "partGapMm": 10,
   "plateUsableFraction": 0.8
  }
 },
 "fitSlice": {
  "creditDays": 90,
  "options": [
   {
    "id": "second",
    "label": "Fit-slice, 2nd class",
    "price": 4,
    "detail": "Large Letter, usually 2 to 3 working days"
   },
   {
    "id": "first",
    "label": "Fit-slice, 1st class",
    "price": 6,
    "detail": "Large Letter, usually the next working day"
   }
  ]
 },
 "drawer": {
  "PRICING_RULE": "Baseplate follows the same rule as every print: grams x PETG price x filamentMarkup + hours x PETG hourlyRate + setupFee (all from estimator above), plus postage. Bins stay fixed prices.",
  "postageLargeLetter": 2.5,
  "postageParcel": 4,
  "starterBins": 25,
  "fillBinsBase": 10,
  "fillBinsPerCell": 0.45,
  "fillBinsMin": 25,
  "fillBinsMax": 60,
  "gramsPerCell": 3,
  "minutesPerCell": 4
 },
 "rack": {
  "library1U": 14,
  "custom1U": 19,
  "library2U": 24,
  "custom2U": 29,
  "panelUnderMm": 0.8
 },
 "shop": {
  "PRICING_RULE": "Luke (designer) gets designerSharePct % of the profit on each sale. Profit = price - postage - filament cost (and - hours x hourlyRate if shareCountsMachineTime is true). Suggested price is the one where Josh still keeps his own rule price (filament x filamentMarkup + hours x hourlyRate + setupFee) after Luke's share: (rule - share x costs) / (1 - share) + postage, rounded up to the next pound. Grams and hours are per order, from the STL (check in Bambu Studio).",
  "designerSharePct": 15,
  "shareCountsMachineTime": false,
  "postage": 4,
  "items": [
   {
    "code": "FP-AIR-0001",
    "name": "M249 hand rail",
    "options": [
     {
      "label": "Standard PETG",
      "material": "PETG",
      "grams": 143,
      "hours": 5.5,
      "price": 32
     },
     {
      "label": "Carbon-fibre PETG, black or grey",
      "material": "PETG-CF",
      "grams": 147,
      "hours": 5.8,
      "price": 44
     }
    ]
   },
   {
    "code": "FP-AIR-0002",
    "name": "HK21 rail",
    "options": [
     {
      "label": "Standard PETG",
      "material": "PETG",
      "grams": 226,
      "hours": 8.5,
      "price": 46
     },
     {
      "label": "Carbon-fibre PETG, black or grey",
      "material": "PETG-CF",
      "grams": 232,
      "hours": 9,
      "price": 64
     }
    ]
   },
   {
    "code": "FP-AIR-0003",
    "name": "Revolver outer barrel",
    "options": [
     {
      "label": "Standard PETG",
      "material": "PETG",
      "grams": 37,
      "hours": 1.6,
      "price": 14
     },
     {
      "label": "Carbon-fibre PETG, black or grey",
      "material": "PETG-CF",
      "grams": 38,
      "hours": 1.7,
      "price": 17
     }
    ]
   }
  ]
 }
};
