#!/usr/bin/env python3
"""Trae CN daily check-in; Python 3.11+, standard library only."""
import base64
import getpass
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

STATE = Path("trae_refresh_tokens.json")
CLIENTS = {1: "ono9krqynydwx5", 2: "en1oxy7wnw8j9n"}
EXCHANGE = "https://api.trae.com.cn/cloudide/api/v3/trae/oauth/ExchangeToken"
CHECKIN = "https://api.trae.cn/trae/api/v2/ug/checkin_credits/"
class CheckinError(Exception):
    pass

class ExpiredToken(CheckinError):
    pass

class StateWriteError(CheckinError):
    pass

def claims(token):
    try:
        raw = token.split(".")[1]
        payload = json.loads(base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)))
        return payload if isinstance(payload, dict) else {}
    except Exception:
        return {}

def uid_from(token):
    obj = claims(token)
    obj = obj.get("data", obj)
    if isinstance(obj, dict):
        return str(next((obj[k] for k in ("id", "UserID", "userId", "uid") if obj.get(k)), ""))
    return ""

def timestamp(value):
    try:
        if isinstance(value, bool):
            return 0
        number = int(value)
        return max(0, number // 1000 if number >= 10**12 else number)
    except (ValueError, TypeError, OverflowError):
        return 0

def expiry(account):
    candidates = (timestamp(account.get("expiresAt")),
                  timestamp(claims(account["accessToken"]).get("exp")))
    return min((value for value in candidates if value > 0), default=0)

def validate(accounts):
    if not isinstance(accounts, list) or not accounts:
        raise CheckinError("账号配置必须是非空 JSON 数组")
    uids, devices = set(), set()
    for account in accounts:
        if not isinstance(account, dict):
            raise CheckinError("账号格式错误")
        for key in ("uid", "deviceId", "accessToken", "refreshToken"):
            if not isinstance(account.get(key), str) or not account[key].strip():
                raise CheckinError("缺少账号字段 " + key)
        if not re.fullmatch(r"[0-9]{12,20}", account["deviceId"]):
            raise CheckinError("deviceId 必须是真实注册的 Aha 设备号")
        if type(account.get("req_source")) is not int or account["req_source"] not in CLIENTS:
            raise CheckinError("req_source 必须为 1 或 2")
        if account["uid"] in uids or account["deviceId"] in devices:
            raise CheckinError("UID 或设备号重复，请按实际账号配置")
        uids.add(account["uid"])
        devices.add(account["deviceId"])
    return accounts

def load_accounts():
    if STATE.exists():
        return validate(json.loads(STATE.read_text(encoding="utf-8")))
    raw = os.getenv("TRAE_ACCOUNTS", "").strip()
    if raw.startswith("["):
        return validate(json.loads(raw))
    accounts = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        fields = line.strip().split(":")
        if len(fields) != 5 or fields[4] not in ("1", "2"):
            raise CheckinError("Secret 格式应为 UID:AT:RT:DeviceID:ReqSource")
        uid, at, rt, device, source = fields
        accounts.append({"uid": uid, "accessToken": at, "refreshToken": rt,
                         "deviceId": device, "req_source": int(source)})
    return validate(accounts)


def post(url, body, headers=None):
    request = Request(url, data=json.dumps(body).encode(), method="POST",
                      headers={"Content-Type": "application/json", "Accept": "application/json",
                               **(headers or {})})
    try:
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
    except HTTPError as error:
        if error.code == 401:
            raise ExpiredToken("AT 已失效") from None
        if error.code == 403:
            raise CheckinError("认证或访问被拒绝；请检查授权") from None
        raise CheckinError("HTTP " + str(error.code)) from None
    except Exception:
        raise CheckinError("网络或响应异常") from None
    if not isinstance(result, dict):
        raise CheckinError("服务端响应格式异常")
    return result

def git(*args):
    result = subprocess.run(["git", *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if result.returncode:
        raise StateWriteError("凭证状态 Git 写回失败，暂停并检查仓库权限")

def save(accounts):
    try:
        _save(accounts)
    except (OSError, KeyError):
        raise StateWriteError("凭证状态写回失败，暂停并检查仓库权限") from None

def _save(accounts):
    if os.getenv("TRAE_PRIVATE_REPO") != "true" or os.getenv("GITHUB_ACTIONS") != "true":
        raise CheckinError("只允许在私有 Actions 运行仓库写入凭证")
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=".", delete=False) as file:
        json.dump(accounts, file, ensure_ascii=False, indent=2)
        file.write("\n")
        file.flush()
        os.fsync(file.fileno())
    os.replace(file.name, STATE)
    git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    git("config", "user.name", "github-actions[bot]")
    git("add", "-f", str(STATE))
    changed = subprocess.run(["git", "diff", "--cached", "--quiet", "--", str(STATE)]).returncode
    if changed == 1:
        git("commit", "-m", "chore: update Trae account state [skip ci]", "--", str(STATE))
        git("pull", "--rebase", "origin", os.environ["GITHUB_REF_NAME"])
        git("push", "origin", "HEAD:" + os.environ["GITHUB_REF"])
    elif changed != 0:
        raise StateWriteError("无法检查凭证状态变更，停止后续账号")

def refresh(account, accounts):
    result = post(EXCHANGE, {"ClientID": CLIENTS[account["req_source"]],
                             "ClientSecret": "-", "UserID": account["uid"],
                             "RefreshToken": account["refreshToken"]})
    data = result.get("Result") or result.get("data") or {}
    if not isinstance(data, dict):
        raise CheckinError("续期响应格式异常")
    token = data.get("Token") or data.get("AccessToken")
    if not isinstance(token, str) or not token:
        raise CheckinError("RT 续期失败；可能需要重新登录")
    new_uid = uid_from(token)
    if new_uid and new_uid != account["uid"]:
        raise CheckinError("续期响应账号不匹配")
    next_rt = data.get("RefreshToken") or account["refreshToken"]
    if not isinstance(next_rt, str) or not next_rt.strip():
        raise CheckinError("续期响应 RT 格式异常")
    expires_at = expiry({"accessToken": token, "expiresAt": data.get("TokenExpireAt")})
    if not expires_at:
        duration = timestamp(data.get("TokenExpireDuration"))
        if duration:
            expires_at = int(time.time()) + duration
    account.update(accessToken=token, refreshToken=next_rt, expiresAt=expires_at)
    save(accounts)
    print("Token 已续期并回写")

def request_checkin(account, action):
    result = post(CHECKIN + action, {"req_source": account["req_source"]},
                  {"Authorization": "Cloud-IDE-JWT " + account["accessToken"],
                   "X-User-Region": "CN", "x-device-id": account["deviceId"]})
    code = result.get("code", result.get("Code"))
    if code is not None and str(code) != "0":
        if str(code) in ("1001", "1002") and action == "status":
            raise ExpiredToken("AT 已失效")
        if str(code) in ("9074", "9095"):
            raise CheckinError("服务端限制 (" + str(code) + ")，停止本次请求")
        raise CheckinError("服务端拒绝签到，检查授权及账号状态")
    data = result.get("data") or result.get("Result") or result
    if not isinstance(data, dict):
        raise CheckinError("未识别签到响应")
    return data

def checked(data):
    # Only an explicit account-level flag counts as checked in.
    return next((data[k] for k in ("checked_in", "is_checked_in", "user_checked_in")
                 if type(data.get(k)) is bool), None)

def checkin(account, accounts):
    expires = expiry(account)
    refreshed = bool(expires and expires <= time.time() + 7200)
    if refreshed:
        refresh(account, accounts)
    try:
        status = request_checkin(account, "status")
    except ExpiredToken:
        if refreshed:
            raise CheckinError("续期后认证仍失败；停止本次请求并检查授权") from None
        refresh(account, accounts)
        status = request_checkin(account, "status")
    state = checked(status)
    if state is True:
        return "今日已签到"
    if state is not False:
        raise CheckinError("未识别账号签到状态；为避免误领已停止")
    if status.get("enable") is False:
        raise CheckinError("服务端未开放签到")
    if status.get("did_checked_in") is True:
        raise CheckinError("设备今日已有签到记录")
    request_checkin(account, "claim")
    if checked(request_checkin(account, "status")) is not True:
        raise CheckinError("未能确认签到成功")
    return "签到成功"

def configure():
    from local_auth import select_device, CheckinError as LocalAuthError
    print("请准备自己的合法 Trae CN OAuth 凭证；设备号将自动检测。")
    accounts = []
    while True:
        source = int(input("客户端（1=TRAE CN，2=SOLO CN）：").strip())
        if source not in CLIENTS:
            raise CheckinError("客户端类型无效")
        try:
            device, _ = select_device({a["deviceId"] for a in accounts}, source)
        except LocalAuthError as error:
            raise CheckinError(str(error)) from None
        at = getpass.getpass("Access Token: ").strip()
        rt = getpass.getpass("Refresh Token: ").strip()
        uid = uid_from(at) or input("账号 UID: ").strip()
        accounts.append({"uid": uid, "accessToken": at, "refreshToken": rt,
                         "deviceId": device, "req_source": source})
        if input("继续添加账号？[y/N] ").strip().lower() != "y":
            break
    validate(accounts)
    print("以下凭证仅复制到私有仓库 Secret：")
    for account in accounts:
        fields = [account["uid"], account["accessToken"], account["refreshToken"],
                  account["deviceId"], str(account["req_source"])]
        if any(":" in field or "\n" in field or "\r" in field for field in fields):
            raise CheckinError("凭证包含不支持的分隔符")
        print(":".join(fields))

def main():
    if sys.argv[1:] == ["--configure"]:
        configure()
        return 0
    if os.getenv("TRAE_PRIVATE_REPO") != "true" or os.getenv("GITHUB_ACTIONS") != "true":
        raise CheckinError("禁止在公开仓库运行")
    accounts = load_accounts()
    if not STATE.exists():
        save(accounts)
    rows = []
    for index, account in enumerate(accounts, 1):
        try:
            message = checkin(account, accounts)
        except CheckinError as error:
            message = "失败：" + str(error)
            print(f"账号 {index}: {message}")
            rows.append(message)
            if isinstance(error, StateWriteError):
                break
            continue
        print(f"账号 {index}: {message}")
        rows.append(message)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as report:
            report.write("## Trae CN 每日签到\n\n")
            for index, message in enumerate(rows, 1):
                report.write(f"- 账号 {index}: {message}\n")
    return int(len(rows) != len(accounts) or any(x.startswith("失败") for x in rows))

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (CheckinError, ValueError, OSError, KeyError) as error:
        print(str(error) if isinstance(error, CheckinError) else "配置或运行异常，请检查输入")
        sys.exit(1)
