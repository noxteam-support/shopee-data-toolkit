"""Shopee data examples powered by Xiapishu. Python 3.10+, standard library only."""

import argparse
import csv
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_BASE = "https://multiapi.xiapishu.com"
MARKETS = {"br", "sg", "tw", "my", "th", "vn", "id", "ph"}
ENDPOINTS = {
    "shop/base", "shop/detail", "shop/categories", "shop/ratings",
    "shop/vouchers", "shop/items", "product/detail", "product/similar",
    "homepage/daily-discover", "flash/items", "category/tree",
    "search/hint", "search/trending", "official/shops",
}
JOBS = {"search", "shop_products", "category_items"}
MAX_RESPONSE_BYTES = 16 * 1024 * 1024
CSV_FIELDS = ["market", "shop_id", "item_id", "name", "currency", "price_raw", "historical_sold", "rating"]


class APIError(RuntimeError):
    """A rejected request, invalid response or failed offline task."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Keep authentication headers on the configured API origin."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Client:
    """Small synchronous client with explicit timeouts and no paid-request retries."""

    def __init__(self, api_key: str | None = None, timeout: float = 60):
        self._key = api_key or os.environ.get("XIAPISHU_API_KEY", "")
        if not self._key or any(char.isspace() for char in self._key):
            raise ValueError("Set XIAPISHU_API_KEY to your own key from https://xiapishu.com/console/")
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        self.timeout = timeout
        self._opener = urllib.request.build_opener(NoRedirect())

    def _request(self, method: str, path: str, params: dict | None = None, timeout: float | None = None) -> dict:
        if not re.fullmatch(r"/(?:api/v1/shopee/[a-z/-]+|v1/jobs/[A-Za-z0-9_/-]+)", path):
            raise ValueError("Unsupported API path")
        params = params or {}
        url = API_BASE + path
        headers = {"X-API-Key": self._key, "Accept": "application/json", "User-Agent": "shopee-data-toolkit/0.1"}
        body = None
        if method == "GET":
            url += "?" + urllib.parse.urlencode(params) if params else ""
        else:
            headers["Content-Type"] = "application/json"
            body = json.dumps(params).encode("utf-8")
        request = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with self._opener.open(request, timeout=timeout or self.timeout) as response:
                payload = response.read(MAX_RESPONSE_BYTES + 1)
        except urllib.error.HTTPError as error:
            status = error.code
            retry_after = error.headers.get("Retry-After")
            error.close()
            message = f"HTTP {status}: request rejected; check parameters, account balance and service status."
            if retry_after:
                message += f" Retry-After: {retry_after}."
            raise APIError(message) from None
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise APIError(str(error).replace(self._key, "[REDACTED]")) from None
        if len(payload) > MAX_RESPONSE_BYTES:
            raise APIError("Response exceeds the 16 MiB example-client limit")
        try:
            result = json.loads(payload)
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise APIError("API returned a non-JSON response") from None
        if not isinstance(result, dict):
            raise APIError("Expected a JSON object")
        if result.get("status") in {"error", "failed"}:
            raise APIError("API reported failure; inspect the service documentation or dashboard")
        return result

    def call(self, endpoint: str, params: dict, method: str = "POST") -> dict:
        """Call one of the 14 documented ordinary endpoints."""
        if endpoint not in ENDPOINTS:
            raise ValueError("Unknown endpoint: " + endpoint)
        if method not in {"GET", "POST"}:
            raise ValueError("method must be GET or POST")
        if params.get("country") not in MARKETS:
            raise ValueError("country must be one of: " + ", ".join(sorted(MARKETS)))
        return self._request(method, "/api/v1/shopee/" + endpoint, params)

    def create_job(self, kind: str, params: dict) -> str:
        """Submit exactly once; ambiguous network errors are never retried."""
        if kind not in JOBS or params.get("country") not in MARKETS:
            raise ValueError("Unsupported task or market")
        page = params.get("page", 1)
        if isinstance(page, bool) or not isinstance(page, int) or not 1 <= page <= 10:
            raise ValueError("page must be an integer from 1 to 10")
        result = self._request("POST", "/v1/jobs/" + kind, params)
        job_id = result.get("job_id")
        if not isinstance(job_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", job_id):
            raise APIError("Task response did not contain a valid job_id")
        return job_id

    def wait_job(self, job_id: str, max_wait: float = 180, interval: float = 5) -> dict:
        """Wait for a task and retrieve results, with a bounded polling window."""
        if not re.fullmatch(r"[A-Za-z0-9_-]+", job_id):
            raise ValueError("Invalid job_id")
        if max_wait <= 0 or interval < 1:
            raise ValueError("max_wait must be positive; interval must be at least 1 second")
        deadline = time.monotonic() + max_wait
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"Task {job_id} is still pending; keep this ID and check it later")
            result = self._request("GET", "/v1/jobs/" + job_id, timeout=min(self.timeout, remaining))
            state = result.get("data", result)
            status = state.get("status") if isinstance(state, dict) else None
            if status == "done":
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError(f"Task {job_id} completed; retrieve its result later")
                return self._request("GET", "/v1/jobs/" + job_id + "/result", timeout=min(self.timeout, remaining))
            if status in {"failed", "cancelled", "expired"}:
                raise APIError(f"Task {job_id}: {status}")
            if status not in {"accepted", "queued", "running"}:
                raise APIError(f"Task {job_id}: unexpected status")
            time.sleep(min(interval, max(0, deadline - time.monotonic())))


def product_rows(result: dict, market: str) -> list[dict]:
    """Normalize selected fields from ordinary product or advanced list results."""
    data = result.get("data", {})
    if not isinstance(data, dict):
        return []
    entries = data.get("items")
    if entries is None and isinstance(data.get("item"), dict):
        entries = [data["item"]]
    if not isinstance(entries, list):
        return []
    rows = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        item = entry.get("item_data", entry)
        asset = entry.get("item_card_displayed_asset", {})
        if not isinstance(item, dict) or not isinstance(asset, dict):
            continue
        price = item.get("item_card_display_price", {})
        sold = item.get("item_card_display_sold_count", {})
        rating = item.get("item_rating", {})
        price = price if isinstance(price, dict) else {}
        sold = sold if isinstance(sold, dict) else {}
        rating = rating if isinstance(rating, dict) else {}
        rows.append({
            "market": market, "shop_id": entry.get("shopid", item.get("shopid")),
            "item_id": entry.get("itemid", item.get("itemid")),
            "name": asset.get("name", item.get("name", "")),
            "currency": item.get("currency", ""),
            "price_raw": price.get("price", item.get("price")),
            "historical_sold": sold.get("historical_sold_count", item.get("historical_sold")),
            "rating": rating.get("rating_star"),
        })
    return rows


def csv_text(rows: list[dict]) -> str:
    """Export spreadsheet-safe cells; preserve raw price units and zero values."""
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
    writer.writeheader()
    for row in rows:
        safe = {}
        for key in CSV_FIELDS:
            value = row.get(key)
            if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                value = "'" + value
            safe[key] = value
        writer.writerow(safe)
    return stream.getvalue()


def make_parser(lang: str = "en") -> argparse.ArgumentParser:
    """Build the example CLI."""
    zh = lang == "zh-CN"
    def text(english: str, chinese: str) -> str:
        return chinese if zh else english
    parser = argparse.ArgumentParser(description=text(__doc__, "Shopee 商品与店铺数据示例，由虾皮数据提供接口。"))
    parser.add_argument("--lang", choices=["en", "zh-CN"], default=lang, help=text("Help language", "帮助语言"))
    parser.add_argument("--out", type=Path, help=text("Write a NEW local file; never overwrite", "写入新文件，不覆盖已有文件"))
    parser.add_argument("--csv", action="store_true", help=text("Export selected product fields as CSV", "将选定商品字段导出为CSV"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help=text("Read real-data excerpts; no key or network required", "读取真实数据摘录，不需要密钥或网络"))
    call = commands.add_parser("call", help=text("Query an ordinary endpoint", "调用普通接口"))
    call.add_argument("endpoint", choices=sorted(ENDPOINTS))
    call.add_argument("--params", required=True, help=text("JSON parameters including country", "JSON格式参数，包含country市场代码"))
    call.add_argument("--method", choices=["GET", "POST"], default="POST")
    job = commands.add_parser("job", help=text("Submit an offline task and wait for results", "提交高级离线任务并等待结果"))
    job.add_argument("kind", choices=sorted(JOBS))
    job.add_argument("--params", required=True)
    job.add_argument("--wait", type=float, default=180)
    resume = commands.add_parser("resume", help=text("Poll an existing job without submitting another", "继续查询已有任务，不重新提交"))
    resume.add_argument("job_id")
    resume.add_argument("--market", choices=sorted(MARKETS), required=True)
    resume.add_argument("--wait", type=float, default=180)
    return parser


def main() -> int:
    """Run examples without placing credentials in command arguments or output."""
    language = argparse.ArgumentParser(add_help=False)
    language.add_argument("--lang", choices=["en", "zh-CN"], default="en")
    known, _ = language.parse_known_args()
    args = make_parser(known.lang).parse_args()
    try:
        if args.out and args.out.exists():
            raise FileExistsError("Output file already exists; choose a new path")
        if args.command in {"job", "resume"} and args.wait <= 0:
            raise ValueError("--wait must be positive")
        if args.command == "demo":
            result = json.loads(Path(__file__).with_name("sample_data.json").read_text(encoding="utf-8"))
            market = result["market"]
        else:
            client = Client()
            if args.command == "resume":
                market = args.market
                result = client.wait_job(args.job_id, max_wait=args.wait)
            else:
                params = json.loads(args.params)
                if not isinstance(params, dict):
                    raise ValueError("--params must be a JSON object")
                market = params.get("country", "")
                if args.command == "call":
                    result = client.call(args.endpoint, params, args.method)
                else:
                    job_id = client.create_job(args.kind, params)
                    print(("任务已提交: " if args.lang == "zh-CN" else "Submitted job: ") + job_id, file=sys.stderr)
                    result = client.wait_job(job_id, max_wait=args.wait)
        output = csv_text(product_rows(result, market)) if args.csv else json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        key = os.environ.get("XIAPISHU_API_KEY", "")
        if key:
            output = output.replace(key, "[REDACTED]")
        if args.out:
            descriptor = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(output)
        else:
            print(output, end="")
        return 0
    except (APIError, ValueError, OSError, TimeoutError) as error:
        message = str(error)
        key = os.environ.get("XIAPISHU_API_KEY", "")
        prefix = "错误（服务错误详情保留原文）: " if args.lang == "zh-CN" else "Error: "
        print(prefix + (message.replace(key, "[REDACTED]") if key else message), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
