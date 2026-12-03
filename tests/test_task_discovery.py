"""Offline task-discovery tests: synthetic accounts, no service requests."""
import importlib.util
import json
import io
import os
from pathlib import Path
import shutil
import runpy
import sys
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from unittest.mock import Mock, patch

import requests


def task(code, status="accepted", **fields):
    return {"task_code": code, "accept_status": status, **fields}


def response(tasks):
    return Mock(json=lambda: {"code": 0, "data": {"tasks": tasks}})


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.script = root / "daily.py"
        shutil.copyfile(Path(__file__).resolve().parents[1] / "daily.py", root / "daily.py")
        (root / "WORKBUDDY_ACCESS_TOKEN.txt").write_text("synthetic-access-token")
        self.enterContext(patch.dict(os.environ, {"WORKBUDDY_REFRESH_TOKEN": ""}))
        self.enterContext(patch.object(sys, "argv", ["daily.py"]))
        self.network = self.enterContext(patch.object(requests.Session, "request", side_effect=AssertionError("network forbidden")))
        spec = importlib.util.spec_from_file_location("daily_discovery_test", root / "daily.py")
        self.daily = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.daily)
        self.addCleanup(self.network.assert_not_called)

    def session(self, *snapshots):
        session = Mock()
        session.get.side_effect = [response(rows) for rows in snapshots]
        return session

    def run_tasks(self, session, desktop=False):
        return self.daily.run_growth_tasks(session, "fake-uid", "fixture", "fake-at", lambda text: None, desktop)

    def test_empty_catalog_does_not_execute_retired_task(self):
        session = self.session([])
        with patch.object(self.daily, "t_theme") as handler:
            result = self.run_tasks(session)
        handler.assert_not_called()
        session.post.assert_not_called()
        self.assertFalse(result["error"])

    def test_newly_present_supported_task_runs(self):
        rows = [task("Hp_Appearance")]
        with patch.object(self.daily, "t_theme") as handler:
            result = self.run_tasks(self.session(rows, rows))
        handler.assert_called_once()
        self.assertEqual(result["executed"], ["Hp_Appearance"])

    def test_task_removed_after_discovery_is_not_executed(self):
        with patch.object(self.daily, "t_theme") as handler:
            self.run_tasks(self.session([task("Hp_Appearance")], []))
        handler.assert_not_called()

    def test_unknown_tasks_are_manual_even_when_title_matches(self):
        rows = [task("new_theme_v2", title="和平精英主题"), task("expert_use_unreviewed", title="new expert", jump_url="workbuddy://experts?expertId=ex_abcdefghi")]
        session = self.session(rows)
        with patch.object(self.daily, "t_theme") as theme, patch.object(self.daily, "t_expert_experience_tasks") as expert:
            result = self.run_tasks(session)
        self.assertEqual(len(result["manual"]), 2)
        theme.assert_not_called()
        expert.assert_not_called()
        session.post.assert_not_called()

    def test_remote_task_text_is_only_data(self):
        title = "__import__('os').system('do-not-run')\nsecond line"
        result = self.run_tasks(self.session([task("new_task", title=title, script="raise Exception('do-not-run')")]))
        self.assertEqual(result["manual"][0]["title"], title.replace("\n", " "))
        self.assertNotIn("script", result["manual"][0])

    def test_locked_expired_future_completed_and_claimed_do_not_run(self):
        variants = [task("Hp_Appearance", locked=True), task("Hp_Appearance", valid_end="2020-01-01"), task("Hp_Appearance", valid_start="2099-01-01"), task("Hp_Appearance", "completed"), task("Hp_Appearance", "claimed"), task("Hp_Appearance", "unrecognized"), task("Hp_Appearance", valid_start="bad-date")]
        for row in variants:
            with self.subTest(row=row), patch.object(self.daily, "t_theme") as handler:
                self.run_tasks(self.session([row]))
                handler.assert_not_called()

    def test_http_business_and_schema_errors_do_not_execute(self):
        for payload in ({"code": 401}, {"data": {}}, {"data": {"tasks": "invalid"}}, {"data": {"tasks": [task("x"), task("x")]}}, {"data": {"tasks": [{"task_code": "x"}]}}, {"data": {"tasks": [task("../bad")]}}):
            session = Mock()
            session.get.return_value.json.return_value = payload
            with self.subTest(payload=payload), patch.object(self.daily, "t_theme") as handler:
                self.assertTrue(self.run_tasks(session)["error"])
                handler.assert_not_called()
                session.post.assert_not_called()
        session = Mock()
        session.get.side_effect = requests.Timeout()
        self.assertTrue(self.run_tasks(session)["error"])

    def test_registration_must_be_confirmed_before_running(self):
        pending, accepted = [task("Hp_Appearance", "not_accepted")], [task("Hp_Appearance")]
        session = self.session(pending, pending, accepted)
        session.post.return_value.json.return_value = {"code": 0}
        with patch.object(self.daily, "t_theme") as handler:
            self.run_tasks(session)
        self.assertEqual(session.post.call_args.kwargs["json"], {"task_codes": ["Hp_Appearance"]})
        handler.assert_called_once()

    def test_unconfirmed_registration_does_not_run(self):
        pending = [task("Hp_Appearance", "not_accepted")]
        session = self.session(pending, pending, pending)
        session.post.return_value.json.return_value = {"code": 0}
        with patch.object(self.daily, "t_theme") as handler:
            self.run_tasks(session)
        handler.assert_not_called()

    def test_grouped_adapter_cannot_run_absent_sibling(self):
        with patch.object(self.daily, "t_chat_n") as chat:
            self.daily.t_glm52(Mock(), "fake-uid", "fixture", lambda text: None, codes={"chat_5"})
        self.assertEqual(chat.call_count, 1)
        self.assertEqual(chat.call_args.args[4], "chat_5")

    def test_real_adapter_does_not_use_fallback_for_missing_progress(self):
        session = Mock()
        session.get.return_value = response([])
        with patch.object(self.daily, "webchat") as chat:
            self.daily.t_chat_n(session, "fake-uid", "fixture", lambda text: None, "chat_5", 5, ["fixture"])
        chat.assert_not_called()

    def test_claim_only_server_confirmed_completed_tasks(self):
        session = self.session([task("new_task", "completed"), task("pending_task"), task("claimed_task", "claimed")])
        with patch.object(self.daily, "claim") as claim:
            self.daily.claim_completed_growth_tasks(session, lambda text: None)
        self.assertEqual(claim.call_count, 1)
        self.assertEqual(claim.call_args.args[1], "new_task")

    def test_desktop_tasks_stay_manual_in_cloud_mode(self):
        session = self.session([task("RichMeow_Chat"), task("skill_1"), task("workstation_expert")])
        with patch.object(self.daily, "t_desktop_tasks") as desktop, patch.object(self.daily, "t_workstation") as workstation:
            result = self.run_tasks(session)
        self.assertEqual(len(result["manual"]), 3)
        desktop.assert_not_called()
        workstation.assert_not_called()

    def test_discovery_command_is_read_only_and_has_no_credentials_in_report(self):
        session = self.session([task("new_task", title="New task")])
        with patch.object(sys, "argv", ["daily.py", "--discover-tasks"]), patch.object(self.daily, "new_api", return_value=session), patch("builtins.print") as output, patch.object(self.daily, "run_account") as run:
            self.daily.discover_tasks()
        report = json.loads(output.call_args.args[0])
        self.assertEqual(report[0]["tasks"][0]["action"], "manual")
        self.assertNotIn("synthetic-access-token", str(report))
        run.assert_not_called()
        session.post.assert_not_called()

    def test_manual_discovery_reaches_notification(self):
        summary = {"idx": 1, "task_discovery": {"manual": [{"task_code": "new_task", "title": "New task", "reason": "manual review"}]}}
        self.assertIn("待适配: new_task New task", self.daily.build_summary([summary]))

    def test_account_flow_uses_live_catalog_instead_of_fixed_calls(self):
        session = Mock()
        session.get.return_value = response([task("new_task", title="New task")])
        with ExitStack() as stack:
            stack.enter_context(patch.object(self.daily, "new_api", return_value=session))
            stack.enter_context(patch.object(self.daily, "queryCredits", return_value=("fixture", False)))
            stack.enter_context(patch.object(self.daily, "queryUsage", return_value="fixture"))
            for name in ("t_sign", "t_badges", "t_lottery", "t_blindbox", "t_buddy_info", "t_travel", "t_redeem", "t_gift_compensation", "t_makeup"):
                stack.enter_context(patch.object(self.daily, name))
            theme = stack.enter_context(patch.object(self.daily, "t_theme"))
            team = stack.enter_context(patch.object(self.daily, "t_team_3"))
            _, summary = self.daily.run_account(1, {"access_token": "synthetic", "note": "fixture"}, False)
        theme.assert_not_called()
        team.assert_not_called()
        session.post.assert_not_called()
        self.assertIn("待适配: new_task", self.daily.build_summary([summary]))

    def test_infinite_task_dates_are_not_executed(self):
        with patch.object(self.daily, "t_theme") as theme:
            self.run_tasks(self.session([task("Hp_Appearance", valid_start=float("nan"))]))
        theme.assert_not_called()

    def test_adapter_failure_does_not_stop_other_tasks(self):
        rows = [task("Hp_Appearance"), task("Library_read")]
        with patch.object(self.daily, "t_theme", side_effect=RuntimeError("fixture")), patch.object(self.daily, "t_library") as library:
            self.run_tasks(self.session(rows, rows, rows))
        library.assert_called_once()

    def test_expert_adapter_receives_only_the_confirmed_task(self):
        code = next(iter(self.daily.EXPERT_EXPERIENCE_TASKS))
        selected = task(code)
        rows = [selected, task("expert_use_unreviewed")]
        with patch.object(self.daily, "t_expert_experience_tasks") as expert:
            self.run_tasks(self.session(rows, rows))
        self.assertEqual(expert.call_args.kwargs["tasks"], [selected])

    def test_new_handler_enables_previously_manual_task(self):
        selected = task("new_reviewed_task")
        self.assertEqual(self.daily.growth_task_plan([selected], False)[0]["action"], "manual")
        handler = Mock()
        # A developer-reviewed local adapter is the only activation mechanism.
        with patch.object(self.daily, "growth_task_handlers", return_value={"new_reviewed_task": handler}):
            self.run_tasks(self.session([selected], [selected]))
        handler.assert_called_once()

    def test_discovery_script_entry_only_reads_task_list(self):
        self.network.side_effect = None
        self.network.return_value = response([task("new_task", task_desc="Read the official conditions")])
        output = io.StringIO()
        with patch.object(sys, "argv", ["daily.py", "--discover-tasks"]), redirect_stdout(output):
            runpy.run_path(str(self.script), run_name="__main__")
        self.assertEqual(json.loads(output.getvalue())[0]["tasks"][0]["description"], "Read the official conditions")
        self.assertEqual(self.network.call_count, 1)
        self.assertEqual(self.network.call_args.args[0], "GET")
        self.network.reset_mock()

    def test_claim_error_does_not_stop_other_completed_tasks(self):
        session = self.session([task("first", "completed"), task("second", "completed")])
        with patch.object(self.daily, "claim", side_effect=[requests.Timeout(), None]) as claim:
            self.daily.claim_completed_growth_tasks(session, lambda text: None)
        self.assertEqual(claim.call_count, 2)


if __name__ == "__main__":
    unittest.main()
