# 接口样例 / API samples

[English guide](README.md) · [中文说明](README.zh-CN.md)

2026-12-15 实际调用的字段摘录。数组最多保留前 3 条；缺少的字段代表摘录未收录，不代表 API 不返回。评价样例省略逐条评价和评价者信息，翻页令牌使用脱敏标记。

Real response excerpts captured on 2026-12-15. Arrays retain at most 3 entries; unlisted fields were omitted from the excerpt. Review-level records/reviewer information are excluded. Page tokens use a redacted marker.

| 类型 / Tier | 接口 / API | 输入参数 / Allowed parameters | 样例 / Sample |
|---|---|---|---|
| advanced | 高级搜索 / Advanced search · `/v1/jobs/search` | `country`, `keyword`, `page`, `page_token` | [JSON](sample_data.json) |
| advanced | 高级店铺商品 / Advanced shop products · `/v1/jobs/shop_products` | `by`, `country`, `order`, `page`, `shop_id` | [JSON](sample_shop_products.json) |
| advanced | 高级类目商品 / Advanced category products · `/v1/jobs/category_items` | `category_id`, `country`, `page`, `page_token` | [JSON](sample_category_items.json) |
| ordinary | 店铺基础 / Shop basics · `/api/v1/shopee/shop/base` | `country`, `shop_id`, `url`, `username` | [JSON](samples/shop_base.json) |
| ordinary | 店铺详情 / Shop details · `/api/v1/shopee/shop/detail` | `country`, `shop_id`, `url`, `username` | [JSON](samples/shop_detail.json) |
| ordinary | 店内分类 / Shop categories · `/api/v1/shopee/shop/categories` | `country`, `page`, `shop_id` | [JSON](samples/shop_categories.json) |
| ordinary | 店铺评价 / Shop ratings · `/api/v1/shopee/shop/ratings` | `country`, `page`, `shop_id`, `stars` | [JSON](samples/shop_ratings.json) |
| ordinary | 店铺优惠券 / Vouchers · `/api/v1/shopee/shop/vouchers` | `country`, `shop_id` | [JSON](samples/shop_vouchers.json) |
| ordinary | 成交商品 / Sold items · `/api/v1/shopee/shop/items` | `country`, `order`, `page`, `shop_id`, `sort_by` | [JSON](samples/shop_items.json) |
| ordinary | 商品基础详情 / Product basics · `/api/v1/shopee/product/detail` | `country`, `item_id`, `raw`, `shop_id` | [JSON](samples/product_detail.json) |
| ordinary | 相似商品 / Similar products · `/api/v1/shopee/product/similar` | `country`, `item_id`, `page`, `shop_id` | [JSON](samples/product_similar.json) |
| ordinary | 首页推荐 / Discovery · `/api/v1/shopee/homepage/daily-discover` | `country`, `page` | [JSON](samples/homepage_daily-discover.json) |
| ordinary | 限时闪购 / Flash sale · `/api/v1/shopee/flash/items` | `category_id`, `country`, `page`, `promotion_id` | [JSON](samples/flash_items.json) |
| ordinary | 类目树 / Category tree · `/api/v1/shopee/category/tree` | `country` | [JSON](samples/category_tree.json) |
| ordinary | 搜索联想 / Search hints · `/api/v1/shopee/search/hint` | `country`, `keyword` | [JSON](samples/search_hint.json) |
| ordinary | 热搜 / Trending · `/api/v1/shopee/search/trending` | `country`, `offset` | [JSON](samples/search_trending.json) |
| ordinary | 官方店铺 / Official shops · `/api/v1/shopee/official/shops` | `category`, `country`, `page` | [JSON](samples/official_shops.json) |

商品基础详情的价格/销量缺失、相似商品为空等情况均保留真实结果。不要把空结果解释为零价格或零销量。公开样例里的令牌标记不能用于真实翻页。

Missing price/sales in product basics and empty similar-product data are retained honestly. Empty data is not a verified zero price/sales value. Redacted tokens cannot be used for live pagination.
