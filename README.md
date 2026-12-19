# Shopee Data Toolkit

**English** | [简体中文](README.zh-CN.md)

**Shopee Advanced APIs: keyword search, shop product lists and category product lists. Real response samples. Python → JSON / CSV.**

Build product-research workflows around three asynchronous advanced APIs: discover products by keyword, inspect a shop’s product list, or explore products within a category. This dependency-free Python client handles task submission, polling and JSON/CSV export. Data is provided by **[Xiapishu · 虾皮数据](https://xiapishu.com/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit)**. This is a third-party data-service integration, independent of Shopee.

**[See real data samples](sample_data.json) · [Try on Xiapishu](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#register) · [Try on Apify](https://apify.com/noxteam/shopee-search-scraper/examples) · [Contact us on Telegram](https://t.me/xiapishu_support)**

## Choose how to try the APIs

| Platform | How to get started |
|---|---|
| **Xiapishu** | [Register at xiapishu.com](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#register) to try live requests and create an API key for the Python examples below or your own integration. |
| **Apify** | Sign in to Apify and run the [Advanced API](https://apify.com/noxteam/shopee-search-scraper) for keyword search, shop products and category products, or the [Basic API](https://apify.com/noxteam/shopee-basic-api) for product details, shop profiles and reviews. Start from a [ready-to-run advanced example](https://apify.com/noxteam/shopee-search-scraper/examples). Apify handles usage and billing, and no Xiapishu API key or Shopee Cookie is required. |

## Run the latest advanced Actor on Apify

Use the [three prefilled Apify tasks](https://apify.com/noxteam/shopee-search-scraper/examples) or set `APIFY_TOKEN` locally to your own Apify API token and run any of the examples below. Each call fetches one page and returns a JSON array with one row per product. Prices use the market's currency units.

```bash
apify_shopee_page() {
  : "${APIFY_TOKEN:?Set APIFY_TOKEN to your own Apify API token}"
  curl --fail-with-body --silent --show-error \
    --url 'https://api.apify.com/v2/acts/noxteam~shopee-search-scraper/run-sync-get-dataset-items' \
    --header "Authorization: Bearer ${APIFY_TOKEN}" \
    --header 'Content-Type: application/json' \
    --data "$1"
}

apify_shopee_page '{"endpoint":"search","country":"sg","keyword":"coffee","page":1}'
apify_shopee_page '{"endpoint":"shop_products","country":"sg","shop_id":303255924,"by":"sales","order":"desc","page":1}'
apify_shopee_page '{"endpoint":"category_items","country":"sg","category_id":11012819,"page":1}'
```

For search or category pages 2–10, copy `pageToken` from the page 1 **Run summary** and send it as `page_token` with the same market and keyword or category. For shop products, set the next page number. The synchronous endpoint returns the product rows. API clients can also read the run's default key-value store record named `OUTPUT` for the summary and pagination token. See the [Actor input reference](https://apify.com/noxteam/shopee-search-scraper/input-schema) and [Apify pricing](https://apify.com/noxteam/shopee-search-scraper/pricing).

## Call the advanced APIs on Xiapishu

| Advanced API | Submit endpoint | Workflow | Real sample |
|---|---|---|---|
| **Keyword product search** | `POST /v1/jobs/search` | Find products for a keyword and market; review names, prices, sales and ratings | [Search response](sample_data.json) |
| **Shop product list** | `POST /v1/jobs/shop_products` | Inspect a shop’s products; the example requests sales sorting | [Shop-product response](sample_shop_products.json) |
| **Category product list** | `POST /v1/jobs/category_items` | Explore products in a selected market/category | [Category-product response](sample_category_items.json) |

**Submit once → keep the task ID → poll status → fetch results → export JSON/CSV.** These APIs return asynchronous tasks, so your application can store the ID and retrieve the result later. The CLI also supports resuming an existing task.

Use search for keyword discovery, shop lists for competitor assortment research, and category lists for category exploration. Review public product fields before connecting them to your own analysis. Repeated snapshots and historical analysis require your own scheduled collection and storage.

### See real results before registering

These excerpts come from actual API responses captured on **2026-12-15**, retaining request parameters, the observed item count and the first three products. **Advanced APIs typically return 20–30 items per page; actual counts vary by market, endpoint and query results. Underfilled or empty results may contain fewer than 20 items.** The `limit` parameter is ignored. The table below preserves each sample’s actual returned count.

| Advanced sample | Request used | Observed full-page count | Included excerpt |
|---|---|---:|---:|
| [Keyword search](sample_data.json) | Singapore, `coffee`, page 1 | 30 | 3 items |
| [Shop products](sample_shop_products.json) | Singapore, shop `303255924`, sales descending, page 1 | 20 | 3 items |
| [Category products](sample_category_items.json) | Singapore, category `11012819`, page 1 | 30 | 3 items |

Product fields include IDs, product names, raw display/original prices, sales counts and ratings where returned. Preserve raw price semantics: a returned display price of zero is not a verified free-product offer. Missing fields remain missing. No working API credentials are included.

Supporting ordinary-API samples: [shop details](sample_shop.json) and [category trees across 8 markets](sample_categories.json). Market coverage varies by endpoint. Advanced workflows were checked in Singapore; Indonesia search and category pages both returned 20 items. All 17 endpoints now have [indexed real samples](SAMPLES.md). See the [8-market actual count matrix](MARKET_COUNTS.md) for one page-1 request per market and advanced API type, including underfilled pages.

#### Read sales and prices in keyword search

In the [keyword search sample](sample_data.json), these paths are relative to each product's `item_data` object.

| Field | Meaning | First sample item |
|---|---|---:|
| `item_card_display_sold_count.monthly_sold_count` | Monthly sales reported by Shopee | 1309 |
| `item_card_display_sold_count.historical_sold_count` | Historical sales reported by Shopee | 2278 |
| `item_card_display_price.original_price` | Original price before the displayed discount, in raw API units | 698000 |
| `item_card_display_price.price` | Display price, in raw API units | 0 |

Keep the two sales counts separate and preserve the original price independently of the display price. Use the raw JSON when you need all four fields. The bundled CSV export includes historical sales and the raw display price.

To try a live keyword query with your own API key, open the [Xiapishu developer console](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#docs). Start with the [keyword search field reference](https://xiapishu.com/data/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit) for the request fields and response examples. You can also run the [prefilled tasks on Apify](https://apify.com/noxteam/shopee-search-scraper/examples).

```bash
git clone https://github.com/noxteam-support/shopee-data-toolkit.git
cd shopee-data-toolkit
python3 shopee_data.py demo
python3 shopee_data.py --csv demo
python3 shopee_data.py --out demo-products.csv --csv demo
```

`demo` reads the bundled sample without network access or API credits. Requires **Python 3.10+**, with no third-party Python packages.

## Get your own key for live queries

1. **[Register at xiapishu.com](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#register)**.
2. Open **API Keys** in your console and generate your own key.
3. Set it locally as an environment variable. Keep real credentials out of source control and browser frontend code.

```bash
export XIAPISHU_API_KEY='YOUR_OWN_API_KEY'
```

[.env.example](.env.example) documents the variable name; this script does not automatically load `.env` files. Live queries use your account's allowance/balance. Check the current service documentation for pricing and billing rules.

### Advanced API quick start: submit → poll → export

```bash
python3 shopee_data.py --out coffee-sg.csv --csv job search \
  --params '{"country":"sg","keyword":"coffee","page":1}'

python3 shopee_data.py --out shop-products.json job shop_products \
  --params '{"country":"sg","shop_id":303255924,"by":"sales","order":"desc","page":1}'

python3 shopee_data.py --out category-products.json job category_items \
  --params '{"country":"sg","category_id":11012819,"page":1}'
```

The task ID is printed to stderr. Polling defaults to every 5 seconds for up to 180 seconds. If a task is still pending, resume it without creating another:

```bash
python3 shopee_data.py --out resumed.json resume YOUR_JOB_ID --market sg --wait 180
```

There are no automatic retries for ordinary requests or task creation. When a submission has an ambiguous network outcome, inspect your console before submitting again to avoid duplicate usage.

Xiapishu retains completed job results for 7 days. Save the result locally if you need it after that window.

### Pagination: pass the page-1 token unchanged

Pages are 1–10. **Search and category tasks require `page_token` from page 2 onward.** Save `data.page_token` from page 1 and pass it back with the same market, keyword/category and other query context. Shop-product pages do not require a token. Missing tokens return 400. Per the service documentation, an expired token can still produce a billable result; token validation is not a freshness guarantee.

This example submits at most two tasks, and each submitted page can consume credits:

```python
import json
from pathlib import Path
from shopee_data import Client, next_page_params

client = Client()
params = {"country": "sg", "keyword": "coffee", "page": 1}
job_id = client.create_job("search", params)
page1 = client.wait_job(job_id)
with Path("coffee-page1.json").open("x", encoding="utf-8") as output:
    json.dump(page1, output, ensure_ascii=False)

following = next_page_params("search", params, page1)
if following is not None:
    page2_job = client.create_job("search", following)
    page2 = client.wait_job(page2_job)
    with Path("coffee-page2.json").open("x", encoding="utf-8") as output:
        json.dump(page2, output, ensure_ascii=False)
```

`next_page_params` only constructs parameters. It does not make a request. It stops at page 10, an empty list, or `nomore=true`, and keeps the original first-page token on later pages. Do not replace it with a job ID or the redacted marker in repository samples. To keep a saved parameter object out of shell quoting, use `job search --params-file next-page.json` (the same option is available for `call`).

The service documents 7-day result retention, an account limit of 5 concurrent requests and 120 requests/minute. Advanced trial credits permit only one running task at a time; run the examples sequentially. See the current console for billing: ordinary $1.5/1,000 and advanced $9.8/1,000, with separate trial allowances. The docs say failed advanced tasks are refunded; this project does not verify your ledger or settlement.


## Supporting ordinary queries

### Query a shop

```bash
python3 shopee_data.py call shop/base \
  --params '{"country":"br","shop_id":217167158}'
```

Or use Python directly:

```python
from shopee_data import Client

client = Client()  # Reads XIAPISHU_API_KEY from your environment.
shop = client.call("shop/detail", {"country": "br", "shop_id": 217167158})
print(shop)
```

### Query a product and export CSV

```bash
python3 shopee_data.py --out product.json call product/detail \
  --params '{"country":"br","shop_id":217167158,"item_id":46268303264}'

python3 shopee_data.py --out product.csv --csv call product/detail \
  --params '{"country":"br","shop_id":217167158,"item_id":46268303264}'
```

The default product response contains `data.item` with `item_id`, `shop_id` and `title` (legacy aliases can also appear). **Product basics do not provide usable price or sales data**; those CSV cells remain empty. Use advanced product lists for returned price/sales fields.

To request the full original page, add `"raw":true` to product parameters. This returns a different page/state object and supports JSON output, not product CSV.

CSV fields: `market`, `shop_id`, `item_id`, `name`, `currency`, `price_raw`, `historical_sold`, `rating`. Missing values remain empty. Product CSV export supports ordinary product details and advanced product-list responses.

## Endpoint parameters and samples

See [the complete bilingual sample index](SAMPLES.md) for **14 ordinary APIs + 3 advanced APIs**, and [api_contract.json](api_contract.json) for parameter allowlists. Unknown fields return 400 on the service; the client rejects them before making a request. Remove old `per_page` parameters. `search/trending` accepts `country` and `offset`, not `limit`. The client requires advanced callers to omit the ignored `limit` parameter. `shop/ratings` and `shop/items` currently do not support Taiwan (`tw`).

```bash
python3 shopee_data.py call category/tree --params '{"country":"tw"}'
python3 shopee_data.py call search/hint --params '{"country":"br","keyword":"livro"}'
python3 shopee_data.py call search/trending --params '{"country":"br","offset":0}'
```

Ordinary APIs also support `--method GET`; authentication uses `X-API-Key` (or Bearer authorization on the service). Consult [the console API documentation](https://xiapishu.com/console/#docs) and [field definitions](https://xiapishu.com/data/) for current semantics.

Markets: `sg` Singapore, `my` Malaysia, `th` Thailand, `vn` Vietnam, `id` Indonesia, `ph` Philippines, `tw` Taiwan and `br` Brazil. Passing category queries across markets does not imply every endpoint supports every market.

## Response handling and known observations

- Ordinary responses generally use `{"status":"ok","data":...}`. Some upstream payloads contain another `data` envelope; the client preserves it.
- **Keep raw price units.** The field documentation says integer prices generally use amount × 100000. `price_raw` stays unchanged; verify the field and currency before conversion. Display, original and promotional prices can differ.
- A returned display price of zero is not a verified free-product offer. Missing prices/sales in product basics stay empty.
- Similar-product results can be empty. HTTP 200 alone does not guarantee recommendations.
- The service documents billable ordinary 200/404 responses; 400 parameter failures are not billed. Other errors include 401 authentication, 402 balance, 429 limits and upstream/gateway failures. A 404 is not a free retry signal. The client does not retry automatically.
- Output files are created exclusively and never overwritten. CSV text fields receive formula-prefix protection.

## Languages and tests

Full guides are available in English and [Simplified Chinese](README.zh-CN.md). Select CLI help language with:

```bash
python3 shopee_data.py --lang en --help
python3 shopee_data.py --lang zh-CN --help
python3 shopee_data.py --lang zh-CN --csv demo
```

API identifiers and response fields retain their original names. Service/error details may remain in their source language.

Offline tests require no API key:

```bash
python3 -m unittest -v
```

The latest [verification report](VALIDATION.md) records the 2026-12-15 sweep: 14 ordinary endpoints, three advanced task types, token-based page 2 for search/category, shop page 2, Indonesia 20-item pages and 8-market category trees. Temporary gateway errors occurred and recovered on explicit rechecks. HTTP success with empty data is kept visible; no uptime, complete-market, load or billing guarantee is inferred.

For `CERTIFICATE_VERIFY_FAILED` on macOS, repair your Python CA setup, for example with the Python installer's `Install Certificates.command`. Keep HTTPS certificate verification enabled.

## Feedback and license

Open an Issue for example-code problems with a redacted endpoint, parameters and error. **Never post a real API key.** For accounts, allowance and data-service questions, use [the Xiapishu console](https://xiapishu.com/console/).

For API integration, data requirements or custom fields, contact **[Telegram: @xiapishu_support](https://t.me/xiapishu_support)**.

Code: [MIT License](LICENSE). Use data excerpts in accordance with applicable source terms. This project does not collect buyer personal information.
