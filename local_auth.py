#!/usr/bin/env python3
"""Import an explicitly exported local Trae CN credential JSON.
No network, browser, or protected credential-store access.
"""
import json
import os
import platform
import re
from pathlib import Path

CLIENTS = {1: "ono9krqynydwx5", 2: "en1oxy7wnw8j9n"}

class CheckinError(Exception):
    pass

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

def required_string(record, *keys):
    for key in keys:
        value = record.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
        if key in ("uid", "UserID", "userId", "user_id") and type(value) is int:
            return str(value)
    raise CheckinError("导出文件缺少字段：" + keys[0])

def read_export(path):
    # Only a JSON document explicitly selected by the user is accepted.
    if path.suffix.lower() != ".json":
        raise CheckinError("请选择明确导出的 JSON 文件")
    try:
        if path.stat().st_size > 2 * 1024 * 1024:
            raise CheckinError("导出文件过大")
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        raise CheckinError("无法打开或解析导出 JSON") from None
    if isinstance(data, dict):
        data = data.get("accounts", [data])
    if not isinstance(data, list) or not data or not all(isinstance(a, dict) for a in data):
        raise CheckinError("导出文件应为账号对象或账号数组")
    return data

def main():
    if os.getenv("GITHUB_ACTIONS") == "true":
        raise CheckinError("本工具仅供本机交互运行")
    print("此工具离线导入你主动导出的 Trae CN 凭证 JSON，不会打开浏览器。")
    accounts = []
    while True:
        path = input("请填写已经合法导出的凭证 JSON 文件路径：").strip().strip('"').strip("'")
        if not path:
            raise CheckinError("没有提供导出文件，无法获取 AT / RT")
        for item in read_export(Path(path).expanduser()):
            src = item.get("req_source")
            if src not in CLIENTS:
                src = int(input("客户端类型（1=TRAE CN, 2=SOLO CN）：").strip())
            if src not in CLIENTS:
                raise CheckinError("客户端类型无效")
            uid = required_string(item, "uid", "UserID", "userId", "user_id")
            if uid in {a["uid"] for a in accounts}:
                raise CheckinError("账号 UID 重复")
            at = required_string(item, "accessToken", "AccessToken", "Token", "access_token")
            rt = required_string(item, "refreshToken", "RefreshToken", "refresh_token")
            device, _ = select_device({a["deviceId"] for a in accounts}, src)
            accounts.append({"uid": uid, "accessToken": at, "refreshToken": rt,
                             "deviceId": device, "req_source": src})
            print("已导入账号 UID 尾号：" + uid[-6:])
        if input("继续导入其他账号？[y/N] ").strip().lower() != "y":
            break
    print("以下 JSON 仅用于自己的私有运行仓库，请勿分享：")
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
        print("配置失败：请检查导出文件及输入")
        raise SystemExit(1)
