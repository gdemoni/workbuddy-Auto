# Qoder CN Auto

基于 GitHub Actions 的 Qoder CN（国内版）每日自动签到工具，采用 OAuth Access Token（AT）和 Refresh Token（RT），不使用 PAT。

> **必须使用独立的私有仓库。** 本项目和 WorkBuddy Auto 一样，将续期后的凭证保存到私有仓库 JSON。该文件含有明文登录凭证，不得上传到公开仓库、Issue、PR 或截图中。不要将已保存过凭证的仓库改为公开。

## 功能

| 功能 | 说明 |
| --- | --- |
| 每日签到 | 查询活动并领取服务端标记为可领取的奖励 |
| Token 续期 | AT 到期前使用 RT 刷新，保存最新返回的凭证 |
| 多账号 | 用手机号区分账号，一个 JSON 文件维护多个账号 |
| 云端运行 | 本机仅首次获取凭证，后续由 GitHub Actions 定时运行 |

> 当前为实验版本，尚未进行真实账号签到验证。Qoder 可能要求客户端设备信息或限制活动资格，仅凭 AT/RT 不保证能领取积分；程序不会伪造设备身份或绕过限制。RT 的实际有效期以服务端为准。

## 使用教程

<details>
<summary><strong>📖 配置教程（点击展开）</strong></summary>

### 1. 创建私有仓库

从本分支创建一份独立的私有仓库，并将本分支内容设为其默认分支。GitHub Actions 的 schedule 只会在默认分支触发。确认仓库可见性为 Private，并在 Settings → Actions → General 中允许 Read and write permissions。

### 2. 获取本机 Token

登录自己有权使用的 Qoder CN 桌面账号。以下命令仅在本机读取当前用户的登录态，不发送网络请求，不修改客户端。执行时按提示输入账号手机号（用于 JSON 索引），选择输出格式：

- `1`：首次配置，输出 `手机号:AT:RT`
- `2`：后续维护，输出标准 JSON

<details>
<summary><strong>🍎 macOS 获取命令（首次配置 / 后续维护）</strong></summary>

需要 Python 3、系统 OpenSSL。系统钥匙串若弹出访问授权，请确认请求来自自己刚运行的命令。

```bash
python3 - <<'PY'
import hashlib
import json
import re
import subprocess
from pathlib import Path

with open("/dev/tty", "r") as tty, open("/dev/tty", "w") as out:
    print("请输入当前账号手机号：", end="", file=out, flush=True)
    phone = tty.readline().strip()
    print("输出格式（1=首次配置，2=JSON）：", end="", file=out, flush=True)
    mode = tty.readline().strip()

if not re.fullmatch(r"\+?[0-9]{5,20}", phone) or mode not in ("1", "2"):
    raise SystemExit("手机号或输出格式不正确")

root = Path.home() / "Library" / "Application Support"
paths = [root / name / "auth.v1.dat" for name in
         ("com.qodercn.app.stable", "com.qoder.cn.app.stable")]
path = next((p for p in paths if p.is_file()), None)
if path is None:
    raise SystemExit("未找到新版 Qoder CN 登录态，请先登录客户端")

blob = path.read_bytes()
if not blob.startswith(b"v10"):
    raise SystemExit("不支持当前客户端凭证格式")

try:
    password = subprocess.check_output(
        ["security", "find-generic-password", "-s", "Qoder CN App Safe Storage",
         "-a", "Qoder CN App Key", "-w"], timeout=60).rstrip(b"\r\n")
    key = hashlib.pbkdf2_hmac("sha1", password, b"saltysalt", 1003, 16)
    plain = subprocess.check_output(
        ["openssl", "enc", "-d", "-aes-128-cbc", "-K", key.hex(),
         "-iv", "20" * 16], input=blob[3:], stderr=subprocess.DEVNULL)
    auth = json.loads(plain)
    at, rt = auth["token"], auth["refreshToken"]
except (subprocess.SubprocessError, ValueError, KeyError):
    raise SystemExit("无法读取登录态，请确认客户端版本和钥匙串授权") from None

if not isinstance(at, str) or not isinstance(rt, str) or not at.startswith("dt-") or not rt.startswith("drt-"):
    raise SystemExit("未找到有效的设备 OAuth AT/RT")
if mode == "1":
    print(f"{phone}:{at}:{rt}")
else:
    print(json.dumps({phone: {"access_token": at, "refresh_token": rt}},
                     ensure_ascii=False, indent=2))
PY
```

</details>

<details>
<summary><strong>🪟 Windows 获取命令（首次配置 / 后续维护）</strong></summary>

需要 PowerShell 7.4 或以上（使用当前登录 Windows 用户执行）。

