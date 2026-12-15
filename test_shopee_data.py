"""Offline regression tests; never access a live account or consume API credits."""

import contextlib
import io
import json
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import Mock, patch

from shopee_data import APIError, Client, csv_text, main, make_parser, next_page_params, product_rows


class LanguageTests(unittest.TestCase):
    def test_help_is_available_in_both_languages(self):
        self.assertIn("帮助语言", make_parser("zh-CN").format_help())
        self.assertIn("Help language", make_parser("en").format_help())

    def test_chinese_demo_runs_without_credentials(self):
        output = io.StringIO()
        with patch.dict(os.environ, {}, clear=True), patch("sys.argv", ["shopee_data.py", "--lang", "zh-CN", "demo"]), contextlib.redirect_stdout(output):
            self.assertEqual(main(), 0)
        self.assertEqual(json.loads(output.getvalue())["market"], "sg")


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.client = Client("test-only-not-a-live-credential")

    def test_missing_key_does_not_make_a_request(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                Client()

    def test_request_keeps_key_in_header_and_preserves_unicode(self):
        response = Mock()
        response.read.return_value = b'{"status":"ok","data":{}}'
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        self.client._opener.open = Mock(return_value=response)
        result = self.client.call("search/hint", {"country": "tw", "keyword": "咖啡"}, "GET")
        request = self.client._opener.open.call_args.args[0]
        self.assertNotIn(self.client._key, request.full_url)
        self.assertEqual(request.get_header("X-api-key"), self.client._key)
        self.assertIn("%E5%92%96%E5%95%A1", request.full_url)
        self.assertEqual(result["status"], "ok")

    def test_rejected_request_is_not_retried(self):
        self.client._opener.open = Mock(side_effect=urllib.error.HTTPError(
            "https://multiapi.xiapishu.com", 429, "Limited", {"Retry-After": "5"}, io.BytesIO(b"")))
        with self.assertRaisesRegex(APIError, "429"):
            self.client.call("category/tree", {"country": "sg"})
        self.assertEqual(self.client._opener.open.call_count, 1)

    def test_invalid_endpoint_or_market_is_rejected_locally(self):
        with self.assertRaises(ValueError):
            self.client.call("../../elsewhere", {"country": "sg"})
        with self.assertRaises(ValueError):
            self.client.call("category/tree", {"country": "unsupported"})

    def test_malformed_json_is_actionable(self):
        response = Mock()
        response.read.return_value = b"<html>Temporary issue</html>"
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        self.client._opener.open = Mock(return_value=response)
        with self.assertRaisesRegex(APIError, "non-JSON"):
            self.client.call("category/tree", {"country": "sg"})

    def test_job_polling_uses_existing_id_and_fetches_result(self):
        expected = {"status": "ok", "data": {"items": []}}
        with patch.object(self.client, "_request", side_effect=[
            {"status": "queued"}, {"status": "done"}, expected,
        ]) as request, patch("shopee_data.time.sleep"):
            self.assertEqual(self.client.wait_job("xiapishu-unit-test"), expected)
            self.assertTrue(all(call.args[0] == "GET" for call in request.call_args_list))
            self.assertTrue(request.call_args_list[-1].args[1].endswith("/result"))

    def test_failed_task_stops_polling(self):
        with patch.object(self.client, "_request", return_value={"status": "failed"}) as request:
            with self.assertRaisesRegex(APIError, "failed"):
                self.client.wait_job("xiapishu-unit-test")
            request.assert_called_once()

    def test_status_object_is_not_accepted_as_product_data(self):
        with patch.object(self.client, "_request", side_effect=[{"status": "done"}, {"status": "done", "result": "/v1/jobs/task-test/result"}]):
            with self.assertRaisesRegex(APIError, "product list"):
                self.client.wait_job("task-test")

    def test_observed_empty_category_result_is_preserved(self):
        result = {"status": "ok", "data": {"batch_size": 0, "total_count": 0, "nomore": True}}
        with patch.object(self.client, "_request", side_effect=[{"status": "done"}, result]):
            self.assertEqual(self.client.wait_job("task-test"), result)

    def test_timeout_preserves_job_id_for_resume(self):
        with patch("shopee_data.time.monotonic", side_effect=[0, 2]):
            with self.assertRaisesRegex(TimeoutError, "xiapishu-unit-test"):
                self.client.wait_job("xiapishu-unit-test", max_wait=1)

    def test_page_limit_prevents_invalid_task_submission(self):
        with self.assertRaises(ValueError):
            self.client.create_job("search", {"country": "sg", "page": 11})

    def test_unknown_parameters_do_not_send_a_paid_request(self):
        with patch.object(self.client, "_request") as request:
            with self.assertRaisesRegex(ValueError, "per_page"):
                self.client.call("shop/items", {"country": "sg", "shop_id": 1, "per_page": 3})
            with self.assertRaisesRegex(ValueError, "page_token"):
                self.client.create_job("search", {"country": "sg", "keyword": "coffee", "page": 2})
            request.assert_not_called()

    def test_page_token_is_sent_unchanged(self):
        params = {"country": "sg", "keyword": "coffee", "page": 2, "page_token": "opaque+/=token"}
        with patch.object(self.client, "_request", return_value={"job_id": "task-test"}) as request:
            self.assertEqual(self.client.create_job("search", params), "task-test")
            self.assertEqual(request.call_args.args[2]["page_token"], "opaque+/=token")

    def test_raw_get_uses_lowercase_json_boolean(self):
        response = Mock()
        response.read.return_value = b'{"status":"ok","data":{}}'
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        self.client._opener.open = Mock(return_value=response)
        self.client.call("product/detail", {"country": "br", "shop_id": 1, "item_id": 2, "raw": True}, "GET")
        self.assertIn("raw=true", self.client._opener.open.call_args.args[0].full_url)

    def test_failed_job_response_preserves_job_context(self):
        response = Mock()
        response.read.return_value = b'{"status":"failed"}'
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        self.client._opener.open = Mock(return_value=response)
        with self.assertRaisesRegex(APIError, "task-test: failed"):
            self.client.wait_job("task-test")


class PaginationTests(unittest.TestCase):
    def test_next_page_preserves_query_and_opaque_token(self):
        params = {"country": "sg", "keyword": "coffee", "page": 1}
        following = next_page_params("search", params, {"data": {"items": [{}], "page_token": "token"}})
        self.assertEqual(following, {**params, "page": 2, "page_token": "token"})
        self.assertEqual(params["page"], 1)

    def test_later_pages_can_reuse_the_first_page_token(self):
        params = {"country": "sg", "category_id": 123, "page": 2, "page_token": "token"}
        following = next_page_params("category_items", params, {"data": {"items": [{}], "page_token": "different-result-token"}})
        self.assertEqual(following["page_token"], "token")
        self.assertEqual(following["page"], 3)

    def test_shop_pages_need_no_token(self):
        params = {"country": "sg", "shop_id": 123}
        self.assertEqual(next_page_params("shop_products", params, {"data": {"items": [{}]}})["page"], 2)

    def test_exhausted_or_last_page_stops(self):
        for params, data in [({"page": 10, "page_token": "token"}, {"items": [{}]}), ({}, {"items": []}), ({}, {"items": [{}], "nomore": True})]:
            self.assertIsNone(next_page_params("search", {"country": "sg", "keyword": "coffee", **params}, {"data": data}))

    def test_missing_result_token_is_actionable(self):
        with self.assertRaisesRegex(ValueError, "page_token"):
            next_page_params("search", {"country": "sg", "keyword": "coffee"}, {"data": {"items": [{}]}})

    def test_empty_result_without_items_stops_pagination(self):
        result = {"status": "ok", "data": {"batch_size": 0, "total_count": 0, "nomore": True}}
        self.assertIsNone(next_page_params("category_items", {"country": "tw", "category_id": 11040766}, result))


class ExportTests(unittest.TestCase):
    def test_real_excerpt_normalizes_without_losing_zero_price(self):
        sample = json.loads(Path(__file__).with_name("sample_data.json").read_text())
        rows = product_rows(sample, "sg")
        self.assertEqual(len(rows), 3)
        self.assertTrue(rows[0]["name"])
        zero = product_rows({"data": {"items": [{"name": "Zero display price", "price": 0}]}}, "sg")
        self.assertEqual(zero[0]["price_raw"], 0)

    def test_new_product_detail_title_and_ids_without_fabricated_price(self):
        rows = product_rows({"data": {"item": {"item_id": 123, "shop_id": 456, "title": "Example", "currency": "BRL"}}}, "br")
        self.assertEqual((rows[0]["item_id"], rows[0]["shop_id"], rows[0]["name"]), (123, 456, "Example"))
        self.assertIsNone(rows[0]["price_raw"])
        self.assertIsNone(rows[0]["historical_sold"])

    def test_csv_neutralizes_formula_text(self):
        text = csv_text([{"name": "=SUM(1,2)", "price_raw": 0}])
        self.assertIn("'=SUM", text)
        self.assertIn(",0,", text)

    def test_empty_recommendations_are_not_invented(self):
        self.assertEqual(product_rows({"data": {"similar_result": None}}, "br"), [])

    def test_demo_requires_no_network_or_key(self):
        with patch.dict(os.environ, {}, clear=True), patch("sys.argv", ["shopee_data.py", "demo"]), contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(), 0)
            self.assertEqual(json.loads(output.getvalue())["status"], "ok")

    def test_output_does_not_overwrite_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "existing.json"
            target.write_text("keep")
            with patch("sys.argv", ["shopee_data.py", "--out", str(target), "demo"]), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(), 1)
            self.assertEqual(target.read_text(), "keep")

    def test_existing_output_does_not_start_a_paid_request(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "existing.json"
            target.write_text("keep")
            with patch("sys.argv", ["shopee_data.py", "--out", str(target), "job", "search", "--params", '{"country":"sg","keyword":"coffee"}']), patch("shopee_data.Client") as client, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(), 1)
                client.assert_not_called()

    def test_params_file_preserves_opaque_token(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "params.json"
            params = {"country": "sg", "keyword": "coffee", "page": 2, "page_token": "opaque+/="}
            source.write_text(json.dumps(params), encoding="utf-8")
            with patch("sys.argv", ["shopee_data.py", "job", "search", "--params-file", str(source)]), patch("shopee_data.Client") as factory, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                client = factory.return_value
                client.create_job.return_value = "task-test"
                client.wait_job.return_value = {"status": "ok", "data": {"items": []}}
                self.assertEqual(main(), 0)
                client.create_job.assert_called_once_with("search", params)

    def test_raw_csv_is_rejected_before_paid_request(self):
        args = ["shopee_data.py", "--csv", "call", "product/detail", "--params", '{"country":"br","shop_id":1,"item_id":2,"raw":true}']
        with patch("sys.argv", args), patch("shopee_data.Client") as factory, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(), 1)
            factory.return_value.call.assert_not_called()


if __name__ == "__main__":
    unittest.main()
