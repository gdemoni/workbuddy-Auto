#!/usr/bin/env python3
"""Local, interactive Trae CN OAuth setup (macOS / Windows).
Run only on your computer. Never run this helper in CI.
"""
import json
import os
import platform
import re
import secrets
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

from daily import CLIENTS, EXCHANGE, CheckinError, claims, post, uid_from, validate

PORT = 18080
DEVICE_PATTERN = re.compile(r"iCubeAuthInfo://icube-dc:([0-9]{12,20})$")

def devices():
    # Read only registered identifiers, not encrypted credential values.
    if platform.system() == "Darwin":
        roots = [Path.home() / "Library" / "Application Support"]
    elif platform.system() == "Windows":
        roots = [Path(os.environ[k]) for k in ("APPDATA", "LOCALAPPDATA")
                 if os.environ.get(k)]
    else:
        roots = [Path.home() / ".config"]
    result = {}
    for root in roots:
        try:
            apps = list(root.iterdir())
        except OSError:
            continue
        for app in apps:
            if "trae" not in app.name.lower():
                continue
            path = app / "User" / "globalStorage" / "storage.json"
            try:
                doc = json.loads(path.read_text(encoding="utf-8-sig"))
                if not isinstance(doc, dict):
                    continue
            except (OSError, ValueError):
                continue
            machine = doc.get("telemetry.machineId") or doc.get("machineId") or ""
            for key, value in doc.items():
                match = DEVICE_PATTERN.fullmatch(key)
                if match:
                    device = match.group(1)
                elif key.rstrip(":") == "iCubeAuthInfo://icube-dc":
                    device = str(value).strip()
                    if not re.fullmatch(r"[0-9]{12,20}", device):
                        continue
                else:
                    continue
                result[device] = (app.name, machine if isinstance(machine, str) else "")
    return result

def select_device(used, source=None):
    found = {key: info for key, info in devices().items() if key not in used}
    if not found:
        raise CheckinError("没有检测到可用的真实 Aha 设备号。请先在本机 Trae 客户端正常登录，确认设备已注册，然后重试。")
    # Prefer known matching product directories if there are multiple clients.
    if source is not None:
        preferred = {key: info for key, info in found.items()
                     if ("solo" in info[0].lower() or "traework" in info[0].lower()) == (source == 2)}
        if preferred:
            found = preferred
    options = sorted(found)
    if len(options) == 1:
        key = options[0]
        print(f"已自动识别真实设备：{found[key][0]} / ...{key[-4:]}")
        return key, found[key][1]
    for i, key in enumerate(options, 1):
        print(f"{i}. {found[key][0]} / ...{key[-4:]}")
    try:
        index = int(input("检测到多个真实设备，请选择对应设备序号：").strip()) - 1
    except ValueError:
        raise CheckinError("设备序号无效") from None
    if not 0 <= index < len(options):
        raise CheckinError("设备序号无效")
    key = options[index]
    return key, found[key][1]

def parse_callback(query):
    args = parse_qs(query)
    def one(name):
        return args.get(name, [""])[0]
    def obj(name):
        try:
            value = json.loads(one(name))
            return value if isinstance(value, dict) else {}
        except ValueError:
            return {}
    user = obj("userInfo")
    jwt = obj("userJwt")
    region = obj("userRegion") or user.get("userRegion") or {}
    if isinstance(region, dict):
        region = region.get("region", "")
    if region and str(region).upper() != "CN":
        raise CheckinError("不是中国区授权")
    at = jwt.get("Token") or jwt.get("AccessToken") or one("accessToken")
    rt = one("refreshToken") or one("refresh_token") or jwt.get("RefreshToken") or one("data")
    uid = str(user.get("UserID") or jwt.get("UserID") or uid_from(at or "") or "")
    if not isinstance(rt, str) or not rt:
        raise CheckinError("回调未返回 RT")
    return {"accessToken": at or "", "refreshToken": rt, "uid": uid}