```powershell
$ErrorActionPreference = "Stop"
$phone = (Read-Host "请输入当前账号手机号").Trim()
$mode = (Read-Host "输出格式（1=首次配置，2=JSON）").Trim()
if ($phone -notmatch '^\+?[0-9]{5,20}$' -or $mode -notin @("1","2")) {
    throw "手机号或输出格式不正确"
}
$root = @("com.qodercn.app.stable", "com.qoder.cn.app.stable") |
    ForEach-Object { Join-Path $env:APPDATA $_ } |
    Where-Object { Test-Path (Join-Path $_ "auth.v1.dat") } |
    Select-Object -First 1
if (-not $root) { throw "未找到新版 Qoder CN 登录态，请先登录客户端" }

Add-Type -AssemblyName System.Security.Cryptography.ProtectedData
$localState = Get-Content -Raw (Join-Path $root "Local State") | ConvertFrom-Json
$wrapped = [Convert]::FromBase64String($localState.os_crypt.encrypted_key)
if ([Text.Encoding]::ASCII.GetString($wrapped,0,5) -ne "DPAPI") {
    throw "不支持当前客户端的密钥格式"
}
$key = [Security.Cryptography.ProtectedData]::Unprotect(
    [byte[]]$wrapped[5..($wrapped.Length-1)],
    $null, [Security.Cryptography.DataProtectionScope]::CurrentUser)
$blob = [IO.File]::ReadAllBytes((Join-Path $root "auth.v1.dat"))
if ($blob.Length -le 31 -or [Text.Encoding]::ASCII.GetString($blob,0,3) -ne "v10") {
    throw "不支持当前客户端凭证格式"
}
$nonce = [byte[]]$blob[3..14]
$cipher = [byte[]]$blob[15..($blob.Length-17)]
$tag = [byte[]]$blob[($blob.Length-16)..($blob.Length-1)]
$plain = [byte[]]::new($cipher.Length)
$aes = [Security.Cryptography.AesGcm]::new($key,16)
try { $aes.Decrypt($nonce,$cipher,$tag,$plain) } finally { $aes.Dispose() }
$auth = [Text.Encoding]::UTF8.GetString($plain) | ConvertFrom-Json
$at = $auth.token
$rt = $auth.refreshToken
if ($at -notlike "dt-*" -or $rt -notlike "drt-*") {
    throw "未找到有效的设备 OAuth AT/RT"
}
if ($mode -eq "1") {
    Write-Output ("${phone}:${at}:${rt}")
} else {
    @{ $phone = @{ access_token = $at; refresh_token = $rt } } |
        ConvertTo-Json -Depth 4
}
```

</details>

这两段命令面向使用 `auth.v1.dat` 的新版客户端。老版本的存储布局可能不同，遇到格式不支持时请勿尝试将凭证上传给其他人。根据公开项目的存储格式说明编写，尚未在真实 macOS / Windows 客户端验证。

### 3. 首次配置 GitHub Secret

在私有仓库进入 Settings → Secrets and variables → Actions → New repository secret。

- **Name:** `QODER_REFRESH_TOKEN`
- **Secret:** 粘贴第 2 步选择模式 1 的完整输出。

多个账号可在首次配置时逐行填写：

```text
13800138000:dt-示例AT:drt-示例RT
13900139000:dt-示例AT:drt-示例RT
```

不要将真实 Token 写入 README 或公开仓库。

### 4. 运行 Actions

进入 Actions → Qoder CN Daily → Run workflow。首次运行会生成并保存 `qoder_refresh_tokens.json`。之后默认北京时间 07:00、12:00、23:30 执行，服务端已领取的活动不会重复提交；无可领取活动不等于签到成功。

### 5. 后续添加或更新账号

首次生成 JSON 后，CI 优先读取仓库中的 `qoder_refresh_tokens.json`，不再读取启动 Secret。

在本机登录待添加或更新的账号，运行第 2 步命令并选择模式 2。将新账号对象合并到私有仓库的 JSON；若手机号已存在，替换该手机号下的 AT、RT，并删除旧的 `expires` 字段。不要覆盖其他账号。

```json
{
  "13800138000": {
    "access_token": "dt-example-at",
    "refresh_token": "drt-example-rt"
  },
  "13900139000": {
    "access_token": "dt-example-at-2",
    "refresh_token": "drt-example-rt-2"
  }
}
```

脚本刷新 AT 后会写入 `expires`（Unix 秒），如服务端返回新 RT 则同时更新；若未返回新 RT，则保留原 RT。每次续期后立刻提交 JSON，减少后续签到失败导致凭证状态丢失的风险。

</details>

## 执行原理

<details>
<summary><strong>⚙️ 云端签到与 Token 自动续期原理（点击展开）</strong></summary>

1. **首次初始化**：GitHub Actions 读取 `QODER_REFRESH_TOKEN`，按手机号解析 AT 和 RT，并生成 `qoder_refresh_tokens.json`。
2. **凭证读取**：后续运行优先读取私有仓库中的 JSON，逐个处理账号，不重复使用首次配置的 Secret。
3. **自动续期**：当 AT 接近过期或认证失败且符合续期条件时，使用 RT 请求新 AT。若服务端返回新 RT，则一并更新；否则保留原 RT。
4. **每日签到**：使用有效 AT 查询 Qoder CN 活动，仅领取服务端标记为可领取的奖励，不重复提交已经领取的活动。
5. **状态保存**：续期成功后及时提交最新 JSON，使下一次工作流继续使用更新后的凭证；RT 失效时才需要重新获取并替换对应账号的凭证。

整个签到流程在 GitHub Actions 云端运行，本机仅用于首次或后续获取凭证。实际奖励领取和凭证有效期由服务端决定。

</details>

## 项目结构

```text
.github/workflows/qoder-cn.yml  GitHub Actions 云端运行
qoder_daily.py                  Qoder CN 签到及续期主程序
qoder_refresh_tokens.json       私有仓库运行时生成（不要公开）
README.md                       配置教程
LICENSE                         开源许可证
```

## 安全说明

- 仅用于自己的账号；手机号只用于区分 JSON 中的账号。
- RT 可以用于获取新的 AT。由于本项目按私有仓库明文 JSON 方案保存，所有有仓库读取权限的人都可能访问凭证及历史版本；若意外公开应立即撤销并重新登录。
- 不保证 RT 永久有效；收到认证失败时应重新登录并替换 JSON 中对应账号的 Token。
- 本项目参考 [TraeWorkAssistant](https://github.com/smart-open/TraeWorkAssistant) 和 [Qoder 平台研究文档](https://github.com/NextAgentX/qoder-trae-workbuddy-switch/blob/main/docs/specs/QODER-PLATFORM.md)，不属于 Qoder 官方项目。

## License

MIT
