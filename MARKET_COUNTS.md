# 8 市场实测条数 / Observed page sizes · 2026-12-15

[English](README.md) · [简体中文](README.zh-CN.md) · [机器可读结果 / JSON](market_page_counts.json)

每个市场的三类高级接口各提交一次第 1 页任务，共 24 次提交。搜索统一使用 `coffee`；店铺取该市场搜索结果的有效店铺 ID，类目取该市场类目树中的有效根类目 ID。统计结果数组 `data.items` 的实际长度，同时记录 `batch_size` 和商品标识组合去重数；完整请求条件在 JSON 中。

One page-1 task per market and advanced API type: 24 submissions. Search uses `coffee` throughout. Shops are selected from that market's search results; categories use a valid root category from the market category tree. Counts measure the actual `data.items` array, alongside `batch_size` and unique shop/product pairs. Exact request parameters are in the JSON.

| 市场 / Market | 搜索 / Search | 店铺商品 / Shop | 类目商品 / Category |
|---|---:|---:|---:|
| 新加坡 / Singapore (`sg`) | 30 | 20 | 30 |
| 马来西亚 / Malaysia (`my`) | 30 | 11 | 30 |
| 泰国 / Thailand (`th`) | 30 | 20 | 30 |
| 越南 / Vietnam (`vn`) | 30 | 20 | 30 |
| 印尼 / Indonesia (`id`) | 20 | 20 | 20 |
| 菲律宾 / Philippines (`ph`) | 30 | 20 | 30 |
| 台湾 / Taiwan (`tw`) | 26 | 20 | 无 items 字段* |
| 巴西 / Brazil (`br`) | 30 | 20 | 30 |

马来西亚所选店铺返回 11 条，并同时返回 `total_count=11`、`nomore=true`。这是该店铺当次结果已到末尾，不应写成每页必定 20 条。

The selected Malaysian shop returned 11 items with `total_count=11` and `nomore=true`: that result was exhausted, not a guaranteed 20-item page.

台湾搜索返回 26 条，`total_count=309`、`nomore=false`，不是末页，不能写成每页恒定返回 30 条。台湾所选根类目返回 HTTP 200、`status=ok`，但缺少 `items`，同时 `batch_size=0`、`total_count=0`、`nomore=true`；表格不把缺失数组虚构成实测零长度数组。

Taiwan search returned 26 items with `total_count=309` and `nomore=false`: a non-terminal underfilled page. The selected Taiwan category returned HTTP 200 / `status=ok` but no `items` field, with `batch_size=0`, `total_count=0` and `nomore=true`. An omitted array is not reported as an observed zero-length array.

这是这些请求条件下的单页实测，不是每个关键词、店铺、类目都必定有这么多商品的保证。结果不足或没有商品时数量可以更少；失败与零条结果分开记录。遇到临时网关错误只重取原任务结果，没有重新提交任务。

These are observed single-page counts for the listed queries, not a guarantee for every keyword, shop or category. Exhausted/empty results can contain fewer items; failures are not reported as zero items. A transient retrieval error may trigger another read of the same task, never another task submission.
