import hashlib
import json
import os
import re
import sys
import time
import base64
import subprocess
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken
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

STATE = Path("qoder_oauth_state.enc")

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
        raise StateError("Unable to persist encrypted OAuth state; check repository write permissions.")

def persist_state(cipher, state):
    STATE.write_bytes(cipher.encrypt(json.dumps(state, separators=(",", ":")).encode()))
    git("add", "--", str(STATE))
    git("commit", "-m", "chore: update Qoder token state [skip ci]")
    git("push", "origin", "HEAD:refs/heads/" + os.environ["GITHUB_REF_NAME"])

def load_accounts(cipher):
    seeds = {}
    for line in os.environ.get("QODER_REFRESH_TOKEN", "").splitlines():
        if not line.strip():
            continue
        parts = line.strip().split(":")
        if len(parts) != 3:
            raise StateError("Expected alias:AT:RT per line.")
        alias, at, rt = parts
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", alias) or alias in seeds or not at.startswith("dt-") or not rt or any(c.isspace() for c in at+rt):
            raise StateError("Invalid or duplicate OAuth account.")
        seeds[alias] = {"access_token": at, "refresh_token": rt, "expires": 0, "seed": hashlib.sha256((at+":"+rt).encode()).hexdigest()}
    if not seeds:
        raise StateError("Configure QODER_REFRESH_TOKEN first.")
    old = {}
    if STATE.exists():
        try:
            old = json.loads(cipher.decrypt(STATE.read_bytes()))
            if not isinstance(old, dict):
                raise ValueError()
        except (InvalidToken, ValueError, OSError):
            raise StateError("Cannot decrypt saved state; refusing to use stale credentials.") from None
    for alias, seed in seeds.items():
        if alias in old and old[alias].get("seed") == seed["seed"]:
            seeds[alias] = old[alias]
    return seeds

def campaigns(token):
    reply = payload(request("GET", "/sash/api/v1/me/campaigns", token))
    if isinstance(reply, dict):
        reply = reply.get("campaigns")
    if not isinstance(reply, list):
        raise ApiError("unexpected campaign response")
    return reply

def run_account(account, persist):
    refreshed = account["expires"] <= time.time() + 7*3600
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
    ids = set()
    for item in available:
        if not isinstance(item, dict):
            continue
        status = str(item.get("claimStatus", item.get("claim_status", ""))).upper()
        if status != "CLAIMABLE":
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
    if not ids and not failed:
        print("No claimable campaigns; nothing submitted. Check eligibility if unexpected.")
    print(f"Claimed: {claimed}; already: {already}; failed: {failed}; listed: {len(available)}")
    return failed == 0

def main():
    try:
        key = bytes.fromhex(os.environ.get("QODER_STATE_KEY", ""))
        if len(key) != 32:
            raise ValueError()
        cipher = Fernet(base64.urlsafe_b64encode(key))
    except ValueError:
        print("Configure QODER_STATE_KEY as 64 random hex characters.")
        return 1
    try:
        state = load_accounts(cipher)
        git("config", "user.name", "github-actions[bot]")
        git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
        persist = lambda: persist_state(cipher, state)
        # Verify storage before consuming any refresh token.
        git("push", "--dry-run", "origin", "HEAD:refs/heads/" + os.environ["GITHUB_REF_NAME"])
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
