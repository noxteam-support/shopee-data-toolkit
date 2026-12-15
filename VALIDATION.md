# 核查记录 / Verification · 2026-12-15

[English](README.md) · [简体中文](README.zh-CN.md) · [Samples](SAMPLES.md)

本次按控制台接入文档和字段页核对，测试均为已授权的数据查询。下表只说明这些具体样例；不代表所有市场/参数、持续可用性、压力测试或账单审计。HTTP 200 不保证业务数据非空。

Checked against the console integration guide and field reference. These are authorized sample data queries, not exhaustive market/parameter, uptime, load or billing validation. HTTP 200 does not guarantee non-empty business data.

## 普通接口 / Ordinary APIs

| API | Market | HTTP | Elapsed ms |
|---|---|---:|---:|
| `shop/base` | br | 200 | 3416 |
| `shop/detail` | br | 200 | 21897 |
| `shop/categories` | br | 200 | 2727 |
| `shop/ratings` | br | 200 | 2999 |
| `shop/vouchers` | br | 200 | 4573 |
| `shop/items` | br | 200 | 3093 |
| `product/detail` | br | 200 | 13679 |
| `product/similar` | br | 200 | 3995 |
| `homepage/daily-discover` | br | 200 | 24106 |
| `flash/items` | br | 200 | 2537 |
| `category/tree` | br | 200 | 2634 |
| `search/hint` | br | 200 | 2573 |
| `search/trending` | br | 200 | 7526 |
| `official/shops` | br | 200 | 23481 |

- 商品基础详情的 `item_id/shop_id/title`（也有旧别名）已兼容；价格/销量为空时不补造。`raw=true` 返回页面状态对象，与默认结构不同。
- 相似商品允许空结果；成交商品可能在 `_pagination` 等区块而不是底层 `data` 返回，客户端保留原始 JSON 层级。
- Product basics support the normalized IDs/title and legacy aliases; missing price/sales remain empty. `raw=true` returns a different page-state object. Similar results can be empty; some sold-item output lives in `_pagination`, not the inner `data`.

## 高级任务 / Advanced tasks

All rows completed submission, polling and result retrieval. 所有行均完成提交、状态查询和结果获取。

| Kind | Market | Page | Token | Items |
|---|---|---:|---|---:|
| `search` | sg | 1 | returned | 30 |
| `shop_products` | sg | 1 | not required | 20 |
| `category_items` | sg | 1 | returned | 30 |
| `search` | sg | 2 | passed unchanged | 30 |
| `category_items` | sg | 2 | passed unchanged | 30 |
| `shop_products` | sg | 2 | not required | 20 |
| `search` | id | 1 | returned | 20 |
| `category_items` | id | 1 | returned | 20 |

搜索/类目第 2 页实际使用第 1 页令牌；店铺第 2 页通过更新后的 Python Client 完成。印尼两类页面均返回 20 条。

Search/category page 2 used the actual first-page token; shop page 2 ran through the updated Python client. Both Indonesian task types returned 20 items.

## 参数限制 / Parameter checks

| Case | Expected / observed HTTP |
|---|---:|
| Search page 2 without token | 400 |
| Category page 2 without token | 400 |
| Unknown per_page on category/tree | 400 |
| Taiwan shop ratings unsupported | 400 |

类目树 `br/sg/tw/my/th/vn/id/ph` 均返回成功；仅说明类目树的市场覆盖，不外推其他接口。

Category trees succeeded across `br/sg/tw/my/th/vn/id/ph`; this does not establish support for every other endpoint in every market.

## 临时错误与范围 / Transient failures and limits

店铺基础首次查询出现 504；高级搜索第 2 页结果获取出现 522。对相同查询/已完成任务显式重查后都恢复 200。高级任务没有因此重复提交。

An initial shop-base request returned 504; one search page-2 result retrieval returned 522. Explicit rechecks recovered 200; no advanced task was resubmitted for those result reads.

未测试真实付款、退款到账、超限压测、过期令牌结果正确性或全部参数组合。文档中的收费和退款规则没有视为账单验证结论。

Payments, refund settlement, limit stress tests, expired-token correctness and all parameter combinations were not tested. Documented billing/refund behavior is not a verified ledger result.

## 本地检查 / Local checks

32 项离线测试及 Ruff 检查通过。已核对 JSON、样例索引、相对链接和参数清单，并检查发布文件不包含本地真实 Key、实时翻页令牌或逐条评价者数据。

32 offline tests and Ruff checks passed. JSON, sample links and the parameter contract were checked. Published files were screened for the actual local key, live pagination tokens and review-level identities. GET with Bearer authentication also returned 200 for the Singapore category tree.

## 每市场一次 / One request per market

后续又对 8 市场的 3 类高级接口各提交一次第 1 页任务，共 24 次；完整数量和请求条件见 [市场实测条数](MARKET_COUNTS.md)。台湾搜索为 26 条且未到末页；台湾所选类目成功响应省略 `items`，并返回 `batch_size=0`、`total_count=0`、`nomore=true`。客户端保留这种空结果，分页助手停止继续翻页。新增这两项回归测试后共 32 项通过。

A further 24 page-1 tasks covered all three advanced types across eight markets; see the [count matrix](MARKET_COUNTS.md) for exact inputs. Taiwan search returned a non-terminal 26-item page. The selected Taiwan category omitted `items` with explicit zero/exhaustion metadata. The client preserves that empty result and stops pagination; 32 tests pass after adding two regressions.
