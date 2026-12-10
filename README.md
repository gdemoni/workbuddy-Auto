# 🌱 Trae CN Auto

> 把每日签到交给 GitHub Actions。首次配置后，云端按计划读取账号、检查 Token 有效期并尝试领取每日积分，无需常开电脑或购买服务器。

![Python](https://img.shields.io/badge/Python-3.11-blue)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 它能做什么

| 功能 | 说明 |
| --- | --- |
| 🌞 每日签到 | 先查状态，再尝试签到；以服务端确认的结果为准 |
| 🔄 Token 续期 | AT 临近过期时用 RT 换取新 AT，若 RT 轮换则同步保存 |
| 👥 多账号 | 每个账号独立配置 UID、AT、RT、真实设备号、客户端类型 |
| ☁️ 云端执行 | GitHub Actions 定时运行，不需要电脑持续在线 |
| 📊 运行报告 | Actions 日志和 Summary 按账号展示结果，不输出 Token |

每天北京时间 07:00、12:00、23:30 触发。仅针对 Trae CN 的每日签到，不包含其他任务或 Trae 国际版。

> 当前为待实测模板：协议来自社区开源实现，尚未在本模板内完成真实账号云端验证。RT 有效期、设备校验及云端是否被接受均由 Trae 服务端决定。

## ⚙️ 执行原理

<details>
<summary><strong>⚙️ 云端执行与签到原理（点击展开）</strong></summary>

```mermaid
flowchart TD
    A[本机 OAuth 浏览器授权] --> B[GitHub Secret]
    B --> C[首次生成私有 JSON]
    C --> D[CI 读取账号]
    D --> E{AT 即将过期?}
    E -- 是 --> F[RT 换取新 AT]
    F --> G[立即保存新 AT 与 RT]
    G --> H[查询签到状态]
    E -- 否 --> H
    H --> I{今日已签到?}
    I -- 是 --> J[输出结果]
    I -- 否 --> K[请求每日签到]
    K --> L[复查结果]
    L --> J
```

AT 负责请求接口，RT 用于续期。Trae 可能同时下发新 RT，因此每次续期都要保存服务端最新凭证。续期被拒绝需要重新授权。若服务端要求设备验证或拒绝访问，脚本停止本轮，不伪造设备标识。

</details>

## 🚀 五分钟部署

<details>
<summary><strong>📖 配置教程（点击展开）</strong></summary>

### 1. 创建私有仓库

使用本仓库模板，务必勾选 Include all branches，并设置新仓库为 Private。创建后将 trae-cn-auto 设置为新仓库默认分支，因为 GitHub 的 schedule 只运行默认分支的工作流。不要在公开模板保存任何真实凭证。

### 2. 获取 UID:AT:RT:DeviceID:ReqSource

使用独立 CLI OAuth 登录：在浏览器登录自己的 Trae CN 账号并授权，由登录工具接收本机回调，再将授权结果转换为本项目的账号 JSON。不会解密客户端登录存储。仍需要本机已正常注册的真实 Aha 设备号，脚本自动识别设备信息；普通 TRAE CN 对应 `req_source=1`，SOLO CN 对应 `req_source=2`。

> 此方式采用社区第三方工具（固定源码版本 0.2.12），并非 Trae 官方签到 API；请先查看上游风险声明。OAuth 凭证格式、设备归属、刷新及云端签到兼容性尚未完成真实账号联调。遇到授权失败、缺少字段或设备验证，请停止并检查，不要绕过服务端限制。

准备 Git、Node.js 22+（含 npm）及 Python 3.11+。命令会临时下载固定版本、安装依赖、执行 OAuth 登录并清理临时文件。仅在可信个人电脑上运行。

<details>
<summary><strong>🍎 macOS 获取命令（首次配置 / 生成 JSON）</strong></summary>

打开终端，复制完整代码块，首次配置选择 1，后续新增或重新授权账号选择 2。

```bash
(
  set -e
  umask 077
  work=$(mktemp -d -t trae-cn-oauth)
  trap 'rm -rf "$work"' EXIT
  git init -q "$work/provider"
  git -C "$work/provider" fetch -q --depth=1 https://github.com/JsonLing/trae-cn-provider.git c9bb0b4052618e4881470b197c0b766628d4239f
  git -C "$work/provider" checkout -q --detach FETCH_HEAD
  (cd "$work/provider" && npm ci --omit=dev --ignore-scripts)
  export TRAE_PROVIDER_DIR="$work/provider"
  cat > "$work/setup.py" <<'TRAE_PY'
import json
import os
import platform
import subprocess
import tempfile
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
        if key in ("uid", "UserID", "userID", "userId", "user_id") and type(value) is int:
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
    provider = Path(os.environ["TRAE_PROVIDER_DIR"])
    mode = input("输出用途（1=首次配置 Secret，2=后续生成 JSON）：").strip()
    if mode not in ("1", "2"):
        raise CheckinError("输出用途无效")
    accounts = []
    while True:
        src = int(input("客户端类型（1=TRAE CN, 2=SOLO CN）：").strip())
        if src not in CLIENTS:
            raise CheckinError("客户端类型无效")
        device, _ = select_device({a["deviceId"] for a in accounts}, src)
        with tempfile.TemporaryDirectory(prefix="trae-oauth-") as cred_dir:
            env = dict(os.environ, TRAE_PROXY_CRED_DIR=cred_dir)
            print("请在浏览器授权自己的 Trae 中国版账号；不同账号请先切换登录。")
            result = subprocess.run(
                ["node", "src/cli.js", "login", "--authorize-host", "https://www.trae.cn"],
                cwd=provider, env=env, check=False)
            if result.returncode:
                raise CheckinError("OAuth 授权失败，请检查浏览器登录状态")
            path = Path(cred_dir) / "credentials.json"
            if not path.is_file():
                raise CheckinError("OAuth 未生成凭证文件，请勿使用旧凭证")
            records = read_export(path)
            if len(records) != 1:
                raise CheckinError("本次授权应只对应一个账号")
            item = records[0]
            uid = required_string(item, "uid", "UserID", "userID", "userId", "user_id")
            at = required_string(item, "accessToken", "AccessToken", "Token", "token", "access_token")
            rt = required_string(item, "refreshToken", "RefreshToken", "refresh_token")
            if uid in {a["uid"] for a in accounts}:
                raise CheckinError("账号 UID 重复，请切换浏览器账号")
            accounts.append({"uid": uid, "accessToken": at, "refreshToken": rt,
                             "deviceId": device, "req_source": src})
            print("已授权账号 UID 尾号：" + uid[-6:])
        if mode == "1" or input("继续授权其他账号？[y/N] ").strip().lower() != "y":
            break
    if mode == "1":
        print("请复制以下 UID:AT:RT:DeviceID:ReqSource 到私有仓库 Secret：")
        for account in accounts:
            fields = [account["uid"], account["accessToken"],
                      account["refreshToken"], account["deviceId"],
                      str(account["req_source"])]
            if any(":" in field or "\n" in field or "\r" in field for field in fields):
                raise CheckinError("凭证包含不支持的分隔符")
            print(":".join(fields))
    else:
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
    except (OSError, ValueError, KeyError):
        print("配置失败：请检查依赖、授权结果或输入")
        raise SystemExit(1)
TRAE_PY
  python3 "$work/setup.py"
)
```

</details>

<details>
<summary><strong>🪟 Windows 获取命令（首次配置 / 生成 JSON）</strong></summary>

打开 PowerShell，复制完整代码块，首次配置选择 1，后续新增或重新授权账号选择 2。

```powershell
$ErrorActionPreference = "Stop"
$work = Join-Path ([System.IO.Path]::GetTempPath()) ("trae-cn-oauth-" + [guid]::NewGuid().ToString("N"))
$provider = Join-Path $work "provider"
$oldProvider = $env:TRAE_PROVIDER_DIR
try {
    New-Item -ItemType Directory -Path $work | Out-Null
    git init -q $provider
    if ($LASTEXITCODE -ne 0) { throw "Git 初始化失败" }
    git -C $provider fetch -q --depth=1 https://github.com/JsonLing/trae-cn-provider.git c9bb0b4052618e4881470b197c0b766628d4239f
    if ($LASTEXITCODE -ne 0) { throw "下载 OAuth 工具失败" }
    git -C $provider checkout -q --detach FETCH_HEAD
    if ($LASTEXITCODE -ne 0) { throw "切换固定版本失败" }
    Push-Location $provider
    try {
        npm.cmd ci --omit=dev --ignore-scripts
        if ($LASTEXITCODE -ne 0) { throw "安装依赖失败" }
    } finally { Pop-Location }
    $env:TRAE_PROVIDER_DIR = $provider
    $script = Join-Path $work "setup.py"
@'
import json
import os
import platform
import subprocess
import tempfile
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
        if key in ("uid", "UserID", "userID", "userId", "user_id") and type(value) is int:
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
    provider = Path(os.environ["TRAE_PROVIDER_DIR"])
    mode = input("输出用途（1=首次配置 Secret，2=后续生成 JSON）：").strip()
    if mode not in ("1", "2"):
        raise CheckinError("输出用途无效")
    accounts = []
    while True:
        src = int(input("客户端类型（1=TRAE CN, 2=SOLO CN）：").strip())
        if src not in CLIENTS:
            raise CheckinError("客户端类型无效")
        device, _ = select_device({a["deviceId"] for a in accounts}, src)
        with tempfile.TemporaryDirectory(prefix="trae-oauth-") as cred_dir:
            env = dict(os.environ, TRAE_PROXY_CRED_DIR=cred_dir)
            print("请在浏览器授权自己的 Trae 中国版账号；不同账号请先切换登录。")
            result = subprocess.run(
                ["node", "src/cli.js", "login", "--authorize-host", "https://www.trae.cn"],
                cwd=provider, env=env, check=False)
            if result.returncode:
                raise CheckinError("OAuth 授权失败，请检查浏览器登录状态")
            path = Path(cred_dir) / "credentials.json"
            if not path.is_file():
                raise CheckinError("OAuth 未生成凭证文件，请勿使用旧凭证")
            records = read_export(path)
            if len(records) != 1:
                raise CheckinError("本次授权应只对应一个账号")
            item = records[0]
            uid = required_string(item, "uid", "UserID", "userID", "userId", "user_id")
            at = required_string(item, "accessToken", "AccessToken", "Token", "token", "access_token")
            rt = required_string(item, "refreshToken", "RefreshToken", "refresh_token")
            if uid in {a["uid"] for a in accounts}:
                raise CheckinError("账号 UID 重复，请切换浏览器账号")
            accounts.append({"uid": uid, "accessToken": at, "refreshToken": rt,
                             "deviceId": device, "req_source": src})
            print("已授权账号 UID 尾号：" + uid[-6:])
        if mode == "1" or input("继续授权其他账号？[y/N] ").strip().lower() != "y":
            break
    if mode == "1":
        print("请复制以下 UID:AT:RT:DeviceID:ReqSource 到私有仓库 Secret：")
        for account in accounts:
            fields = [account["uid"], account["accessToken"],
                      account["refreshToken"], account["deviceId"],
                      str(account["req_source"])]
            if any(":" in field or "\n" in field or "\r" in field for field in fields):
                raise CheckinError("凭证包含不支持的分隔符")
            print(":".join(fields))
    else:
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
    except (OSError, ValueError, KeyError):
        print("配置失败：请检查依赖、授权结果或输入")
        raise SystemExit(1)
'@ | Set-Content -LiteralPath $script -Encoding UTF8
    if (Get-Command py -ErrorAction SilentlyContinue) {
        py -3 $script
    } else {
        python $script
    }
    if ($LASTEXITCODE -ne 0) { throw "配置失败" }
} finally {
    $env:TRAE_PROVIDER_DIR = $oldProvider
    Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
}
```

</details>

授权后确认客户端类型与账号对应；仅在检测到多个可用真实设备时选择设备序号。核对 UID 尾号，首次配置一个账号即可，后续通过 JSON 维护多账号。首次配置时复制最终一行凭证到私有仓库的 `TRAE_ACCOUNTS` Secret。不要将真实凭证发到公开仓库、Issue 或聊天中。

<details>
<summary><strong>🔄 后续维护：生成 JSON 文件内容</strong></summary>

- **macOS：** 再次完整执行上面的 macOS 代码块，选择 2。
- **Windows：** 再次完整执行上面的 Windows PowerShell 代码块，选择 2。

生成的 JSON 包含 UID、AT、RT、DeviceID 和 ReqSource。已有账号续期状态存放在私有仓库的 `trae_refresh_tokens.json`，不要用初始 Secret 覆盖最新 RT。暂停 CI 后，把新增或重新授权的记录按 UID 合并到私有状态文件，再恢复运行。

原有 `local_auth.py` 仍保留用于已经明确导出的凭证 JSON 的离线导入；它不执行 OAuth 登录。

</details>

<details>
<summary><strong>🛠 常见授权问题</strong></summary>

- 浏览器登录失败：确认使用 Trae CN 消费版对应账号，重新授权；没有完成回调时不会生成 JSON。
- 找不到设备号：先正常打开并登录 Trae 客户端，确认设备已注册；脚本不会生成或伪造设备号。
- 凭证文件缺少 UID、AT 或 RT：停止配置，检查上游 OAuth 工具版本与授权结果，不要分享凭证文件。
- 本机授权成功不代表云端一定能签到，首次请手动运行 Actions 验证。

</details>

### 3. 配置 GitHub Secret

进入自己的私有运行仓库：

Settings → Secrets and variables → Actions → New repository secret

| Name | Secret |
| --- | --- |
| `TRAE_ACCOUNTS` | 上一步生成的 UID:AT:RT:DeviceID:ReqSource |

示例（占位值，不可直接运行）：

```text
账号UID:自己的AT:自己的RT:实际的Aha设备号:1
```

后续新增账号或更换 Token，请选择模式 2 生成 JSON，更新私有仓库的 `trae_refresh_tokens.json`。已有旧版 JSON Secret 仍可使用。

### 4. 启用并手动验证

Settings → Actions → General，确认工作流具备 Read and write permissions。
进入 Actions → Trae CN Daily → Run workflow，选择 trae-cn-auto。

首次运行生成 `trae_refresh_tokens.json`，后续 CI 优先读取该文件。确认状态显示签到成功或今日已签到后，再依赖定时执行。

</details>

## 🔄 Token 续期与后续维护

<details>
<summary><strong>🔄 自动续期与多账号 JSON（点击展开）</strong></summary>

- 第一次运行从 Secret 初始化账号 JSON。
- 后续从私有仓库的 trae_refresh_tokens.json 读取账号。
- 新 AT 或新 RT 由服务端下发，成功续期时立即提交更新。
- 新增账号或重新授权时暂停工作流，直接编辑私有仓库的 JSON，或重复本机配置命令生成新内容；不要用旧 Secret 覆盖轮换后的 RT。
- 不同账号与客户端类型必须匹配真实授权。禁止共用同一设备号，不自动创建或伪造设备号。
- RT 到期或撤销时，需要重新完成合法授权。不能保证 60 天免登录。

</details>

## 📁 仓库文件

| 文件 | 用途 |
| --- | --- |
| `local_auth.py` | macOS / Windows 本机离线凭证 JSON 导入与设备识别 |
| `daily.py` | Trae CN 账号配置、续期及签到 |
| `.github/workflows/daily.yml` | 专属云端工作流 |
| `trae_refresh_tokens.json` | 首次运行生成的私有账号状态 |
| `LICENSE` | 开源许可证 |

继承的 WorkBuddy 文件不参与本分支工作流。

## 🔐 安全注意

- **运行仓库必须保持 Private。** 本工作流在公开仓库直接跳过。
- 私有 JSON 方案会在 Git 历史保留凭证；不要邀请不可信协作者、公开仓库、分享日志或分发仓库历史。更安全的生产环境应使用专门密钥存储。
- 不要把 Token 放进公开 Issue、README 或聊天截图。
- 若服务端拒绝认证或设备，停止请求并检查授权，不绕过访问限制。
- 请遵循 Trae 的使用条款，仅用于有权管理的账号。

## 🤝 欢迎贡献

欢迎通过 Issue 和 Pull Request 提交问题及改进，请先删除账号信息和凭证。

## ❓ 常见问题

<details>
<summary><strong>为什么不是只填 AT 和 RT？</strong></summary>

Trae 签到接口还需要真实设备身份及相匹配的客户端类型。

</details>

<details>
<summary><strong>可以保证一直在云端签到吗？</strong></summary>

不能。GitHub Actions 的网络环境、设备验证及 RT 期限需要真实账号测试。如果服务端不允许云端请求，则本项目无法保证成功。

</details>

## 📄 许可证

本项目采用 [MIT License](LICENSE)。
