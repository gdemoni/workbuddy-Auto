"""Offline regressions using synthetic credentials and fake service responses."""
import importlib.util
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

import requests

SOURCE = Path(__file__).resolve().parents[1] / "daily.py"


@contextmanager
def host_timezone(name):
    previous = os.environ.get("TZ")
    os.environ["TZ"] = name
    time.tzset()
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = previous
        time.tzset()


class DailyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copyfile(SOURCE, self.root / "daily.py")
        self.enterContext(patch.dict(os.environ, {"WORKBUDDY_REFRESH_TOKEN": ""}))
        self.enterContext(patch.object(sys, "argv", ["daily.py"]))
        self.network = self.enterContext(patch.object(requests.Session, "request", side_effect=AssertionError("network forbidden")))

    def load(self, seed=True):
        if seed:
            (self.root / "WORKBUDDY_ACCESS_TOKEN.txt").write_text("synthetic-access-token")
        spec = importlib.util.spec_from_file_location("daily_under_test", self.root / "daily.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_import_without_credentials_has_no_side_effects(self):
        try:
            self.load(seed=False)
        except SystemExit as error:
            self.fail(f"import exited with {error}")
        self.assertFalse((self.root / "wb_refresh_tokens.json").exists())
        self.assertFalse((self.root / "WORKBUDDY_ACCESS_TOKEN.txt").exists())
        self.network.assert_not_called()

    def test_help_needs_no_credentials(self):
        module = self.load(seed=False)
        with patch.object(sys, "argv", ["daily.py", "--help"]), patch.object(module, "load_accounts") as load:
            with self.assertRaises(SystemExit) as error:
                module.main()
        self.assertEqual(error.exception.code, 0)
        load.assert_not_called()
        self.assertFalse((self.root / "wb_refresh_tokens.json").exists())

    def test_refresh_cli_rotates_only_once(self):
        (self.root / "wb_refresh_tokens.json").write_text(json.dumps({"fake-user": {"refresh_token": "fake-rt"}}))
        response = Mock()
        response.json.return_value = {"code": 0, "data": {"accessToken": "fake-at", "refreshToken": "fake-rotated-rt"}}
        with patch.object(requests.Session, "post", return_value=response) as post, patch.object(time, "sleep"), patch.object(sys, "argv", ["daily.py", "--refresh"]):
            module = self.load()
            module.main()
        self.assertEqual(post.call_count, 1)

    def test_only_rejects_invalid_index_before_loading_accounts(self):
        module = self.load()
        for value in ("0", "-1", "abc"):
            with self.subTest(value=value), patch.object(sys, "argv", ["daily.py", "--only", value]), patch.object(module, "load_accounts") as load:
                with self.assertRaises(SystemExit) as error:
                    module.main()
                self.assertEqual(error.exception.code, 2)
                load.assert_not_called()

    def test_only_out_of_range_has_friendly_error(self):
        module = self.load()
        with patch.object(sys, "argv", ["daily.py", "--only", "2"]), patch.object(module, "load_accounts", return_value=[{"access_token": "fake"}]):
            with self.assertRaises(SystemExit) as error:
                module.main()
            self.assertEqual(error.exception.code, 2)

    def test_only_preserves_selected_account_number(self):
        module = self.load()
        accounts = [{"access_token": "fake-1"}, {"access_token": "fake-2"}]
        with patch.object(sys, "argv", ["daily.py", "--only", "2", "--no-desktop"]), patch.object(module, "load_accounts", return_value=accounts), patch.object(module, "run_account", return_value=([], {"idx": 2})) as run, patch.object(time, "sleep"), patch.object(module, "send_notify"):
            module.main()
        run.assert_called_once_with(2, accounts[1], False)

    def test_refresh_and_only_rejected_before_bootstrap(self):
        module = self.load(seed=False)
        with patch.object(sys, "argv", ["daily.py", "--refresh", "--only", "1"]), patch.object(module, "_bootstrap_store") as bootstrap:
            with self.assertRaises(SystemExit) as error:
                module.main()
        self.assertEqual(error.exception.code, 2)
        bootstrap.assert_not_called()

    def test_query_summary_keeps_fetched_values(self):
        module = self.load()
        module.QUERY_ONLY = True
        session = Mock()
        session.get.side_effect = [
            Mock(json=lambda: {"data": {"level": 7}}),
            Mock(json=lambda: {"data": {"balance": 42}}),
            Mock(json=lambda: {"data": {"streak": {"days": 3}}}),
            Mock(json=lambda: {"data": {"cells": []}}),
        ]
        with patch.object(module, "new_api", return_value=session), patch.object(module, "queryCredits", return_value=("123 credits", False)), patch.object(module, "queryUsage", return_value="5 used"):
            _, summary = module.run_account(1, {"access_token": "fake", "note": "fixture"}, False)
        report = module.build_summary([summary])
        for text in ("123 credits", "5 used", "等级7", "连签3天", "能量42"):
            self.assertIn(text, report)
        session.post.assert_not_called()

    @unittest.skipUnless(hasattr(time, "tzset"), "host timezone simulation needs tzset")
    def test_night_window_uses_beijing_time_on_utc_host(self):
        module = self.load()
        # 2026-12-01 15:30 UTC = Beijing 23:30; 2026-12-01 23:30 UTC = Beijing 07:30.
        for stamp, expected_calls in ((1796139000, 1), (1796167800, 1), (1796169600, 0)):
            with self.subTest(stamp=stamp), host_timezone("UTC"), patch.object(time, "time", return_value=stamp), patch.object(time, "sleep"), patch.object(module, "prog", return_value=("pending", 0, 1)), patch.object(module, "webchat", return_value=("conversation", "")) as chat:
                module.t_black_cat(Mock(), "fake-uid", "fixture", lambda text: None)
                self.assertEqual(chat.call_count, expected_calls)

    @unittest.skipUnless(hasattr(time, "tzset"), "host timezone simulation needs tzset")
    def test_makeup_uses_beijing_yesterday_on_utc_host(self):
        module = self.load()
        session = Mock()
        session.get.side_effect = [
            Mock(json=lambda: {"data": {"cells": [{"date": "2026-12-01", "score": 0}]}}),
            Mock(json=lambda: {"data": {"makeup_cards": {"balance": 1}}}),
        ]
        session.post.return_value.json.return_value = {"code": 0}
        with host_timezone("UTC"), patch.object(time, "time", return_value=1796167800):
            module.t_makeup(session, "fake-uid", "fixture", lambda text: None)
        session.post.assert_called_once()
        self.assertEqual(session.post.call_args.kwargs["json"], {"target_date": "2026-12-01"})


if __name__ == "__main__":
    unittest.main()
