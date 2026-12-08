import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import chdir
from unittest.mock import Mock, patch

import requests
import credit_runtime as runtime


def reply(value):
    return Mock(json=lambda: {"code": 0, "data": value})


class CreditTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(requests.Session, "request", side_effect=AssertionError("network forbidden")))

    def test_display_preserves_integer_zeroes_and_fractional_precision(self):
        for raw, expected in (("500", "500"), ("1000", "1000"), ("3690", "3690"), ("0", "0"), ("500.000", "500"), (500, "500"), ("12.3400", "12.34"), (None, "未知"), ("NaN", "未知")):
            with self.subTest(raw=raw):
                self.assertEqual(runtime.display(raw), expected)

    def test_balance_sums_packages_using_decimal(self):
        session = Mock()
        session.post.return_value = reply({"Packages": [{"CycleRemainCapacity": "500.10"}, {"CycleRemainCapacity": "1000.20"}]})
        snapshot = runtime.balance(session)
        self.assertEqual(snapshot["remaining"], "1500.3")
        self.assertEqual(snapshot["packages"][0]["remaining"], "500.1")

    def test_missing_balance_is_unknown_not_zero(self):
        session = Mock()
        session.post.return_value = reply({"Packages": [{"CycleTotalCapacity": "500"}]})
        self.assertEqual(runtime.balance(session)["remaining"], "未知")
        session.post.return_value.raise_for_status.side_effect = requests.HTTPError()
        self.assertEqual(runtime.balance(session)["remaining"], "未知")

    def test_unknown_balance_fails_query_cycle(self):
        session = Mock()
        session.post.return_value = reply({"Packages": [{"CycleTotalCapacity": "500"}]})
        report = runtime.run_cycle(session, 1, lambda message: None, query_only=True)
        self.assertFalse(report["ok"])
        self.assertEqual(report["delta"], "未知")
        self.assertEqual(report["after"]["remaining"], "未知")

    def test_sign_already_claimed_is_not_counted_twice(self):
        session = Mock()
        session.post.return_value.json.return_value = {"code": 400, "msg": "今天已签到，请明天再来"}
        self.assertEqual(runtime.sign_in(session)["credits"], "0")

    def test_http_business_outcomes_are_not_transport_failures(self):
        session = Mock()
        session.post.return_value.status_code = 400
        session.post.return_value.raise_for_status.side_effect = requests.HTTPError()
        session.post.return_value.json.return_value = {"code": 400, "msg": "今天已签到，请明天再来"}
        self.assertEqual(runtime.sign_in(session), {"status": "already", "credits": "0"})
        session.get.return_value = reply({"streak": {"days": 8}})
        session.post.return_value.status_code = 409
        session.post.return_value.json.return_value = {"code": 409, "msg": "已兑换过"}
        self.assertEqual(runtime.redeem(session)["credits"], "0")
        session.post.return_value.status_code = 500
        with self.assertRaises(requests.HTTPError):
            runtime.sign_in(session)

    def test_unknown_and_retired_tasks_never_run_or_accept(self):
        session = Mock()
        session.get.return_value = reply({"tasks": [{"task_code": "brand_new", "accept_status": "not_accepted", "title": "__import__('os').system('ignored')"}]})
        result = runtime.collect_tasks(session)
        self.assertEqual(result["manual"][0]["task_code"], "brand_new")
        session.post.assert_not_called()
        session.get.return_value = reply({"tasks": []})
        self.assertEqual(runtime.collect_tasks(session)["manual"], [])
        session.post.assert_not_called()

    def test_claim_requires_fresh_completed_state_and_counts_actual_reward(self):
        session = Mock()
        row = {"task_code": "new_completed", "accept_status": "completed"}
        session.get.return_value = reply({"tasks": [row]})
        session.post.return_value = reply({"credit": "30"})
        self.assertEqual(runtime.collect_tasks(session)["credits"], "30")
        session.get.side_effect = [reply({"tasks": [row]}), reply({"tasks": []})]
        session.post.reset_mock()
        self.assertEqual(runtime.collect_tasks(session)["credits"], "0")
        session.post.assert_not_called()

    def test_expired_completed_task_is_not_claimed(self):
        session = Mock()
        row = {"task_code": "expired", "accept_status": "completed", "valid_end": "2020-01-01"}
        session.get.return_value = reply({"tasks": [row]})
        self.assertEqual(runtime.collect_tasks(session)["claimed"], [])
        session.post.assert_not_called()
        session.get.side_effect = [reply({"tasks": [{**row, "valid_end": "2099-01-01"}]}), reply({"tasks": [row]})]
        self.assertEqual(runtime.collect_tasks(session)["claimed"], [])
        session.post.assert_not_called()

    def test_legacy_balance_display_also_preserves_zeroes(self):
        spec = importlib.util.spec_from_file_location("daily_legacy_balance", Path(__file__).resolve().parents[1] / "daily.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        session = Mock()
        session.post.return_value = reply({"Packages": [{"CycleRemainCapacity": "1000", "CycleTotalCapacity": 1500, "CycleUsedCapacity": "500"}]})
        message, _ = module.queryCredits(session)
        self.assertIn("余1000/总1500(已用500", message)

    def test_malformed_catalog_fails_without_fallback(self):
        session = Mock()
        session.get.return_value = reply({"tasks": [{"task_code": "../claim", "accept_status": "completed"}]})
        with self.assertRaises(ValueError):
            runtime.collect_tasks(session)
        session.post.assert_not_called()

    def test_dates_and_locking(self):
        for fields in ({"locked": True}, {"valid_end": "2020-01-01"}, {"valid_start": "2099-01-01"}, {"valid_start": "bad-date"}, {"valid_start": float("nan")}):
            with self.subTest(fields=fields):
                self.assertFalse(runtime.available(fields))

    def test_free_travel_and_lottery_do_not_use_model_endpoints(self):
        session = Mock()
        session.get.return_value = reply({"state": "arrived"})
        session.post.return_value = reply({"reward_credit": "8"})
        self.assertEqual(runtime.travel(session)["credits"], "8")
        self.assertTrue(session.post.call_args.args[0].endswith("/travel/claim"))
        session.get.return_value = reply({"balance": 1})
        session.post.return_value = reply({"prize_name": "10 积分"})
        self.assertEqual(runtime.lottery(session)["credits"], "未知")

    def test_cycle_reports_observed_change_separately_from_rewards(self):
        session = Mock()
        balance_reads = iter(["500", "590"])

        def post(url, **kwargs):
            if url.endswith("get-user-resource-summary"):
                return reply({"Packages": [{"CycleRemainCapacity": next(balance_reads)}]})
            if url.endswith("daily-checkin"):
                return reply({"credit": "100"})
            raise AssertionError("Unexpected write: " + url)

        def get(url, **kwargs):
            if url.endswith("/travel/status"):
                return reply({"state": "traveling"})
            if url.endswith("/streak"):
                return reply({"streak": {"days": 0}})
            if url.endswith("/lottery/chances"):
                return reply({"balance": 0})
            if url.endswith("/tasks"):
                return reply({"tasks": []})
            raise AssertionError("Unexpected read: " + url)

        session.post.side_effect, session.get.side_effect = post, get
        report = runtime.run_cycle(session, 1, lambda text: None)
        self.assertEqual(report["delta"], "90")
        self.assertEqual(report["confirmed_rewards"], "100")
        self.assertTrue(report["ok"])

    def test_failed_action_still_has_after_snapshot(self):
        session = Mock()
        session.post.return_value = reply({"Packages": [{"CycleRemainCapacity": "500"}]})
        with patch.object(runtime, "sign_in", side_effect=requests.Timeout()), patch.object(runtime, "travel", return_value={"status": "waiting", "credits": "0"}), patch.object(runtime, "redeem", return_value={"status": "success", "credits": "0"}), patch.object(runtime, "lottery", return_value={"status": "skipped", "credits": "0"}), patch.object(runtime, "collect_tasks", return_value={"status": "success", "credits": "0"}):
            report = runtime.run_cycle(session, 1, lambda text: None)
        self.assertEqual(report["after"]["remaining"], "500")
        self.assertFalse(report["ok"])
        self.assertFalse(report["rewards_complete"])

    def test_import_does_not_load_credentials(self):
        spec = importlib.util.spec_from_file_location("daily_test", Path(__file__).resolve().parents[1] / "daily.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertFalse(hasattr(module, "ACCOUNTS"))

    def test_rotated_tokens_saved_before_next_account(self):
        spec = importlib.util.spec_from_file_location("daily_refresh_test", Path(__file__).resolve().parents[1] / "daily.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tokens.json"
            path.write_text(json.dumps({"first": {"refresh_token": "fake-first"}, "second": {"refresh_token": "fake-second"}}))
            def refresh(token):
                if token == "fake-second":
                    self.assertEqual(json.loads(path.read_text())["first"]["refresh_token"], "rotated-first")
                    raise KeyboardInterrupt()
                return "fake-at", "rotated-first"
            with patch.object(module, "REFRESH_STORE", str(path)), patch.object(module, "refresh_one", side_effect=refresh), patch.object(module.time, "sleep"):
                with self.assertRaises(KeyboardInterrupt):
                    module.refresh_all(verbose=False)

    def test_credit_cli_writes_summary_without_running_legacy_tasks(self):
        spec = importlib.util.spec_from_file_location("daily_credit_cli_test", Path(__file__).resolve().parents[1] / "daily.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        session = Mock()
        session.post.return_value = reply({"Packages": [{"CycleRemainCapacity": "500", "CycleTotalCapacity": "1000", "CycleUsedCapacity": "500"}]})
        with tempfile.TemporaryDirectory() as root, chdir(root), patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(Path(root) / "summary.txt")}), patch.object(sys, "argv", ["daily.py", "--credit-only", "--query"]), patch.object(module, "_bootstrap_store"), patch.object(module, "load_accounts", return_value=[{"access_token": "fake-token"}]), patch.object(module, "new_api", return_value=session), patch.object(module, "send_notify"), patch.object(module, "run_account") as legacy:
            self.assertEqual(module.main_credits(), 0)
            report = json.loads(Path("credit-report.json").read_text())[0]
            self.assertEqual(report["before"]["remaining"], "500")
            self.assertEqual(report["delta"], "0")
            self.assertIn("500", Path("summary.txt").read_text())
            self.assertNotIn("fake-token", Path("credit-report.json").read_text())
            legacy.assert_not_called()
            session.get.assert_not_called()

    def test_credit_mode_preserves_account_failure_isolation(self):
        spec = importlib.util.spec_from_file_location("daily_credit_isolation_test", Path(__file__).resolve().parents[1] / "daily.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        session = Mock()
        session.post.return_value = reply({"Packages": [{"CycleRemainCapacity": "500"}]})
        accounts = [{}, {"access_token": "fake-token"}]
        with tempfile.TemporaryDirectory() as root, chdir(root), patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": ""}), patch.object(sys, "argv", ["daily.py", "--credit-only", "--query"]), patch.object(module, "_bootstrap_store"), patch.object(module, "load_accounts", return_value=accounts), patch.object(module, "new_api", return_value=session), patch.object(module, "send_notify"), patch.object(module.time, "sleep"):
            self.assertEqual(module.main_credits(), 1)
            reports = json.loads(Path("credit-report.json").read_text())
            self.assertFalse(reports[0]["ok"])
            self.assertTrue(reports[1]["ok"])
            self.assertEqual(reports[1]["after"]["remaining"], "500")


if __name__ == "__main__":
    unittest.main()
