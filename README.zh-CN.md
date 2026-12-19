# Shopee Data Toolkit

[English](README.md) | **简体中文**

**Shopee 高级接口：关键词商品搜索、店铺商品列表、类目商品列表 · 真实返回样例 · Python → JSON / CSV**

围绕三类高级接口建立选品分析流程：按关键词发现商品、查看店铺商品列表、探索指定类目的商品。Python 工具封装任务提交、状态查询、结果获取和 JSON / CSV 导出，无第三方依赖。

数据接口由 **[虾皮数据 Xiapishu](https://xiapishu.com/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit)** 提供。本项目是第三方数据服务的接入示例，与 Shopee 官方没有隶属关系。

**[查看真实数据样例](sample_data.json) · [在虾皮书试用](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#register) · [在 Apify 试跑](https://apify.com/noxteam/shopee-search-scraper/examples) · [Telegram 联系我们](https://t.me/xiapishu_support)**

## 选择试用平台

| 平台 | 如何开始 |
|---|---|
| **虾皮书官网** | [注册 xiapishu.com](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#register) 后可试用实时接口，并生成自己的 API Key，用于下方 Python 示例或接入自己的系统。 |
| **Apify** | 登录 Apify 后可运行[高级版](https://apify.com/noxteam/shopee-search-scraper)查询关键词、店铺和类目商品，或运行[基础版](https://apify.com/noxteam/shopee-basic-api)查询商品详情、店铺资料和评价。可直接用[高级版预填示例](https://apify.com/noxteam/shopee-search-scraper/examples)试跑。用量和计费由 Apify 管理，客户无需提供虾皮书 API Key 或 Shopee Cookie。 |

## 在 Apify 调用新版高级 Actor

可以直接打开 [Apify 的三个预填任务](https://apify.com/noxteam/shopee-search-scraper/examples)，也可以在本地将 `APIFY_TOKEN` 设为自己的 Apify API Token，再运行下方任一示例。每次调用取一页，返回 JSON 数组，每件商品一行。价格使用当地货币单位。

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

关键词搜索和类目商品查询第 2–10 页时，从第 1 页的 **Run summary** 复制 `pageToken`，保持市场和关键词或类目一致，并通过 `page_token` 传入。店铺商品只需修改页码。同步接口返回商品行，API 客户端也可从该次运行的默认键值存储中读取 `OUTPUT`，获取运行摘要和分页令牌。参见 [Actor 参数说明](https://apify.com/noxteam/shopee-search-scraper/input-schema)和 [Apify 定价](https://apify.com/noxteam/shopee-search-scraper/pricing)。

## 直连虾皮书的三类高级接口

| 高级接口 | 提交地址 | 适用场景 | 真实样例 |
|---|---|---|---|
| **关键词商品搜索** | `POST /v1/jobs/search` | 指定市场和关键词，查看商品名称、价格、销量、评分等返回字段 | [搜索结果](sample_data.json) |
| **店铺商品列表** | `POST /v1/jobs/shop_products` | 查看目标店铺的商品构成；示例按销量降序查询 | [店铺商品结果](sample_shop_products.json) |
| **类目商品列表** | `POST /v1/jobs/category_items` | 指定市场和类目，探索该类目的商品数据 | [类目商品结果](sample_category_items.json) |

**提交一次任务 → 保存任务 ID → 查询状态 → 获取结果 → 导出 JSON / CSV。** 高级接口采用异步任务方式，业务端可以保存 ID，稍后再获取结果；工具也支持通过已有 ID 继续查询。

关键词搜索适合发现商品，店铺商品列表适合分析竞品店铺的商品构成，类目商品列表适合探索细分品类。可把公开商品字段接入自己的分析流程；持续监控和历史趋势分析需要自行定时采集、保存快照。

### 三类高级接口，先看真实结果

以下为 **2026-12-15** 实际 API 响应的公开字段摘录，包含请求参数、当次返回数量及前 3 条商品。**高级接口通常每页返回 20–30 条，实际数量视市场、接口及查询结果而定；结果不足时可能少于 20 条或为空。** `limit` 参数会被忽略，下表保留各样例的实际返回数量。

| 高级接口样例 | 实际请求条件 | 当次完整页数量 | 展示摘录 |
|---|---|---:|---:|
| [关键词搜索](sample_data.json) | 新加坡、`coffee`、第 1 页 | 30 | 3 条 |
| [店铺商品](sample_shop_products.json) | 新加坡、店铺 `303255924`、销量降序、第 1 页 | 20 | 3 条 |
| [类目商品](sample_category_items.json) | 新加坡、类目 `11012819`、第 1 页 | 30 | 3 条 |

按真实返回保留商品/店铺 ID、名称、原始展示价/原价、销量和评分等公开字段。价格保留 API 原始单位；返回展示价为 0 不代表核实为免费商品。缺失字段不补造，仓库不包含可用 API Key。

辅助普通接口样例：[店铺详情](sample_shop.json)、[8 市场类目树](sample_categories.json)。各接口的市场支持以当前文档为准；上面三类高级样例均在新加坡验证，印尼搜索与类目页也均实测返回 20 条。另已补齐 [17 个接口的真实样例索引](SAMPLES.md)。各市场三类高级接口分别请求第 1 页的结果见 [8 市场实际条数表](MARKET_COUNTS.md)，同时列出不足一页的情况。

#### 关键词搜索的销量和价格字段

以下路径相对于[关键词搜索样例](sample_data.json)中每件商品的 `item_data` 对象。

| 字段 | 含义 | 样例第一件商品 |
|---|---|---:|
| `item_card_display_sold_count.monthly_sold_count` | Shopee 返回的月销量 | 1309 |
| `item_card_display_sold_count.historical_sold_count` | Shopee 返回的历史销量 | 2278 |
| `item_card_display_price.original_price` | 折前原价，保留 API 原始单位 | 698000 |
| `item_card_display_price.price` | 展示价，保留 API 原始单位 | 0 |

分析时分别保留月销量、历史销量、折前原价和展示价。需要全部四个字段时请读取原始 JSON。工具自带的 CSV 导出包含历史销量及原始展示价。

需要用自己的 API Key 试跑关键词搜索时，可在[虾皮书开发者控制台](https://xiapishu.com/console/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit#docs)查看调用步骤。[关键词搜索字段说明](https://xiapishu.com/data/?utm_source=github&utm_medium=readme&utm_campaign=shopee-data-toolkit)列出了请求参数和返回样例。也可以直接[在 Apify 打开预填任务](https://apify.com/noxteam/shopee-search-scraper/examples)。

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

虾皮书会保留已完成的任务结果 7 天。如需长期使用，请及时将结果保存到本地。

### 翻页：原样回传第 1 页的令牌

页码范围 1–10。**搜索和类目商品从第 2 页起必须传 `page_token`**。保存第 1 页返回的 `data.page_token`，后续使用相同市场、关键词/类目等查询条件并原样传回；店铺商品翻页不需要令牌。缺少令牌返回 400。文档说明过期令牌仍可能返回结果并正常扣费，令牌存在不保证结果的新鲜度。

以下示例最多提交两页任务，每次提交都可能消耗额度：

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

`next_page_params` 只生成参数，不发请求；第 10 页、空列表或 `nomore=true` 时停止，后续页保留最初的第 1 页令牌。令牌不能替换成任务 ID，也不能使用仓库样例里的脱敏标记。保存好的参数对象可用 `job search --params-file next-page.json` 读取，普通 `call` 也支持 `--params-file`。

文档说明结果保留 7 天；每账号最多 5 并发、每分钟 120 次请求。使用高级赠送次数时，同一时间只能运行 1 个任务，请顺序执行示例。当前文档价格为普通 $1.5/1,000 次、高级 $9.8/1,000 次，赠送次数分开计算；失败高级任务自动退款，具体扣费和退款以控制台为准，本项目不代替账单核对。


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

默认商品详情为 `data.item`，主要字段是 `item_id`、`shop_id`、`title`，也可能保留旧名称别名。**商品基础详情不提供可用的价格和销量**，相应 CSV 单元格保留空值；需要价格/销量时查看高级商品列表返回。

商品参数加 `"raw":true` 可返回完整原始页面状态对象，结构与默认商品详情不同，使用 JSON 输出，不能直接导出商品 CSV。

导出包含 `market`、`shop_id`、`item_id`、`name`、`currency`、`price_raw`、`historical_sold`、`rating`。字段缺失时保留空值，不补造数据。CSV 导出适用于商品详情和高级商品列表结果。

## 接口参数与全部样例

[完整中英文样例索引](SAMPLES.md) 覆盖 **14 个普通接口和 3 个高级接口**；参数白名单见 [api_contract.json](api_contract.json)。未知参数在服务端返回 400，客户端会在发请求前拦截。删除旧示例中的 `per_page`；热搜 `search/trending` 只接收 `country`、`offset`，不接收 `limit`。高级接口的 `limit` 被服务端忽略，客户端要求省略。台湾 `tw` 当前暂不支持 `shop/ratings` 和 `shop/items`。

```bash
python3 shopee_data.py call category/tree --params '{"country":"tw"}'
python3 shopee_data.py call search/hint --params '{"country":"br","keyword":"livro"}'
python3 shopee_data.py call search/trending --params '{"country":"br","offset":0}'
```

普通接口支持 `--method GET`；客户端用 `X-API-Key` 请求头，服务端也支持 Bearer 鉴权。具体参数以 [控制台文档](https://xiapishu.com/console/#docs) 和 [字段列表](https://xiapishu.com/data/) 为准。

市场代码：`sg` 新加坡、`my` 马来西亚、`th` 泰国、`vn` 越南、`id` 印尼、`ph` 菲律宾、`tw` 台湾、`br` 巴西。类目树验证通过不等于每个接口都支持全部市场。

## 返回结构与使用注意

- 普通接口通常返回 `{"status":"ok","data":...}`；部分底层响应仍有一层 `data`。代码保留真实结构。
- **价格保留原始单位**：字段文档说明整型价格通常为实际金额 × 100000，`price_raw` 不自动换算。确认字段和币种后再计算；展示价、原价和促销价可能不同。
- 展示价为 0 不代表已经核实为免费商品；商品基础详情缺少的价格/销量保留为空。
- 相似商品允许空结果；不能因为 HTTP 200 就认定一定有推荐商品。
- 文档说明普通接口 200/404 扣费、400 参数错误不扣费；其他错误包括 401 鉴权失败、402 余额不足、429 限流和上游/网关失败。404 不是免费重试信号，客户端不自动重试。
- 输出文件采用“只创建、不覆盖”，避免误删已有研究结果。CSV 文本字段做公式前缀处理。

## 验证记录

[最新核查报告](VALIDATION.md) 记录了 2026-12-15 的验证：14 个普通接口、3 类高级任务、搜索/类目令牌翻页、店铺第 2 页、印尼 20 条页面及 8 市场类目树。出现过临时网关错误，显式重查后恢复。成功但为空的结果会保留记录，不据此承诺可用性、全部市场参数组合、性能或计费正确性。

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

接口接入、数据需求或字段定制咨询，可联系 **[Telegram：@xiapishu_support](https://t.me/xiapishu_support)**。

代码使用 [MIT License](LICENSE)。样例数据的使用仍应尊重数据来源的适用条款；不收集买家个人资料。
