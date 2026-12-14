# Shopee Data Toolkit

**English** | [简体中文](README.zh-CN.md)

**Shopee product research and shop data examples for Python. JSON/CSV export. Offline task polling. Eight markets.**

Connect Shopee product, shop and category data to your own research workflows with a small, dependency-free Python client. Data is provided by **[Xiapishu · 虾皮数据](https://xiapishu.com/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit)**. This is a third-party data-service integration, independent of Shopee.

**[See real data samples](sample_data.json) · [Register for your own API key](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#register) · [中文说明](README.zh-CN.md)**

## Explore real data before signing up

These excerpts come from actual API responses captured on **2026-12-14**, with selected public fields retained:

| Sample | What's inside | Useful for |
|---|---|---|
| [Product search](sample_data.json) | First 3 items from Singapore `coffee` results: product names, IDs, raw display prices, sales counts and ratings | Product research and CSV workflows |
| [Shop details](sample_shop.json) | A Brazilian shop's public name, description, followers, item count and rating | Shop research and dashboards |
| [Market categories](sample_categories.json) | First 2 root categories and observed root-category counts for each of 8 markets | Cross-market category navigation |

Samples are historical excerpts, not complete or live responses. No working API credentials are included.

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

CSV fields: `market`, `shop_id`, `item_id`, `name`, `currency`, `price_raw`, `historical_sold`, `rating`. Missing values remain empty. Product CSV export supports ordinary product details and advanced product-list responses.

### Search products: submit → poll → export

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

Python task workflow:

```python
from shopee_data import Client

client = Client()
job_id = client.create_job("search", {"country": "sg", "keyword": "coffee", "page": 1})
result = client.wait_job(job_id)
print(result)
```

## Endpoints

| Ordinary API | `call` endpoint |
|---|---|
| Shop basics / details | `shop/base` / `shop/detail` |
| Shop categories / ratings / vouchers / sold items | `shop/categories` / `shop/ratings` / `shop/vouchers` / `shop/items` |
| Product details / similar products | `product/detail` / `product/similar` |
| Homepage discovery / flash-sale items | `homepage/daily-discover` / `flash/items` |
| Category tree / official shops | `category/tree` / `official/shops` |
| Search hints / trending queries | `search/hint` / `search/trending` |

```bash
python3 shopee_data.py call category/tree --params '{"country":"tw"}'
python3 shopee_data.py call search/hint --params '{"country":"br","keyword":"livro"}'
```

Ordinary APIs also support `--method GET`. Advanced tasks use `job search`, `job shop_products` and `job category_items`. Consult **[the console API documentation](https://xiapishu.com/console/#docs)** for required parameters and endpoint-specific market availability.

Markets: `sg` Singapore, `my` Malaysia, `th` Thailand, `vn` Vietnam, `id` Indonesia, `ph` Philippines, `tw` Taiwan and `br` Brazil. Passing category queries across markets does not imply every endpoint supports every market.

## Response handling and known observations

- Ordinary responses generally use `{"status":"ok","data":...}`. Some upstream payloads contain another `data` envelope; the client preserves it.
- **Keep raw price units.** `price_raw` is not automatically converted to currency amounts. Display prices, promotion prices and original prices can differ; validate semantics before monetary calculations.
- The sample includes a real `price_raw=0` promotional display value. It is not a verified free-product offer.
- Similar-product results can be empty. HTTP 200 alone does not guarantee recommendations.
- Observed advanced page sizes were **30** for search/category tasks and **20** for shop-product tasks. Do not hardcode a universal batch size. Supported page input is 1–10, subject to current service behavior.
- In the validation sample, trending queries returned 35 entries for both `limit=1` and `limit=3`. Slice explicitly if needed and verify current API behavior.
- Common errors include 400 invalid parameters, 401 authentication, 402 insufficient balance, 429 limits, and 502/504 upstream failures. See current service docs.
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

Live validation on 2026-12-14 covered a normal sample for each of 14 ordinary endpoints, the submit/poll/result lifecycle for 3 task types, and category trees across 8 markets. Observed ordinary query latency was approximately 2.4–11 seconds and task lifecycles approximately 12–24 seconds.

This is a small-sample observation, not a performance or availability guarantee. It does not cover all markets/parameters, load behavior or full billing validation. Only selected public-data excerpts are published here.

For `CERTIFICATE_VERIFY_FAILED` on macOS, repair your Python CA setup, for example with the Python installer's `Install Certificates.command`. Keep HTTPS certificate verification enabled.

## Feedback and license

Open an Issue for example-code problems with a redacted endpoint, parameters and error. **Never post a real API key.** For accounts, allowance and data-service questions, use [the Xiapishu console](https://xiapishu.com/console/).

Code: [MIT License](LICENSE). Use data excerpts in accordance with applicable source terms. This project does not collect buyer personal information.
