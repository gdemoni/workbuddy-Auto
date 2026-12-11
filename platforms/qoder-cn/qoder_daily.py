import json
import os
import re
import sys
import time
import subprocess
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, HTTPRedirectHandler

BASE = "https://openapi.qoder.com.cn"

class ApiError(Exception):
    pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

opener = build_opener(NoRedirect())

def request(method, path, token, body=None):
    headers = {
        "Cosy-ClientType": "10",
        "User-Agent": "Qoder",
        "Content-Type": "application/json",
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    data = None if body is None else (
        body if isinstance(body, bytes) else json.dumps(body).encode()
    )
    try:
        with opener.open(Request(BASE + path, data=data, headers=headers, method=method), timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        raise ApiError(f"HTTP {exc.code}") from None
    except (URLError, TimeoutError, OSError):
        raise ApiError("network error") from None
    except (ValueError, UnicodeError):
        raise ApiError("invalid JSON response") from None

def payload(obj):
    if isinstance(obj, dict) and isinstance(obj.get("data"), (dict, list)):
        return obj["data"]
    return obj

class StateError(Exception):
    pass

STATE = Path("qoder_refresh_tokens.json")

def expiry(reply, fields, max_seconds, fallback=None):
    for field in fields:
        n = reply.get(field)
        if isinstance(n, (int, float)) and not isinstance(n, bool) and n > 0:
            return int(time.time() + (n / 1000 if n > max_seconds else n))
    return fallback

def value(reply, fields):
    return next((reply[k] for k in fields if isinstance(reply.get(k), str) and reply[k] and not any(c.isspace() for c in reply[k])), None)

def refresh(account, persist):
    reply = payload(request("POST", "/api/v1/deviceToken/refresh", None,
                            {"refresh_token": account["refresh_token"]}))
    if not isinstance(reply, dict):
        raise ApiError("unexpected OAuth refresh response")
    at = value(reply, ("accessToken", "access_token", "token", "device_token", "deviceToken"))
    rt = value(reply, ("refreshToken", "refresh_token"))
    if rt:
        account["refresh_token"] = rt
        print("::add-mask::" + rt)
    if at and at.startswith("dt-"):
        account["access_token"] = at
        print("::add-mask::" + at)
        account["expires"] = expiry(reply, ("expiresIn", "expires_in"), 31*86400, int(time.time()+43200))
    else:
        account["expires"] = 0
    if rt or at:
        persist()
    if not at or not at.startswith("dt-"):
        raise ApiError("refresh did not return a valid device access token")
    print("OAuth state refreshed and saved.")

def git(*args):
    result = subprocess.run(["git", *args], capture_output=True)
    if result.returncode:
        raise StateError("Unable to persist OAuth state; check repository write permissions.")

def persist_state(state):
    data = json.dumps(state, indent=2, ensure_ascii=False) + "\n"
    if STATE.exists() and STATE.read_text(encoding="utf-8") == data:
        return
    temp = STATE.with_suffix(".tmp")
    temp.write_text(data, encoding="utf-8")
    temp.chmod(0o600)
    temp.replace(STATE)
    git("add", "-f", "--", str(STATE))
    diff = subprocess.run(["git", "diff", "--cached", "--quiet"], capture_output=True)
    if diff.returncode == 0:
        return
    if diff.returncode != 1:
        raise StateError("Unable to inspect state changes.")
    git("commit", "-m", "chore: update Qoder token state [skip ci]")
    git("pull", "--rebase", "origin", os.environ["GITHUB_REF_NAME"])
    git("push", "origin", "HEAD:refs/heads/" + os.environ["GITHUB_REF_NAME"])

def validate_accounts(state):
    if not isinstance(state, dict) or not state:
        raise StateError("Token JSON must contain at least one account.")
    for phone, account in state.items():
        if not re.fullmatch(r"\+?[0-9]{5,20}", phone) or not isinstance(account, dict):
            raise StateError("Invalid phone or token record.")
        at, rt = account.get("access_token"), account.get("refresh_token")
        if not isinstance(at, str) or not at.startswith("dt-") or not isinstance(rt, str) or not rt.startswith("drt-") or any(c.isspace() for c in at+rt):
            raise StateError("Invalid device OAuth AT/RT format.")
        if not isinstance(account.get("expires", 0), (int, float)):
            raise StateError("Invalid access token expiry.")
    return state

def load_accounts():
    if STATE.exists():
        try:
            return validate_accounts(json.loads(STATE.read_text(encoding="utf-8")))
        except (ValueError, OSError):
            raise StateError("Invalid token JSON; refusing to fall back to old secret.") from None
    state = {}
    for line in os.environ.get("QODER_REFRESH_TOKEN", "").splitlines():
        if not line.strip():
            continue
        parts = line.strip().split(":")
        if len(parts) != 3:
            raise StateError("Expected phone:AT:RT per line.")
        phone, at, rt = parts
        if phone in state:
            raise StateError("Duplicate phone number.")
        state[phone] = {"access_token": at, "refresh_token": rt}
    return validate_accounts(state)

def campaigns(token):
    reply = payload(request("GET", "/sash/api/v1/me/campaigns", token))
    if isinstance(reply, dict):
        reply = reply.get("campaigns")
    if not isinstance(reply, list):
        raise ApiError("unexpected campaign response")
    return reply

def campaign_state(item):
    """Interpret server-supplied status without inferring task completion."""
    status = str(item.get("claimStatus", item.get("claim_status", ""))).upper()
    action = str(item.get("actionType", item.get("action_type", ""))).upper()
    reason = str(item.get("unavailableReason", item.get("unavailable_reason", ""))).upper()
    required = item.get("requiredAchievementKey", item.get("required_achievement_key"))
    achieved = item.get("achievementCompleted", item.get("achievement_completed"))
    if status == "CLAIMED":
        return "already_claimed"
    if reason in ("RISK_BLOCKED", "SAME_PERSON_ALREADY_CLAIMED") or status == "BLOCKED":
        return "blocked"
    if reason == "CAMPAIGN_NOT_ACTIVE" or status == "DISABLED":
        return "inactive"
    if reason == "REDEMPTION_CODE_OUT_OF_STOCK":
        return "out_of_stock"
    if reason == "ACHIEVEMENT_NOT_COMPLETED" or status == "ACHIEVEMENT_NOT_COMPLETED":
        return "task_required"
    if required and achieved is False:
        return "task_required"
    if status == "CLAIMABLE" and action in ("", "CLAIM_BENEFIT") and not reason:
        return "claimable"
    if action == "VIEW_DETAILS":
        return "details_only"
    return "not_claimable"


def campaign_label(item):
    """Select a bounded, single-line label; never print full API payloads."""
    placements = item.get("placements")
    for placement in placements if isinstance(placements, list) else []:
        if not isinstance(placement, dict):
            continue
        content = placement.get("content")
        if not isinstance(content, dict):
            continue
        for language in ("zh", "en"):
            localized = content.get(language)
            if isinstance(localized, dict) and isinstance(localized.get("title"), str):
                title = " ".join(localized["title"].split())[:120]
                if title:
                    return title.replace("::", ": ")
    cid = item.get("campaignId", item.get("campaign_id"))
    return cid if isinstance(cid, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", cid) else "unknown activity"


def is_daily_checkin(item):
    # Only the explicitly named daily 100 Credits activity; never other campaigns.
    title = re.sub(r"\s+", "", campaign_label(item)).casefold()
    return title in {"每天领100credits", "每日领100credits",
                     "每日领取100credits", "每天领取100credits",
                     "claim100creditsdaily", "get100creditsdaily",
                     "daily100credits"}

def run_account(account, persist):
    refreshed = account.get("expires", 0) <= time.time() + 7*3600
    if refreshed:
        refresh(account, persist)
    token = account["access_token"]
    try:
        available = campaigns(token)
    except ApiError as exc:
        if refreshed or str(exc) != "HTTP 401":
            raise
        refresh(account, persist)
        token = account["access_token"]
        available = campaigns(token)
    claimed = already = failed = 0
    available = [item for item in available if isinstance(item, dict) and is_daily_checkin(item)]
    if not available:
        print("Daily 100 Credits campaign not found; nothing submitted.")
        return False
    counts = {}
    ids = set()
    for item in available:
        if not isinstance(item, dict):
            continue
        state = campaign_state(item)
        counts[state] = counts.get(state, 0) + 1
        print(f"Activity [{state}]: {campaign_label(item)}")
        if state == "already_claimed":
            already += 1
        if state != "claimable":
            continue
        cid = item.get("campaignId", item.get("campaign_id"))
        if not isinstance(cid, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", cid):
            failed += 1
            print("Invalid campaign identifier; skipped.")
            continue
        if cid in ids:
            continue
        ids.add(cid)
        try:
            reply = payload(request("POST", f"/sash/api/v1/me/campaigns/{cid}/claim", token, b""))
            if not isinstance(reply, dict):
                raise ApiError("unexpected claim response")
            if reply.get("replayed") is True:
                already += 1
            elif str(reply.get("status", "")).upper() == "CLAIMED":
                claimed += 1
            else:
                raise ApiError("claim not confirmed by server")
        except ApiError as exc:
            failed += 1
            print(f"Claim failed: {exc}")
            # Never bypass authentication, eligibility, or rate-limit decisions.
            if str(exc) in {"HTTP 401", "HTTP 403", "HTTP 429"}:
                break
        time.sleep(1)
    if not ids and not failed and not already:
        print("No claimable campaigns; nothing submitted. Check eligibility if unexpected.")
    print("Activity states: " + (", ".join(f"{key}={count}" for key, count in sorted(counts.items())) or "none"))
    print(f"Claimed: {claimed}; already: {already}; failed: {failed}; listed: {len(available)}")
    return failed == 0 and (claimed + already > 0)

def main():
    if os.environ.get("QODER_PRIVATE_REPO") != "true":
        print("For credential safety, run only in a private GitHub repository.")
        return 1
    try:
        state = load_accounts()
        git("config", "user.name", "github-actions[bot]")
        git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
        persist = lambda: persist_state(state)
        git("push", "--dry-run", "origin", "HEAD:refs/heads/" + os.environ["GITHUB_REF_NAME"])
        if not STATE.exists():
            persist()
        failures = 0
        for index, account in enumerate(state.values(), 1):
            print("::add-mask::" + account["access_token"])
            print("::add-mask::" + account["refresh_token"])
            print(f"Account {index}/{len(state)}")
            try:
                failures += not run_account(account, persist)
            except ApiError as exc:
                print(f"Account failed: {exc}")
                failures += 1
        return int(failures > 0)
    except StateError as exc:
        print(str(exc))
        return 1

if __name__ == "__main__":
    sys.exit(main())
