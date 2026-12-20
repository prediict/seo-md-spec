---
spec: "0.1"
id: wool-blanket-product-schema
title: Fix the Product structured data on the merino wool blanket page
site: https://shop.northloom.example
cms: shopify
cms_detail: Dawn theme
language: en
action: structured-data
scope: page
priority: P2
effort: hours
target:
  status: existing
  url: https://shop.northloom.example/products/merino-wool-blanket
evidence:
  source: [crawl, search-console]
  period: 2026-10-01/2026-11-30
  queries:
    - query: merino wool blanket
      clicks: 41
      impressions: 5120
      position: 6.1
  note: The crawl found two Product objects on the page, one from the theme and one from an old app snippet, and neither has a review rating or a return policy.
created: 2026-12-19
---

## Why

The page ranks around position 6 for its main query but shows as a plain blue link. A crawl of the live HTML found two competing Product objects: the theme outputs one with price and stock, and a leftover app snippet outputs another with an outdated price. Google may pick either. Replacing both with one complete object gives the page a single, correct source for price, stock, ratings and the return policy.

## Changes

| Element | Current | New |
|---|---|---|
| Product JSON-LD from the theme | Present, no rating, no return policy | Replaced by the block in Structured data |
| Product JSON-LD from the app snippet | Present, price 189.00 | Removed |

## Structured data

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "@id": "https://shop.northloom.example/products/merino-wool-blanket#product",
  "name": "Merino Wool Blanket",
  "image": "https://shop.northloom.example/cdn/shop/files/merino-wool-blanket.jpg",
  "description": "A 150 x 200 cm blanket woven from 100% merino wool in Quebec.",
  "sku": "NL-MWB-150",
  "brand": {"@type": "Brand", "name": "Northloom"},
  "aggregateRating": {"@type": "AggregateRating", "ratingValue": 4.8, "reviewCount": 37},
  "offers": {
    "@type": "Offer",
    "url": "https://shop.northloom.example/products/merino-wool-blanket",
    "priceCurrency": "CAD",
    "price": 219.00,
    "availability": "https://schema.org/InStock",
    "hasMerchantReturnPolicy": {
      "@type": "MerchantReturnPolicy",
      "applicableCountry": "CA",
      "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
      "merchantReturnDays": 30,
      "returnMethod": "https://schema.org/ReturnByMail",
      "returnFees": "https://schema.org/FreeReturn"
    }
  }
}
```

The rating and review count must come from the reviews shown on the page. In the theme, output them from the review app's metafields rather than typing them, so they stay in sync.

## Steps

1. In Shopify admin, open Online Store, Themes, then Edit code on the live Dawn theme.
2. Open `snippets/` and find the leftover app snippet (search for `"@type": "Product"`). Remove its `{% render %}` call from `sections/main-product.liquid`.
3. In `sections/main-product.liquid`, replace the theme's JSON-LD block with the block above, using Liquid variables for name, image, price, availability and the review metafields.
4. Save, then open the product page in a private window.

## Acceptance

- [ ] The HTML of https://shop.northloom.example/products/merino-wool-blanket contains exactly one object with `"@type": "Product"`.
- [ ] The Rich Results Test on that URL reports a valid Product snippet with no errors.
- [ ] The price in the JSON-LD equals the price displayed on the page.
- [ ] Search Console, Shopping tab and Product snippets report shows the URL as valid within 14 days.

## Rollback

Restore `sections/main-product.liquid` from the theme's version history (Older versions, in the code editor) and put back the app snippet's render call.