def authorize(source, device, machine):
    # A new interactive browser authorization, independent of the desktop RT.
    # Only a loopback callback is accepted; never log callback URLs or tokens.
    trace = secrets.token_hex(16)
    callback = f"http://127.0.0.1:{PORT}/authorize"
    params = {
        "login_version": "1", "auth_from": "trae" if source == 1 else "solo",
        "login_channel": "native_ide", "auth_type": "local",
        "client_id": CLIENTS[source], "redirect": "0",
        "login_trace_id": trace, "auth_callback_url": callback,
        "device_id": device, "x_device_id": device,
    }
    if machine:
        params.update(machine_id=machine, x_machine_id=machine)
    captured = {}
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass
        def do_GET(self):
            url = urlsplit(self.path)
            if url.path != "/authorize" or self.headers.get("Host") != f"127.0.0.1:{PORT}":
                self.send_error(404)
                return
            try:
                returned = parse_qs(url.query).get("login_trace_id", [""])[0]
                if returned and returned != trace:
                    raise CheckinError("登录请求不匹配")
                captured.update(parse_callback(url.query))
            except CheckinError:
                self.send_error(400, "Authorization response not accepted")
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(b"<script>history.replaceState(null,'','/authorize')</script>Authorization received. Return to the terminal.")
    with HTTPServer(("127.0.0.1", PORT), Handler) as server:
        server.timeout = 1
        link = "https://www.trae.cn/authorization?" + urlencode(params)
        print("请在打开的 Trae 官网完成自己的账号登录与授权（限时五分钟）。")
        if not webbrowser.open(link):
            print("请在本机浏览器打开：", link)
        deadline = time.monotonic() + 300
        while not captured and time.monotonic() < deadline:
            server.handle_request()
    if not captured:
        raise CheckinError("未收到有效授权回调")
    if not captured["accessToken"]:
        response = post(EXCHANGE, {
            "ClientID": CLIENTS[source], "ClientSecret": "-",
            "UserID": captured["uid"], "RefreshToken": captured["refreshToken"],
        })
        data = response.get("Result") or response.get("data") or {}
        captured["accessToken"] = data.get("Token") or data.get("AccessToken") or ""
        captured["refreshToken"] = data.get("RefreshToken") or captured["refreshToken"]
        captured["expiresAt"] = data.get("TokenExpireAt") or 0
    token_uid = uid_from(captured["accessToken"])
    if captured["uid"] and token_uid and captured["uid"] != token_uid:
        raise CheckinError("授权 UID 不一致")
    captured["uid"] = captured["uid"] or token_uid
    captured["deviceId"] = device
    captured["req_source"] = source
    validate([captured])
    print("授权账号 UID 尾号：" + captured["uid"][-6:])
    if input("确认是刚才授权的本人账号？[y/N] ").strip().lower() != "y":
        raise CheckinError("未确认账号，取消导出")
    return captured

def main():
    if os.getenv("GITHUB_ACTIONS") == "true":
        raise CheckinError("本工具必须在本机交互执行")
    accounts = []
    while True:
        source = int(input("1=TRAE CN, 2=SOLO CN：").strip())
        if source not in CLIENTS:
            raise CheckinError("客户端类型无效")
        device, machine = select_device({a["deviceId"] for a in accounts}, source)
        account = authorize(source, device, machine)
        validate(accounts + [account])
        accounts.append(account)
        if input("继续添加账号？[y/N] ").strip().lower() != "y":
            break
    print("以下 JSON 仅供自己的私有运行仓库使用，请勿分享：")
    print(json.dumps(accounts, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n已取消")
        raise SystemExit(130)
    except CheckinError as error:
        print("配置失败：" + str(error))
        raise SystemExit(1)
    except (OSError, ValueError):
        print("配置失败：请检查客户端类型、授权回调及本机 18080 端口。")
        raise SystemExit(1)
