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
    A[导入本机明确导出的凭证] --> B[GitHub Secret]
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

### 2. 本机导入 AT / RT（离线模式）

本机必须已经拥有通过合法方式明确导出的凭证 JSON，包含 UID、AT 和 RT。脚本离线读取你主动选择的文件，并自动检测本机注册的真实 Aha 设备号。不打开浏览器，不重新登录，不读取或解密客户端受保护的登录存储。

> 注意：目前未验证 TRAE 桌面客户端是否提供官方 AT/RT 导出功能。因此仅在已有明确导出文件时可完成本步骤；已登录客户端本身不代表可直接获取 AT/RT。复制桌面端 RT 还可能导致客户端与 CI 的续期相互影响。

导出文件格式示例（占位值，不可直接使用）：

```json
{"uid":"账号UID","accessToken":"AT","refreshToken":"RT","req_source":1}
```

普通 TRAE CN 对应 `req_source=1`，SOLO CN 对应 `req_source=2`。

<details>
<summary><strong>🍎 macOS 获取命令（首次配置）</strong></summary>

安装 Python 3.11+，打开 macOS 终端，完整复制粘贴下面的代码块并回车。无需 Git、无需下载项目；临时脚本会自动清理。

```bash
(
  umask 077
  tmp=$(mktemp -t trae-cn-auth) || exit 1
  trap 'rm -f "$tmp"' EXIT
  cat > "$tmp" <<'TRAE_PY'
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
TRAE_PY
  python3 "$tmp"
)
```

1. 输入自己已经明确导出的 JSON 文件路径（可将文件拖到终端）。
2. 如果文件未包含客户端类型，选择 1 或 2。
3. 脚本自动读取真实设备号；只有多个可用设备时需选择序号。
4. 核对账号 UID 尾号，可以继续导入其他账号。
5. 复制终端最终输出的完整 JSON 到私有仓库的 `TRAE_ACCOUNTS` Secret。

</details>

<details>
<summary><strong>🪟 Windows 获取命令（首次配置）</strong></summary>

安装 Python 3.11+，打开 Windows PowerShell，完整复制粘贴下面的代码块并回车。无需 Git、无需下载项目；临时脚本会自动清理。

```powershell
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("trae-cn-auth-" + [guid]::NewGuid().ToString("N") + ".py")
try {
@'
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
'@ | Set-Content -LiteralPath $tmp -Encoding UTF8
    if (Get-Command py -ErrorAction SilentlyContinue) {
        py -3 $tmp
    } else {
        python $tmp
    }
} finally {
    Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
}
```

离线导入步骤与 macOS 一致。

</details>

<details>
<summary><strong>🔄 后续维护：生成 JSON 文件内容</strong></summary>

再次完整复制并执行对应系统的上述代码块，导入新账号的凭证 JSON 后复制输出。已有账号续期状态存放在私有仓库的 `trae_refresh_tokens.json`，不要用初始 Secret 覆盖最新 RT。暂停 CI 后，把新增或重新授权的记录按 UID 合并到私有状态文件，再恢复运行。

已下载项目的用户也可以直接运行 `local_auth.py`，它同样离线读取指定的 JSON 并自动识别设备号。

</details>

<details>
<summary><strong>🛠 常见导入问题</strong></summary>

- 找不到设备号：先正常打开并登录 Trae 客户端，确认已完成设备注册；脚本不会要求手动输入设备号；若仍未检测到，请确认使用的是中国版并重新登录客户端后再试。
- 没有导出 JSON：本工具无法凭空获得 AT / RT；需先通过合法、受支持的方式取得凭证。
- 导入文件缺少字段：确认文件包含 UID、AT、RT；不要分享含有 Token 的文件或终端输出。
- 本机配置成功不代表云端一定能够签到，首次请手动运行 Actions 验证。

</details>

### 3. 配置 GitHub Secret

进入自己的私有运行仓库：

Settings → Secrets and variables → Actions → New repository secret

| Name | Secret |
| --- | --- |
| `TRAE_ACCOUNTS` | 上一步生成的完整 JSON 数组 |

示例（占位值，不可直接运行）：

```json
[
  {
    "uid": "账号UID",
    "accessToken": "自己的AT",
    "refreshToken": "自己的RT",
    "deviceId": "实际的Aha设备号",
    "req_source": 1
  }
]
```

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
