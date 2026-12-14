# Shopee Data Toolkit

[English](README.md) | **简体中文**

**Shopee 高级接口：关键词商品搜索、店铺商品列表、类目商品列表 · 真实返回样例 · Python → JSON / CSV**

围绕三类高级接口建立选品分析流程：按关键词发现商品、查看店铺商品列表、探索指定类目的商品。Python 工具封装任务提交、状态查询、结果获取和 JSON / CSV 导出，无第三方依赖。

数据接口由 **[虾皮数据 Xiapishu](https://xiapishu.com/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit)** 提供。本项目是第三方数据服务的接入示例，与 Shopee 官方没有隶属关系。

**[查看真实数据样例](sample_data.json) · [注册并获取自己的 API Key](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#register) · [English guide](README.md)**

## 核心能力：三类高级接口

| 高级接口 | 提交地址 | 适用场景 | 真实样例 |
|---|---|---|---|
| **关键词商品搜索** | `POST /v1/jobs/search` | 指定市场和关键词，查看商品名称、价格、销量、评分等返回字段 | [搜索结果](sample_data.json) |
| **店铺商品列表** | `POST /v1/jobs/shop_products` | 查看目标店铺的商品构成；示例按销量降序查询 | [店铺商品结果](sample_shop_products.json) |
| **类目商品列表** | `POST /v1/jobs/category_items` | 指定市场和类目，探索该类目的商品数据 | [类目商品结果](sample_category_items.json) |

**提交一次任务 → 保存任务 ID → 查询状态 → 获取结果 → 导出 JSON / CSV。** 高级接口采用异步任务方式，业务端可以保存 ID，稍后再获取结果；工具也支持通过已有 ID 继续查询。

关键词搜索适合发现商品，店铺商品列表适合分析竞品店铺的商品构成，类目商品列表适合探索细分品类。可把公开商品字段接入自己的分析流程；持续监控和历史趋势分析需要自行定时采集、保存快照。

### 三类高级接口，先看真实结果

以下均为 **2026-12-14** 实际 API 响应的公开字段摘录，包含请求参数、当次完整页的商品数及前 3 条商品。观测到搜索/类目每页返回 **30 条**、店铺商品返回 **20 条**，仅代表此次样例，不承诺固定页数或可用性。

| 高级接口样例 | 实际请求条件 | 当次完整页数量 | 展示摘录 |
|---|---|---:|---:|
| [关键词搜索](sample_data.json) | 新加坡、`coffee`、第 1 页 | 30 | 3 条 |
| [店铺商品](sample_shop_products.json) | 新加坡、店铺 `303255924`、销量降序、第 1 页 | 20 | 3 条 |
| [类目商品](sample_category_items.json) | 新加坡、类目 `11012819`、第 1 页 | 30 | 3 条 |

按真实返回保留商品/店铺 ID、名称、原始展示价/原价、销量和评分等公开字段。价格保留 API 原始单位；返回展示价为 0 不代表核实为免费商品。缺失字段不补造，仓库不包含可用 API Key。

辅助普通接口样例：[店铺详情](sample_shop.json)、[8 市场类目树](sample_categories.json)。各接口的市场支持以当前文档为准；上面三类高级样例均在新加坡市场完成验证。

```bash
git clone https://github.com/noxteam-support/shopee-data-toolkit.git
cd shopee-data-toolkit
python3 shopee_data.py demo
python3 shopee_data.py --csv demo
python3 shopee_data.py --out demo-products.csv --csv demo
```

`demo` 只读仓库样例，不发送网络请求、不消耗额度。Python 3.10+ 即可运行。

## 实时查询：使用你自己的 Key

1. 到 **[xiapishu.com 注册](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#register)**。
2. 登录控制台，在 **API Keys** 页面生成自己的密钥。
3. 在本机设置环境变量。不要把真实密钥写进源码、提交到 Git，或放入网页前端。

```bash
export XIAPISHU_API_KEY='YOUR_OWN_API_KEY'
```

[.env.example](.env.example) 仅用于说明变量名；脚本不会自动加载 `.env` 文件。实时调用受服务的账户余额、额度和计费规则约束，以控制台当前说明为准。

### 高级接口快速接入：提交 → 等待 → 导出

```bash
python3 shopee_data.py --out coffee-sg.csv --csv job search \
  --params '{"country":"sg","keyword":"coffee","page":1}'

python3 shopee_data.py --out shop-products.json job shop_products \
  --params '{"country":"sg","shop_id":303255924,"by":"sales","order":"desc","page":1}'

python3 shopee_data.py --out category-products.json job category_items \
  --params '{"country":"sg","category_id":11012819,"page":1}'
```

任务 ID 会输出到标准错误。默认每 5 秒查询一次，最多等 180 秒。超时后保留 ID，继续查询原任务即可，避免重复提交：

```bash
python3 shopee_data.py --out resumed.json resume YOUR_JOB_ID --market sg --wait 180
```

程序不会自动重试创建任务或普通查询。网络中断时先检查控制台记录，避免不必要的重复计量。

Python 调用流程：

```python
from shopee_data import Client

client = Client()
job_id = client.create_job("search", {"country": "sg", "keyword": "coffee", "page": 1})
result = client.wait_job(job_id)
print(result)
```

## 辅助普通接口查询

### 查询店铺

```bash
python3 shopee_data.py call shop/base \
  --params '{"country":"br","shop_id":217167158}'
```

也可以直接在 Python 中使用：

```python
from shopee_data import Client

client = Client()  # 从 XIAPISHU_API_KEY 环境变量读取
shop = client.call("shop/detail", {"country": "br", "shop_id": 217167158})
print(shop)
```

### 查询商品并导出 CSV

```bash
python3 shopee_data.py --out product.json call product/detail \
  --params '{"country":"br","shop_id":217167158,"item_id":46268303264}'

python3 shopee_data.py --out product.csv --csv call product/detail \
  --params '{"country":"br","shop_id":217167158,"item_id":46268303264}'
```

导出包含 `market`、`shop_id`、`item_id`、`name`、`currency`、`price_raw`、`historical_sold`、`rating`。字段缺失时保留空值，不补造数据。CSV 导出适用于商品详情和高级商品列表结果。

## 可用接口

| 普通接口 | `call` 名称 |
|---|---|
| 店铺基础信息 / 详情 | `shop/base` / `shop/detail` |
| 店内分类 / 评价 / 优惠券 / 成交商品 | `shop/categories` / `shop/ratings` / `shop/vouchers` / `shop/items` |
| 商品详情 / 相似商品 | `product/detail` / `product/similar` |
| 首页推荐 / 闪购 | `homepage/daily-discover` / `flash/items` |
| 类目树 / 官方店铺 | `category/tree` / `official/shops` |
| 联想词 / 热搜词 | `search/hint` / `search/trending` |

例如，查询类目或关键词联想：

```bash
python3 shopee_data.py call category/tree --params '{"country":"tw"}'
python3 shopee_data.py call search/hint --params '{"country":"br","keyword":"livro"}'
```

普通接口支持 `--method GET`。高级任务使用 `job search`、`job shop_products`、`job category_items`。具体参数和接口级市场限制见 **[控制台接入文档](https://xiapishu.com/console/#docs)**。

市场代码：`sg` 新加坡、`my` 马来西亚、`th` 泰国、`vn` 越南、`id` 印度尼西亚、`ph` 菲律宾、`tw` 台湾、`br` 巴西。市场级类目查询通过，不等于每个接口都支持全部市场。

## 返回结构与使用注意

- 普通接口通常返回 `{"status":"ok","data":...}`；部分底层响应仍有一层 `data`。代码保留真实结构。
- **价格保留原始单位**：`price_raw` 不直接标成元、美元或当地货币金额。不同接口展示价、促销价和原价可能不同，先确认字段语义再换算。
- 示例中确实有 `price_raw=0`，这是返回的促销展示值，不表示已经验证商品可以免费购买。
- 相似商品允许空结果；不能因为 HTTP 200 就认定一定有推荐商品。
- 本次样例中，高级搜索和分类任务每页返回 30 条，店铺任务返回 20 条。不要写死统一页大小；页码范围为 1–10，以实时接口为准。
- 本次热搜词 `limit=1` 与 `limit=3` 均返回 35 条。需要固定长度时由客户端显式切片，并核对当前服务行为。
- 同步接口常见错误包括 400 参数错误、401 鉴权失败、402 余额不足、429 限流、502/504 上游失败。以最新文档为准。
- 输出文件采用“只创建、不覆盖”，避免误删已有研究结果。CSV 文本字段做公式前缀处理。

## 验证记录

2026-12-14 对生产 API 完成了正常样例调用：14 个普通接口返回 HTTP 200；3 类高级任务完成提交、轮询及结果获取；8 个市场类目树有返回。普通查询样例耗时约 2.4–11 秒，3 类任务的观测周期约 12–24 秒。

这是单次小样本验证，不是性能或可用性保证。未完成所有市场/参数组合、压力或完整计费验证。本仓库仅发布筛选后的公开数据摘录。

命令行帮助支持中英文：

```bash
python3 shopee_data.py --lang en --help
python3 shopee_data.py --lang zh-CN --help
python3 shopee_data.py --lang zh-CN --csv demo
```

API标识和返回字段保留原名，服务端错误详情可能保留原文。

运行离线测试，不需要 API Key：

```bash
python3 -m unittest -v
```

若 macOS Python 报 `CERTIFICATE_VERIFY_FAILED`，修复当前 Python 的 CA 证书配置，例如运行 Python 安装包附带的 `Install Certificates.command`。保持证书验证启用。

## 反馈与许可

示例程序问题请提 Issue，并附脱敏后的接口路径、参数和错误信息，**不要提供真实 API Key**。账户、额度和数据服务问题请通过 [虾皮数据控制台](https://xiapishu.com/console/) 联系服务方。

代码使用 [MIT License](LICENSE)。样例数据的使用仍应尊重数据来源的适用条款；不收集买家个人资料。
