# 🌱 Daily-Auto

> 把每天重复点击的工作交给 GitHub。  
> 将签到任务部署在 **GitHub Actions 云端 CI（持续集成）** 环境中，只需配置一次账号凭证与定时工作流，即可由 GitHub 自动启动任务，实现一个仓库、多平台、多账号的每日自动签到、奖励领取与积分记录。  
> 无需自建服务器、购买云主机，也无需保持电脑开机；在 GitHub Actions 免费额度内，即可实现 **零成本的云端自动签到**。

![Python](https://img.shields.io/badge/Python-3.11-blue) ![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF) ![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 它能做什么

| 功能 | 说明 |
| --- | --- |
| 🌐 多平台签到 | 一个 GitHub 仓库，统一管理多个平台的每日自动签到 |
| 👥 多账号管理 | 每个平台可独立配置多个已授权账号 |
| ⏰ 云端定时运行 | 通过 GitHub Actions 自动执行，无需保持电脑开机 |
| 🎁 奖励领取 | 自动领取平台支持的签到积分与活动奖励 |
| 🔄 凭证维护 | 按平台授权规则自动续期，失效时提示重新配置 |
| 📊 运行记录 | 记录签到状态、领取结果及失败原因 |

## 支持的应用

| 平台 | 状态 | 支持功能 | 免费额度与活动福利 |
| --- | :---: | --- | --- |
| [WorkBuddy](https://github.com/gdemoni/workbuddy-Auto/tree/clean-template) | ✅ 已支持 | 每日自动签到、成长中心任务自动完成（旅行、盲盒、任务领奖）、奖励领取、积分统计、多账号 | 体验版每月基础 **500 积分**，另有每日签到奖励及成长中心任务奖励；具体数额以客户端为准。[额度说明](https://www.workbuddy.cn/pricing/) |
| [Qoder CN](https://github.com/gdemoni/workbuddy-Auto/tree/qoder-cn-auto) | ✅ 已支持 | 每日自动签到领取 **100 Credits**、多账号、凭证续期 | 每日 **100 通用积分（Credits）**，北京时间 10:00 刷新，奖励有效期 30 天。2026 年 11 月 19 日起免费体验版不再参与，符合资格的试用、付费或会员卡用户可领取。[活动规则](https://docs.qoder.cn/zh/events/100credits)<br>🎁 额外活动福利：**10 元超市卡、18 元外卖免费券**，按活动要求完成累计 3 天与 Qoder 对话、创建自动化任务等即可参与领取（需手动完成，暂未纳入自动化；以活动页面为准）。 |
| [TRAE CN](https://github.com/gdemoni/workbuddy-Auto/tree/trae-cn-auto) | ✅ 已支持 | 每日自动签到、多账号、凭证续期 | 据官方社区支持说明，免费用户每日 **100 积分**，付费用户 200 积分，有效期 31 个自然日；以客户端为准。[规则说明](https://forum.trae.cn/t/topic/610867) |
| [华为云码道](https://github.com/gdemoni/workbuddy-Auto/tree/codearts-auto) | ✅ 已支持 | 每日自动签到领取积分、多账号、长期 AK/SK 鉴权 | 体验/轻享版每日 **50 积分**，畅享/优享版 100 积分，尊享版 150 积分；当日有效，当前活动至 2026 年 12 月 31 日。[活动规则](https://support.huaweicloud.com/offers-codeartsagent/codeartsagent_offers_0004.html) |
|  |  |  |  |

> 规则更新于 2026-12-11，奖励与参与资格以对应平台最新活动为准。点击应用名称查看独立分支及配置教程。

## 💡 欢迎推荐更多应用

如果你希望 Daily-Auto 支持其他平台的每日签到、积分领取或奖励活动，欢迎提交 [功能需求 Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose)，提供平台名称、官方链接、签到入口及活动规则。也欢迎通过 Pull Request 贡献新的平台适配，一起丰富 Daily-Auto 的应用生态。

## 🚀 快速部署

### 1. 用模板创建自己的仓库

点击仓库页面右上角：

```text
Use this template → Create a new repository
```

- 仓库名称可自行填写。
- 可见性选择 **Private（私有）**。
- 确认所需平台代码和工作流已包含在自己的运行仓库中；独立平台尚未合并时，请按对应分支教程部署。
- 点击 `Create repository` 完成创建。

### 2. 获取 Token（配置教程）

只需展开需要使用的平台，选择自己的操作系统，并按教程获取本人账号授权凭证。不同平台独立配置，无需全部配置。请勿公开实际 Token 或访问密钥。

<details>
<summary>🌱 WorkBuddy（点击展开）</summary>

先在电脑上安装并登录 WorkBuddy，进入主界面后再运行对应命令。按提示填写**当前登录账号的手机号**。

以下四段命令均可**独立运行**，自行读取并处理本机凭据，不依赖其他命令或剪贴板已有内容。支持明文及受支持的 `$wbEncrypted / suite 1` 加密字段；其他客户端版本可能需要进一步适配。

命令只读取认证文件，不修改客户端登录状态、不发送网络请求。加密字段通过本机 WorkBuddy 客户端运行时处理。提取成功不代表已通过服务端有效性验证。

##### 首次配置：获取 手机号:AT:RT

仅在首次配置 GitHub Secret 时，按系统选择下面一段命令。输出格式为 `手机号:AT:RT`，复制完整一行到第 3 步的 `WORKBUDDY_REFRESH_TOKEN`。

<details>
<summary><strong>🍎 macOS 获取命令（首次配置）</strong></summary>

打开 Terminal，确认有 Python 3。完整复制代码块，包含第一行 `python3 - <<'PY'` 和最后一行 `PY`。

```bash
python3 - <<'PY'
import json
import os
import plistlib
import re
import subprocess
import sys
from pathlib import Path

def fail(msg):
    sys.exit("提取失败：" + msg)

try:
    with open("/dev/tty", "w") as tty:
        tty.write("请输入当前 WorkBuddy 账号的手机号：")
        tty.flush()
    with open("/dev/tty", "r") as tty:
        phone = tty.readline().strip()
except OSError:
    fail("无法读取手机号，请在 Mac 终端运行。")
if not re.fullmatch(r"\+?[0-9]{5,20}", phone):
    fail("手机号为空或格式不正确。")

path = Path.home() / "Library/Application Support/CodeBuddyExtension/Data/Public/auth/workbuddy-desktop.info"
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except Exception:
    fail("无法读取认证文件，请先登录 WorkBuddy。")
auth = data.get("auth") or {}
values = {}
for field in ("accessToken", "refreshToken"):
    top = data.get(field)
    values[field] = top if isinstance(top, str) and top else auth.get(field)
    if values[field] is None:
        fail("认证文件缺少 " + field)

js = r"""
const crypto = require('crypto');
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', s => input += s);
process.stdin.on('end', () => {
  let key;
  try {
    function decrypt(v) {
      if (typeof v === 'string') return v;
      if (!v || v.$wbEncrypted !== 1) throw Error('UNSUPPORTED_FORMAT');
      const e = JSON.parse(Buffer.from(v.envelope,'base64').toString('utf8'));
      if (e.suite !== 1) throw Error('UNSUPPORTED_SUITE');
      if (!key) {
        const p = JSON.parse(process._linkedBinding('electron_browser_workbuddy_storage').loggerGet());
        if (p.version !== 1 || typeof p.atRestSecretKey !== 'string')
          throw Error('RUNTIME_UNAVAILABLE');
        key = crypto.createHash('sha256').update(p.atRestSecretKey,'utf8').digest();
      }
      if (crypto.createHash('sha256').update(key).digest('hex').slice(0,16) !== e.keyId)
        throw Error('KEY_MISMATCH');
      function lp(s) {
        const b = Buffer.from(s,'utf8'), n = Buffer.alloc(4);
        n.writeUInt32BE(b.length);
        return Buffer.concat([n,b]);
      }
      const aad = Buffer.concat([
        Buffer.from('WB-AAD\0','ascii'), Buffer.from([1]),
        lp('WBEV1'), lp('sym-v1'), Buffer.from([0,0,0,1]),
        lp(e.keyId), Buffer.from([2,0,0])
      ]);
      const c = crypto.createDecipheriv('aes-256-gcm',key,Buffer.from(e.nonce,'base64'),{authTagLength:16});
      c.setAAD(aad);
      c.setAuthTag(Buffer.from(e.authTag,'base64'));
      const plain = Buffer.concat([c.update(Buffer.from(e.ciphertext,'base64')),c.final()]);
      try { return plain.toString('utf8'); }
      finally { plain.fill(0); }
    }
    const result = {};
    for (const [k,v] of Object.entries(JSON.parse(input))) result[k] = decrypt(v);
    process.stdout.write(JSON.stringify({ok:true,result}));
  } catch (e) {
    const allowed = ['UNSUPPORTED_FORMAT','UNSUPPORTED_SUITE','RUNTIME_UNAVAILABLE','KEY_MISMATCH'];
    process.stdout.write(JSON.stringify({
      ok:false,error:allowed.includes(e.message) ? e.message : 'DECRYPT_FAILED'
    }));
  } finally {
    if (key) key.fill(0);
  }
});
"""

if any(not isinstance(v, str) for v in values.values()):
    executables = []
    override = os.environ.get("WORKBUDDY_EXE")
    if override:
        executables.append(Path(override).expanduser())
    else:
        for root in (Path("/Applications"), Path.home() / "Applications"):
            for bundle in root.glob("*.app"):
                if "workbuddy" not in bundle.name.lower():
                    continue
                try:
                    with (bundle / "Contents/Info.plist").open("rb") as f:
                        name = plistlib.load(f)["CFBundleExecutable"]
                    if Path(name).name == name:
                        executables.append(bundle / "Contents/MacOS" / name)
                except Exception:
                    pass
    executables = [p for p in executables if p.is_file()]
    if not executables:
        fail("未找到 WorkBuddy 客户端。")
    env = os.environ.copy()
    env["ELECTRON_RUN_AS_NODE"] = "1"
    errors = []
    for exe in executables:
        try:
            proc = subprocess.run(
                [str(exe), "-e", js], input=json.dumps(values),
                text=True, capture_output=True, env=env, timeout=20
            )
            result = json.loads(proc.stdout)
            if result.get("ok"):
                values = result["result"]
                break
            errors.append(result.get("error", "UNKNOWN"))
        except subprocess.TimeoutExpired:
            errors.append("TIMEOUT")
        except Exception:
            errors.append("RUNTIME_UNAVAILABLE")
    else:
        fail("解密未成功：" + ", ".join(errors))

def normalize(v):
    if not isinstance(v, str):
        return ""
    v = v.strip()
    for _ in range(2):
        try:
            decoded = json.loads(v)
        except (ValueError, TypeError):
            break
        if not isinstance(decoded, str):
            break
        v = decoded.strip()
    return v

at = normalize(values["accessToken"])
rt = normalize(values["refreshToken"])
for name, value in (("AT", at), ("RT", rt)):
    if not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", value):
        fail(name + " 为空或格式异常，未输出凭据。")

print(f"{phone}:{at}:{rt}")
PY
```

</details>

<details>
<summary><strong>🪟 Windows 获取命令（首次配置）</strong></summary>

打开 **PowerShell（不是 CMD）**，完整复制代码块运行。不需要另装 Python 或 Node.js。成功后显示完整一行并尝试复制到剪贴板。

```param([string]$Phone)

$ErrorActionPreference = "Stop"
try {
    if ($Phone) { $phone = $Phone.Trim() }
    else { $phone = (Read-Host "请输入当前 WorkBuddy 账号的手机号").Trim() }
    if ($phone -notmatch '^\+?[0-9]{5,20}## 运行计划

以下为建议的北京时间运行计划，实际触发以各平台工作流配置为准。

| 平台 | 建议运行时间 |
| --- | --- |
| WorkBuddy | 07:00、12:00、18:00、23:30 |
| Qoder CN | 08:05、20:05 |
| TRAE CN | 08:10、20:10 |
| 华为云码道 | 08:15、20:15 |

## 执行原理

<details>
<summary>⚙️ 云端签到流程（点击展开）</summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取对应平台的授权配置]
    B --> C{凭证有效?}
    C -->|是| D[查询当天签到状态]
    C -->|需要续期| E[按平台授权规则续期]
    E --> D
    D --> F{已签到?}
    F -->|是| H[输出结果]
    F -->|否| G[请求签到并确认结果]
    G --> H
```

WorkBuddy、Qoder CN、TRAE CN 按各自授权规则维护凭证；码道使用正式签发的长期 AK/SK。所有平台独立运行。

</details>

## 项目结构

平台目录按以下约定组织：

```text
Daily-Auto/
├── .github/workflows/
├── platforms/
│   ├── workbuddy/
│   ├── qoder-cn/
│   ├── trae-cn/
│   └── codearts/
├── README.md
└── LICENSE
```

## 常见问题

<details>
<summary>是否需要同时配置四个平台？</summary>

不需要。请根据实际需求选择平台，未来整合版将让未配置的平台安全跳过。

</details>

<details>
<summary>是否需要一直开机？</summary>

不需要。配置好 GitHub Actions 后，由云端定时执行。凭证失效或平台接口更新时可能需要重新配置。

</details>

## 欢迎贡献

欢迎通过 [Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose) 和 [Pull Request](https://github.com/gdemoni/workbuddy-Auto/compare) 参与维护。

- 单个平台的改动尽量集中在对应目录及工作流。
- 提交 PR 时说明问题、改动、验证结果，并关联对应 Issue。
- 不提交真实账号凭证、Token、AK/SK 或私有账号状态。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://star-history.com/#gdemoni/workbuddy-Auto&Date)

## License

[MIT License](LICENSE)
) { throw "手机号格式不正确" }

    # 1. 自动定位真正的 Electron 主程序 WorkBuddy-app.exe（不是外层启动器 WorkBuddy.exe）
    $exe = $null
    if ($env:WORKBUDDY_EXE -and (Test-Path -LiteralPath $env:WORKBUDDY_EXE -PathType Leaf)) {
        $exe = $env:WORKBUDDY_EXE
    }
    if (-not $exe) {
        $roots = @()
        foreach ($hive in @(
            "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
            "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
            "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*"
        )) {
            foreach ($app in (Get-ItemProperty $hive -ErrorAction SilentlyContinue)) {
                if ($app.DisplayName -notlike "*WorkBuddy*") { continue }
                if ($app.DisplayIcon) {
                    $icon = ([string]$app.DisplayIcon -replace ',\s*-?\d+\s*## 运行计划

以下为建议的北京时间运行计划，实际触发以各平台工作流配置为准。

| 平台 | 建议运行时间 |
| --- | --- |
| WorkBuddy | 07:00、12:00、18:00、23:30 |
| Qoder CN | 08:05、20:05 |
| TRAE CN | 08:10、20:10 |
| 华为云码道 | 08:15、20:15 |

## 执行原理

<details>
<summary>⚙️ 云端签到流程（点击展开）</summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取对应平台的授权配置]
    B --> C{凭证有效?}
    C -->|是| D[查询当天签到状态]
    C -->|需要续期| E[按平台授权规则续期]
    E --> D
    D --> F{已签到?}
    F -->|是| H[输出结果]
    F -->|否| G[请求签到并确认结果]
    G --> H
```

WorkBuddy、Qoder CN、TRAE CN 按各自授权规则维护凭证；码道使用正式签发的长期 AK/SK。所有平台独立运行。

</details>

## 项目结构

平台目录按以下约定组织：

```text
Daily-Auto/
├── .github/workflows/
├── platforms/
│   ├── workbuddy/
│   ├── qoder-cn/
│   ├── trae-cn/
│   └── codearts/
├── README.md
└── LICENSE
```

## 常见问题

<details>
<summary>是否需要同时配置四个平台？</summary>

不需要。请根据实际需求选择平台，未来整合版将让未配置的平台安全跳过。

</details>

<details>
<summary>是否需要一直开机？</summary>

不需要。配置好 GitHub Actions 后，由云端定时执行。凭证失效或平台接口更新时可能需要重新配置。

</details>

## 欢迎贡献

欢迎通过 [Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose) 和 [Pull Request](https://github.com/gdemoni/workbuddy-Auto/compare) 参与维护。

- 单个平台的改动尽量集中在对应目录及工作流。
- 提交 PR 时说明问题、改动、验证结果，并关联对应 Issue。
- 不提交真实账号凭证、Token、AK/SK 或私有账号状态。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://star-history.com/#gdemoni/workbuddy-Auto&Date)

## License

[MIT License](LICENSE)
, '').Trim().Trim('"')
                    if ($icon) { $roots += (Split-Path -Parent $icon) }
                }
                if ($app.InstallLocation) { $roots += $app.InstallLocation }
            }
        }
        $roots += @(
            "$env:LOCALAPPDATA\Programs\WorkBuddy"
            "$env:LOCALAPPDATA\WorkBuddy"
            "$env:ProgramFiles\WorkBuddy"
            "${env:ProgramFiles(x86)}\WorkBuddy"
        )
        foreach ($root in ($roots | Where-Object { $_ } | Select-Object -Unique)) {
            $vdir = Join-Path $root "versions"
            if (-not (Test-Path -LiteralPath $vdir)) { continue }
            $cand = Get-ChildItem -LiteralPath $vdir -Directory -ErrorAction SilentlyContinue |
                Sort-Object { try { [version]$_.Name } catch { [version]'0.0.0' } } -Descending |
                ForEach-Object { Join-Path $_.FullName "WorkBuddy-app.exe" } |
                Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } |
                Select-Object -First 1
            if ($cand) { $exe = $cand; break }
        }
    }
    if (-not $exe) { throw '找不到 WorkBuddy-app.exe，请先登录并运行 WorkBuddy，或设置 $env:WORKBUDDY_EXE' }

    # 2. 读取认证文件
    $info = Join-Path $env:LOCALAPPDATA "CodeBuddyExtension\Data\Public\auth\workbuddy-desktop.info"
    if (-not (Test-Path -LiteralPath $info)) { throw "找不到认证文件，请先登录 WorkBuddy" }
    $raw = Get-Content -LiteralPath $info -Raw -Encoding UTF8

    # 3. 借用客户端运行时解出 at/rt
    $js = @'
const crypto = require('crypto');
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', s => input += s);
process.stdin.on('end', () => {
  let key;
  function lp(s) { const b = Buffer.from(s, 'utf8'), n = Buffer.alloc(4); n.writeUInt32BE(b.length); return Buffer.concat([n, b]); }
  function dec(v) {
    if (typeof v === 'string') return v;
    if (!v || v.$wbEncrypted !== 1) throw Error('UNSUPPORTED_FORMAT');
    const e = JSON.parse(Buffer.from(v.envelope, 'base64').toString('utf8'));
    if (e.suite !== 1) throw Error('UNSUPPORTED_SUITE');
    if (!key) {
      const p = JSON.parse(process._linkedBinding('electron_browser_workbuddy_storage').loggerGet());
      if (p.version !== 1 || typeof p.atRestSecretKey !== 'string') throw Error('RUNTIME_UNAVAILABLE');
      key = crypto.createHash('sha256').update(p.atRestSecretKey, 'utf8').digest();
    }
    if (crypto.createHash('sha256').update(key).digest('hex').slice(0, 16) !== e.keyId) throw Error('KEY_MISMATCH');
    const aad = Buffer.concat([
      Buffer.from('WB-AAD\0', 'ascii'), Buffer.from([1]),
      lp('WBEV1'), lp('sym-v1'), Buffer.from([0, 0, 0, 1]),
      lp(e.keyId), Buffer.from([2, 0, 0])
    ]);
    const c = crypto.createDecipheriv('aes-256-gcm', key, Buffer.from(e.nonce, 'base64'), { authTagLength: 16 });
    c.setAAD(aad);
    c.setAuthTag(Buffer.from(e.authTag, 'base64'));
    const pl = Buffer.concat([c.update(Buffer.from(e.ciphertext, 'base64')), c.final()]);
    try { return pl.toString('utf8'); } finally { pl.fill(0); }
  }
  try {
    const d = JSON.parse(input);
    const pick = n => { let v = d[n]; if (v == null && d.auth) v = d.auth[n]; return v; };
    process.stdout.write(JSON.stringify({ ok: true, at: dec(pick('accessToken')), rt: dec(pick('refreshToken')) }));
  } catch (e) {
    process.stdout.write(JSON.stringify({ ok: false, error: e.message }));
  } finally { if (key) key.fill(0); }
});
'@

    $jsFile = [IO.Path]::Combine([IO.Path]::GetTempPath(), "wb_dec_" + [guid]::NewGuid().ToString("N") + ".js")
    [IO.File]::WriteAllText($jsFile, $js, (New-Object Text.UTF8Encoding($false)))
    try {
        $psi = New-Object System.Diagnostics.ProcessStartInfo
        $psi.FileName = $exe
        $psi.Arguments = '"' + $jsFile + '"'
        $psi.UseShellExecute = $false
        $psi.CreateNoWindow = $true
        $psi.RedirectStandardInput = $true
        $psi.RedirectStandardOutput = $true
        $psi.RedirectStandardError = $true
        $env:ELECTRON_RUN_AS_NODE = "1"
        try {
            $proc = [System.Diagnostics.Process]::Start($psi)
            $outTask = $proc.StandardOutput.ReadToEndAsync()
            $proc.StandardInput.Write($raw)
            $proc.StandardInput.Close()
            if (-not $proc.WaitForExit(20000)) { $proc.Kill(); throw "解密超时" }
            $reply = $outTask.GetAwaiter().GetResult() | ConvertFrom-Json
        } finally {
            Remove-Item Env:\ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
        }
    } finally {
        Remove-Item -LiteralPath $jsFile -Force -ErrorAction SilentlyContinue
    }
    if (-not $reply.ok) { throw "解密失败：" + $reply.error }

    # 4. 清洗并校验
    $tokens = @{}
    foreach ($pair in @(@('accessToken', $reply.at), @('refreshToken', $reply.rt))) {
        $name = $pair[0]; $v = ([string]$pair[1]).Trim()
        for ($i = 0; $i -lt 2; $i++) {
            try { $d = ConvertFrom-Json -InputObject $v -ErrorAction Stop; if ($d -isnot [string]) { break }; $v = $d.Trim() } catch { break }
        }
        if (-not $v -or $v -cnotmatch '^[A-Za-z0-9._~+/-]+=*## 运行计划

以下为建议的北京时间运行计划，实际触发以各平台工作流配置为准。

| 平台 | 建议运行时间 |
| --- | --- |
| WorkBuddy | 07:00、12:00、18:00、23:30 |
| Qoder CN | 08:05、20:05 |
| TRAE CN | 08:10、20:10 |
| 华为云码道 | 08:15、20:15 |

## 执行原理

<details>
<summary>⚙️ 云端签到流程（点击展开）</summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取对应平台的授权配置]
    B --> C{凭证有效?}
    C -->|是| D[查询当天签到状态]
    C -->|需要续期| E[按平台授权规则续期]
    E --> D
    D --> F{已签到?}
    F -->|是| H[输出结果]
    F -->|否| G[请求签到并确认结果]
    G --> H
```

WorkBuddy、Qoder CN、TRAE CN 按各自授权规则维护凭证；码道使用正式签发的长期 AK/SK。所有平台独立运行。

</details>

## 项目结构

平台目录按以下约定组织：

```text
Daily-Auto/
├── .github/workflows/
├── platforms/
│   ├── workbuddy/
│   ├── qoder-cn/
│   ├── trae-cn/
│   └── codearts/
├── README.md
└── LICENSE
```

## 常见问题

<details>
<summary>是否需要同时配置四个平台？</summary>

不需要。请根据实际需求选择平台，未来整合版将让未配置的平台安全跳过。

</details>

<details>
<summary>是否需要一直开机？</summary>

不需要。配置好 GitHub Actions 后，由云端定时执行。凭证失效或平台接口更新时可能需要重新配置。

</details>

## 欢迎贡献

欢迎通过 [Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose) 和 [Pull Request](https://github.com/gdemoni/workbuddy-Auto/compare) 参与维护。

- 单个平台的改动尽量集中在对应目录及工作流。
- 提交 PR 时说明问题、改动、验证结果，并关联对应 Issue。
- 不提交真实账号凭证、Token、AK/SK 或私有账号状态。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://star-history.com/#gdemoni/workbuddy-Auto&Date)

## License

[MIT License](LICENSE)
) { throw "$name 为空或格式异常" }
        $tokens[$name] = $v
    }

    $text = "{0}:{1}:{2}" -f $phone, $tokens["accessToken"], $tokens["refreshToken"]
    Write-Output $text
    try {
        Set-Clipboard -Value $text -ErrorAction Stop
        Write-Host "已复制到剪贴板，可直接粘贴到 GitHub Secret" -ForegroundColor Green
    } catch {
        Write-Host "自动复制失败，请手动复制上面的输出" -ForegroundColor Yellow
    }
} catch {
    Write-Host ("提取失败：" + $_.Exception.Message) -ForegroundColor Red
}

```

</details>

##### 后续维护：生成 JSON 文件内容

添加或更新账号时，再按系统选择下面一段命令。输出为完整 JSON，用于编辑私有仓库中的 `wb_refresh_tokens.json`，不要填入首次配置的 Secret。

<details>
<summary><strong>🍎 macOS 生成 JSON 命令（后续维护）</strong></summary>

打开 Terminal，完整复制代码块运行。这段命令可独立执行，不需要先运行首次配置命令。

```bash
python3 - <<'PY'
import json
import os
import plistlib
import re
import subprocess
import sys
from pathlib import Path

def fail(msg):
    sys.exit("提取失败：" + msg)

try:
    with open("/dev/tty", "w") as tty:
        tty.write("请输入当前 WorkBuddy 账号的手机号：")
        tty.flush()
    with open("/dev/tty", "r") as tty:
        phone = tty.readline().strip()
except OSError:
    fail("无法读取手机号，请在 Mac 终端运行。")
if not re.fullmatch(r"\+?[0-9]{5,20}", phone):
    fail("手机号为空或格式不正确。")

path = Path.home() / "Library/Application Support/CodeBuddyExtension/Data/Public/auth/workbuddy-desktop.info"
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except Exception:
    fail("无法读取认证文件，请先登录 WorkBuddy。")
auth = data.get("auth") or {}
values = {}
for field in ("accessToken", "refreshToken"):
    top = data.get(field)
    values[field] = top if isinstance(top, str) and top else auth.get(field)
    if values[field] is None:
        fail("认证文件缺少 " + field)

js = r"""
const crypto = require('crypto');
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', s => input += s);
process.stdin.on('end', () => {
  let key;
  try {
    function decrypt(v) {
      if (typeof v === 'string') return v;
      if (!v || v.$wbEncrypted !== 1) throw Error('UNSUPPORTED_FORMAT');
      const e = JSON.parse(Buffer.from(v.envelope,'base64').toString('utf8'));
      if (e.suite !== 1) throw Error('UNSUPPORTED_SUITE');
      if (!key) {
        const p = JSON.parse(process._linkedBinding('electron_browser_workbuddy_storage').loggerGet());
        if (p.version !== 1 || typeof p.atRestSecretKey !== 'string')
          throw Error('RUNTIME_UNAVAILABLE');
        key = crypto.createHash('sha256').update(p.atRestSecretKey,'utf8').digest();
      }
      if (crypto.createHash('sha256').update(key).digest('hex').slice(0,16) !== e.keyId)
        throw Error('KEY_MISMATCH');
      function lp(s) {
        const b = Buffer.from(s,'utf8'), n = Buffer.alloc(4);
        n.writeUInt32BE(b.length);
        return Buffer.concat([n,b]);
      }
      const aad = Buffer.concat([
        Buffer.from('WB-AAD\0','ascii'), Buffer.from([1]),
        lp('WBEV1'), lp('sym-v1'), Buffer.from([0,0,0,1]),
        lp(e.keyId), Buffer.from([2,0,0])
      ]);
      const c = crypto.createDecipheriv('aes-256-gcm',key,Buffer.from(e.nonce,'base64'),{authTagLength:16});
      c.setAAD(aad);
      c.setAuthTag(Buffer.from(e.authTag,'base64'));
      const plain = Buffer.concat([c.update(Buffer.from(e.ciphertext,'base64')),c.final()]);
      try { return plain.toString('utf8'); }
      finally { plain.fill(0); }
    }
    const result = {};
    for (const [k,v] of Object.entries(JSON.parse(input))) result[k] = decrypt(v);
    process.stdout.write(JSON.stringify({ok:true,result}));
  } catch (e) {
    const allowed = ['UNSUPPORTED_FORMAT','UNSUPPORTED_SUITE','RUNTIME_UNAVAILABLE','KEY_MISMATCH'];
    process.stdout.write(JSON.stringify({
      ok:false,error:allowed.includes(e.message) ? e.message : 'DECRYPT_FAILED'
    }));
  } finally {
    if (key) key.fill(0);
  }
});
"""

if any(not isinstance(v, str) for v in values.values()):
    executables = []
    override = os.environ.get("WORKBUDDY_EXE")
    if override:
        executables.append(Path(override).expanduser())
    else:
        for root in (Path("/Applications"), Path.home() / "Applications"):
            for bundle in root.glob("*.app"):
                if "workbuddy" not in bundle.name.lower():
                    continue
                try:
                    with (bundle / "Contents/Info.plist").open("rb") as f:
                        name = plistlib.load(f)["CFBundleExecutable"]
                    if Path(name).name == name:
                        executables.append(bundle / "Contents/MacOS" / name)
                except Exception:
                    pass
    executables = [p for p in executables if p.is_file()]
    if not executables:
        fail("未找到 WorkBuddy 客户端。")
    env = os.environ.copy()
    env["ELECTRON_RUN_AS_NODE"] = "1"
    errors = []
    for exe in executables:
        try:
            proc = subprocess.run(
                [str(exe), "-e", js], input=json.dumps(values),
                text=True, capture_output=True, env=env, timeout=20
            )
            result = json.loads(proc.stdout)
            if result.get("ok"):
                values = result["result"]
                break
            errors.append(result.get("error", "UNKNOWN"))
        except subprocess.TimeoutExpired:
            errors.append("TIMEOUT")
        except Exception:
            errors.append("RUNTIME_UNAVAILABLE")
    else:
        fail("解密未成功：" + ", ".join(errors))

def normalize(v):
    if not isinstance(v, str):
        return ""
    v = v.strip()
    for _ in range(2):
        try:
            decoded = json.loads(v)
        except (ValueError, TypeError):
            break
        if not isinstance(decoded, str):
            break
        v = decoded.strip()
    return v

at = normalize(values["accessToken"])
rt = normalize(values["refreshToken"])
for name, value in (("AT", at), ("RT", rt)):
    if not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", value):
        fail(name + " 为空或格式异常，未输出凭据。")

result = {
    phone: {
        "refresh_token": rt,
        "access_token": at
    }
}
print(json.dumps(result, ensure_ascii=False, indent=2))
PY
```

</details>

<details>
<summary><strong>🪟 Windows 生成 JSON 命令（后续维护）</strong></summary>

打开 PowerShell，完整复制代码块运行。这段命令可独立执行，不读取剪贴板；成功后显示 JSON 并尝试复制到剪贴板。

```param([string]$Phone)

$ErrorActionPreference = "Stop"
try {
    if ($Phone) { $phone = $Phone.Trim() }
    else { $phone = (Read-Host '请输入账号手机号').Trim() }
    if ($phone -notmatch '^\+?[0-9]{5,20}## 运行计划

以下为建议的北京时间运行计划，实际触发以各平台工作流配置为准。

| 平台 | 建议运行时间 |
| --- | --- |
| WorkBuddy | 07:00、12:00、18:00、23:30 |
| Qoder CN | 08:05、20:05 |
| TRAE CN | 08:10、20:10 |
| 华为云码道 | 08:15、20:15 |

## 执行原理

<details>
<summary>⚙️ 云端签到流程（点击展开）</summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取对应平台的授权配置]
    B --> C{凭证有效?}
    C -->|是| D[查询当天签到状态]
    C -->|需要续期| E[按平台授权规则续期]
    E --> D
    D --> F{已签到?}
    F -->|是| H[输出结果]
    F -->|否| G[请求签到并确认结果]
    G --> H
```

WorkBuddy、Qoder CN、TRAE CN 按各自授权规则维护凭证；码道使用正式签发的长期 AK/SK。所有平台独立运行。

</details>

## 项目结构

平台目录按以下约定组织：

```text
Daily-Auto/
├── .github/workflows/
├── platforms/
│   ├── workbuddy/
│   ├── qoder-cn/
│   ├── trae-cn/
│   └── codearts/
├── README.md
└── LICENSE
```

## 常见问题

<details>
<summary>是否需要同时配置四个平台？</summary>

不需要。请根据实际需求选择平台，未来整合版将让未配置的平台安全跳过。

</details>

<details>
<summary>是否需要一直开机？</summary>

不需要。配置好 GitHub Actions 后，由云端定时执行。凭证失效或平台接口更新时可能需要重新配置。

</details>

## 欢迎贡献

欢迎通过 [Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose) 和 [Pull Request](https://github.com/gdemoni/workbuddy-Auto/compare) 参与维护。

- 单个平台的改动尽量集中在对应目录及工作流。
- 提交 PR 时说明问题、改动、验证结果，并关联对应 Issue。
- 不提交真实账号凭证、Token、AK/SK 或私有账号状态。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://star-history.com/#gdemoni/workbuddy-Auto&Date)

## License

[MIT License](LICENSE)
) { throw '手机号格式不正确' }

    # 1. 定位真正的 Electron 主程序 WorkBuddy-app.exe（不是外层启动器 WorkBuddy.exe）
    $exe = $null
    if ($env:WORKBUDDY_EXE -and (Test-Path -LiteralPath $env:WORKBUDDY_EXE -PathType Leaf)) {
        $exe = $env:WORKBUDDY_EXE
    }
    if (-not $exe) {
        $roots = @()
        foreach ($hive in @(
            "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
            "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
            "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*"
        )) {
            foreach ($app in (Get-ItemProperty $hive -ErrorAction SilentlyContinue)) {
                if ($app.DisplayName -notlike "*WorkBuddy*") { continue }
                if ($app.DisplayIcon) {
                    $icon = ([string]$app.DisplayIcon -replace ',\s*-?\d+\s*## 运行计划

以下为建议的北京时间运行计划，实际触发以各平台工作流配置为准。

| 平台 | 建议运行时间 |
| --- | --- |
| WorkBuddy | 07:00、12:00、18:00、23:30 |
| Qoder CN | 08:05、20:05 |
| TRAE CN | 08:10、20:10 |
| 华为云码道 | 08:15、20:15 |

## 执行原理

<details>
<summary>⚙️ 云端签到流程（点击展开）</summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取对应平台的授权配置]
    B --> C{凭证有效?}
    C -->|是| D[查询当天签到状态]
    C -->|需要续期| E[按平台授权规则续期]
    E --> D
    D --> F{已签到?}
    F -->|是| H[输出结果]
    F -->|否| G[请求签到并确认结果]
    G --> H
```

WorkBuddy、Qoder CN、TRAE CN 按各自授权规则维护凭证；码道使用正式签发的长期 AK/SK。所有平台独立运行。

</details>

## 项目结构

平台目录按以下约定组织：

```text
Daily-Auto/
├── .github/workflows/
├── platforms/
│   ├── workbuddy/
│   ├── qoder-cn/
│   ├── trae-cn/
│   └── codearts/
├── README.md
└── LICENSE
```

## 常见问题

<details>
<summary>是否需要同时配置四个平台？</summary>

不需要。请根据实际需求选择平台，未来整合版将让未配置的平台安全跳过。

</details>

<details>
<summary>是否需要一直开机？</summary>

不需要。配置好 GitHub Actions 后，由云端定时执行。凭证失效或平台接口更新时可能需要重新配置。

</details>

## 欢迎贡献

欢迎通过 [Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose) 和 [Pull Request](https://github.com/gdemoni/workbuddy-Auto/compare) 参与维护。

- 单个平台的改动尽量集中在对应目录及工作流。
- 提交 PR 时说明问题、改动、验证结果，并关联对应 Issue。
- 不提交真实账号凭证、Token、AK/SK 或私有账号状态。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://star-history.com/#gdemoni/workbuddy-Auto&Date)

## License

[MIT License](LICENSE)
, '').Trim().Trim('"')
                    if ($icon) { $roots += (Split-Path -Parent $icon) }
                }
                if ($app.InstallLocation) { $roots += $app.InstallLocation }
            }
        }
        $roots += @(
            "$env:LOCALAPPDATA\Programs\WorkBuddy"
            "$env:LOCALAPPDATA\WorkBuddy"
            "$env:ProgramFiles\WorkBuddy"
            "${env:ProgramFiles(x86)}\WorkBuddy"
        )
        foreach ($root in ($roots | Where-Object { $_ } | Select-Object -Unique)) {
            $vdir = Join-Path $root "versions"
            if (-not (Test-Path -LiteralPath $vdir)) { continue }
            $cand = Get-ChildItem -LiteralPath $vdir -Directory -ErrorAction SilentlyContinue |
                Sort-Object { try { [version]$_.Name } catch { [version]'0.0.0' } } -Descending |
                ForEach-Object { Join-Path $_.FullName "WorkBuddy-app.exe" } |
                Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } |
                Select-Object -First 1
            if ($cand) { $exe = $cand; break }
        }
    }
    if (-not $exe) { throw '找不到 WorkBuddy-app.exe，请先登录并运行 WorkBuddy，或设置 $env:WORKBUDDY_EXE' }

    # 2. 读取认证文件
    $info = Join-Path $env:LOCALAPPDATA "CodeBuddyExtension\Data\Public\auth\workbuddy-desktop.info"
    if (-not (Test-Path -LiteralPath $info)) { throw '找不到认证文件，请先登录 WorkBuddy' }
    $raw = Get-Content -LiteralPath $info -Raw -Encoding UTF8

    # 3. 借用客户端运行时解密
    $js = @'
const crypto = require('crypto');
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', s => input += s);
process.stdin.on('end', () => {
  let key;
  function lp(s) { const b = Buffer.from(s, 'utf8'), n = Buffer.alloc(4); n.writeUInt32BE(b.length); return Buffer.concat([n, b]); }
  function dec(v) {
    if (typeof v === 'string') return v;
    if (!v || v.$wbEncrypted !== 1) throw Error('UNSUPPORTED_FORMAT');
    const e = JSON.parse(Buffer.from(v.envelope, 'base64').toString('utf8'));
    if (e.suite !== 1) throw Error('UNSUPPORTED_SUITE');
    if (!key) {
      const p = JSON.parse(process._linkedBinding('electron_browser_workbuddy_storage').loggerGet());
      if (p.version !== 1 || typeof p.atRestSecretKey !== 'string') throw Error('RUNTIME_UNAVAILABLE');
      key = crypto.createHash('sha256').update(p.atRestSecretKey, 'utf8').digest();
    }
    if (crypto.createHash('sha256').update(key).digest('hex').slice(0, 16) !== e.keyId) throw Error('KEY_MISMATCH');
    const aad = Buffer.concat([
      Buffer.from('WB-AAD\0', 'ascii'), Buffer.from([1]),
      lp('WBEV1'), lp('sym-v1'), Buffer.from([0, 0, 0, 1]),
      lp(e.keyId), Buffer.from([2, 0, 0])
    ]);
    const c = crypto.createDecipheriv('aes-256-gcm', key, Buffer.from(e.nonce, 'base64'), { authTagLength: 16 });
    c.setAAD(aad);
    c.setAuthTag(Buffer.from(e.authTag, 'base64'));
    const pl = Buffer.concat([c.update(Buffer.from(e.ciphertext, 'base64')), c.final()]);
    try { return pl.toString('utf8'); } finally { pl.fill(0); }
  }
  try {
    const d = JSON.parse(input);
    const pick = n => { let v = d[n]; if (v == null && d.auth) v = d.auth[n]; return v; };
    process.stdout.write(JSON.stringify({ ok: true, at: dec(pick('accessToken')), rt: dec(pick('refreshToken')) }));
  } catch (e) {
    process.stdout.write(JSON.stringify({ ok: false, error: e.message }));
  } finally { if (key) key.fill(0); }
});
'@

    $jsFile = [IO.Path]::Combine([IO.Path]::GetTempPath(), "wb_dec_" + [guid]::NewGuid().ToString("N") + ".js")
    [IO.File]::WriteAllText($jsFile, $js, (New-Object Text.UTF8Encoding($false)))
    try {
        $psi = New-Object System.Diagnostics.ProcessStartInfo
        $psi.FileName = $exe
        $psi.Arguments = '"' + $jsFile + '"'
        $psi.UseShellExecute = $false
        $psi.CreateNoWindow = $true
        $psi.RedirectStandardInput = $true
        $psi.RedirectStandardOutput = $true
        $psi.RedirectStandardError = $true
        $env:ELECTRON_RUN_AS_NODE = "1"
        try {
            $proc = [System.Diagnostics.Process]::Start($psi)
            $outTask = $proc.StandardOutput.ReadToEndAsync()
            $proc.StandardInput.Write($raw)
            $proc.StandardInput.Close()
            if (-not $proc.WaitForExit(20000)) { $proc.Kill(); throw '解密超时' }
            $reply = $outTask.GetAwaiter().GetResult() | ConvertFrom-Json
        } finally {
            Remove-Item Env:\ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
        }
    } finally {
        Remove-Item -LiteralPath $jsFile -Force -ErrorAction SilentlyContinue
    }
    if (-not $reply.ok) { throw ('解密失败：' + $reply.error) }

    # 4. 清洗并校验
    $vals = @{}
    foreach ($pair in @(@('access_token', $reply.at), @('refresh_token', $reply.rt))) {
        $name = $pair[0]; $v = ([string]$pair[1]).Trim()
        for ($i = 0; $i -lt 2; $i++) {
            try { $d = ConvertFrom-Json -InputObject $v -ErrorAction Stop; if ($d -isnot [string]) { break }; $v = $d.Trim() } catch { break }
        }
        if (-not $v -or $v -cnotmatch '^[A-Za-z0-9._~+/-]+=*## 运行计划

以下为建议的北京时间运行计划，实际触发以各平台工作流配置为准。

| 平台 | 建议运行时间 |
| --- | --- |
| WorkBuddy | 07:00、12:00、18:00、23:30 |
| Qoder CN | 08:05、20:05 |
| TRAE CN | 08:10、20:10 |
| 华为云码道 | 08:15、20:15 |

## 执行原理

<details>
<summary>⚙️ 云端签到流程（点击展开）</summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取对应平台的授权配置]
    B --> C{凭证有效?}
    C -->|是| D[查询当天签到状态]
    C -->|需要续期| E[按平台授权规则续期]
    E --> D
    D --> F{已签到?}
    F -->|是| H[输出结果]
    F -->|否| G[请求签到并确认结果]
    G --> H
```

WorkBuddy、Qoder CN、TRAE CN 按各自授权规则维护凭证；码道使用正式签发的长期 AK/SK。所有平台独立运行。

</details>

## 项目结构

平台目录按以下约定组织：

```text
Daily-Auto/
├── .github/workflows/
├── platforms/
│   ├── workbuddy/
│   ├── qoder-cn/
│   ├── trae-cn/
│   └── codearts/
├── README.md
└── LICENSE
```

## 常见问题

<details>
<summary>是否需要同时配置四个平台？</summary>

不需要。请根据实际需求选择平台，未来整合版将让未配置的平台安全跳过。

</details>

<details>
<summary>是否需要一直开机？</summary>

不需要。配置好 GitHub Actions 后，由云端定时执行。凭证失效或平台接口更新时可能需要重新配置。

</details>

## 欢迎贡献

欢迎通过 [Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose) 和 [Pull Request](https://github.com/gdemoni/workbuddy-Auto/compare) 参与维护。

- 单个平台的改动尽量集中在对应目录及工作流。
- 提交 PR 时说明问题、改动、验证结果，并关联对应 Issue。
- 不提交真实账号凭证、Token、AK/SK 或私有账号状态。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://star-history.com/#gdemoni/workbuddy-Auto&Date)

## License

[MIT License](LICENSE)
) { throw "$name 为空或格式异常" }
        $vals[$name] = $v
    }

    # 5. 按手机号归档输出 JSON（refresh_token 在前，access_token 在后）
    $node = [ordered]@{
        refresh_token = $vals['refresh_token']
        access_token  = $vals['access_token']
    }
    $accounts = [ordered]@{}
    $accounts[$phone] = $node
    $json = $accounts | ConvertTo-Json -Depth 4
    Write-Output $json
    try {
        Set-Clipboard -Value $json -ErrorAction Stop
        Write-Host '已复制 JSON 到剪贴板' -ForegroundColor Green
    } catch {
        Write-Host '自动复制失败，请手动复制上面的输出' -ForegroundColor Yellow
    }
} catch {
    Write-Host ('提取失败：' + $_.Exception.Message) -ForegroundColor Red
}

```

</details>

JSON 输出示例：

```json
{
  "你的手机号": {
    "refresh_token": "你的 RT",
    "access_token": "你的 AT"
  }
}
```

> 编辑多账号文件时，只添加或替换对应手机号节点，保留其他账号。`updated` 由签到脚本刷新成功后维护。
>
> 找不到认证文件时，请先确认桌面端已登录。`KEY_MISMATCH` 表示客户端与凭据不匹配；`RUNTIME_UNAVAILABLE` 或 `DECRYPT_FAILED` 时需检查客户端路径、版本及格式支持。反馈错误时不要公开真实 Token。

[查看独立分支完整教程](https://github.com/gdemoni/workbuddy-Auto/tree/clean-template)

</details>

<details>
<summary>🟠 Qoder CN（点击展开）</summary>

在电脑上安装并登录 Qoder CN，按自己的系统选择下面一段命令，完整复制到终端运行。

按提示输入当前账号的手机号，然后选择：

- `1`：首次配置
- `2`：后续添加或更新账号

首次使用请选择 `1`，复制终端输出的完整一行。

<details>
<summary><strong>🍎 macOS 获取命令（首次配置 / 后续维护）</strong></summary>

打开「终端（Terminal）」，确认已安装 Python 3。复制下面整段命令运行；若弹出钥匙串授权提示，确认来自刚运行的命令后允许。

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

打开 PowerShell 7.4 或以上版本（不是 CMD），完整复制下面代码运行。

```powershell
$ErrorActionPreference = "Stop"
$phone = (Read-Host "请输入当前账号手机号").Trim()
$mode = (Read-Host "输出格式（1=首次配置，2=JSON）").Trim()
if ($phone -notmatch '^\+?[0-9]{5,20}## 运行计划

以下为建议的北京时间运行计划，实际触发以各平台工作流配置为准。

| 平台 | 建议运行时间 |
| --- | --- |
| WorkBuddy | 07:00、12:00、18:00、23:30 |
| Qoder CN | 08:05、20:05 |
| TRAE CN | 08:10、20:10 |
| 华为云码道 | 08:15、20:15 |

## 执行原理

<details>
<summary>⚙️ 云端签到流程（点击展开）</summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取对应平台的授权配置]
    B --> C{凭证有效?}
    C -->|是| D[查询当天签到状态]
    C -->|需要续期| E[按平台授权规则续期]
    E --> D
    D --> F{已签到?}
    F -->|是| H[输出结果]
    F -->|否| G[请求签到并确认结果]
    G --> H
```

WorkBuddy、Qoder CN、TRAE CN 按各自授权规则维护凭证；码道使用正式签发的长期 AK/SK。所有平台独立运行。

</details>

## 项目结构

平台目录按以下约定组织：

```text
Daily-Auto/
├── .github/workflows/
├── platforms/
│   ├── workbuddy/
│   ├── qoder-cn/
│   ├── trae-cn/
│   └── codearts/
├── README.md
└── LICENSE
```

## 常见问题

<details>
<summary>是否需要同时配置四个平台？</summary>

不需要。请根据实际需求选择平台，未来整合版将让未配置的平台安全跳过。

</details>

<details>
<summary>是否需要一直开机？</summary>

不需要。配置好 GitHub Actions 后，由云端定时执行。凭证失效或平台接口更新时可能需要重新配置。

</details>

## 欢迎贡献

欢迎通过 [Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose) 和 [Pull Request](https://github.com/gdemoni/workbuddy-Auto/compare) 参与维护。

- 单个平台的改动尽量集中在对应目录及工作流。
- 提交 PR 时说明问题、改动、验证结果，并关联对应 Issue。
- 不提交真实账号凭证、Token、AK/SK 或私有账号状态。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://star-history.com/#gdemoni/workbuddy-Auto&Date)

## License

[MIT License](LICENSE)
 -or $mode -notin @("1","2")) {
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

> 如果提示找不到登录态，请先登录 Qoder CN 后重试。不要分享终端输出的 Token。

[查看独立分支完整教程](https://github.com/gdemoni/workbuddy-Auto/tree/qoder-cn-auto)

</details>

<details>
<summary>🔵 TRAE CN（点击展开）</summary>

使用独立 CLI OAuth 登录：在浏览器登录自己的 Trae CN 账号并授权，由登录工具接收本机回调，再将授权结果转换为本项目的账号 JSON。不会解密客户端登录存储。仍需要本机已正常注册的真实 Aha 设备号，脚本自动识别唯一设备及对应客户端类型；普通 TRAE CN 对应 `req_source=1`，SOLO CN 对应 `req_source=2`。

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

def select_device():
    found = devices()
    if not found:
        raise CheckinError("未检测到真实 Aha 设备号，请先正常登录本机 TRAE CN。")
    if len(found) != 1:
        raise CheckinError("检测到多个设备，无法唯一确认，请检查本机客户端配置。")
    device, (app, _) = next(iter(found.items()))
    name = app.lower()
    source = 2 if "solo" in name or "traework" in name else 1
    return device, source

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
    mode = input("请选择（1=首次配置，2=生成 JSON）：").strip()
    if mode not in ("1", "2"):
        raise CheckinError("输出用途无效")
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
    device, src = select_device()
    accounts = [{"uid": uid, "accessToken": at, "refreshToken": rt,
                 "deviceId": device, "req_source": src}]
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

def select_device():
    found = devices()
    if not found:
        raise CheckinError("未检测到真实 Aha 设备号，请先正常登录本机 TRAE CN。")
    if len(found) != 1:
        raise CheckinError("检测到多个设备，无法唯一确认，请检查本机客户端配置。")
    device, (app, _) = next(iter(found.items()))
    name = app.lower()
    source = 2 if "solo" in name or "traework" in name else 1
    return device, source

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
    mode = input("请选择（1=首次配置，2=生成 JSON）：").strip()
    if mode not in ("1", "2"):
        raise CheckinError("输出用途无效")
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
    device, src = select_device()
    accounts = [{"uid": uid, "accessToken": at, "refreshToken": rt,
                 "deviceId": device, "req_source": src}]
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

输入 1 或 2 后会跳转浏览器授权，授权成功并唯一识别本机设备后直接输出对应凭证，无需再次输入。首次配置一个账号即可，后续通过 JSON 维护多账号。首次配置时复制最终一行凭证到私有仓库的 `TRAE_ACCOUNTS` Secret。不要将真实凭证发到公开仓库、Issue 或聊天中。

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
- 找不到设备号或存在多个无法唯一识别的设备：先正常打开并登录 Trae 客户端，确认设备已注册；脚本不会生成或伪造设备号。
- 凭证文件缺少 UID、AT 或 RT：停止配置，检查上游 OAuth 工具版本与授权结果，不要分享凭证文件。
- 本机授权成功不代表云端一定能签到，首次请手动运行 Actions 验证。

</details>

[查看独立分支完整教程](https://github.com/gdemoni/workbuddy-Auto/tree/trae-cn-auto)

</details>

<details>
<summary>☁️ 华为云码道（点击展开）</summary>

<details>
<summary><strong>🔑 华为云访问密钥获取（首次配置）</strong></summary>

Windows 与 macOS 均使用同一官方网页流程，无需下载客户端或运行提取脚本。

1. 打开 [华为云管理控制台](https://console.huaweicloud.com/)。
2. 点击右上角账号 → 我的凭证 → 访问密钥。
3. 点击新增访问密钥，完成身份验证。
4. 下载 credentials.csv，找到 Access Key ID（AK）与 Secret Access Key（SK）。

优先使用具有最小必要权限的 IAM 用户，而非主账号密钥。该 IAM 身份是否能领取个人码道福利需要首次运行验证。密钥只下载一次，切勿上传 CSV 或截图。

[官方获取 AK/SK 指引](https://support.huaweicloud.com/intl/zh-cn/devg-apisign/api-sign-provide-aksk.html)

</details>

[查看独立分支完整教程](https://github.com/gdemoni/workbuddy-Auto/tree/codearts-auto)

</details>

### 3. 配置 GitHub Secrets

进入自己的私有仓库：`Settings → Secrets and variables → Actions → New repository secret`。

| 平台 | Name | Secret |
| --- | --- | --- |
| WorkBuddy | `WORKBUDDY_REFRESH_TOKEN` | 首次配置输出的 `手机号:AT:RT` |
| Qoder CN | `QODER_REFRESH_TOKEN` | 首次配置输出的完整一行 |
| TRAE CN | `TRAE_ACCOUNTS` | 首次配置输出的 `UID:AT:RT:DeviceID:ReqSource` |
| 华为云码道 | `CODEARTS_ACCOUNTS` | JSON 数组，格式见下方示例 |

```json
[
  {"ak": "账号1的AK", "sk": "账号1的SK"},
  {"ak": "账号2的AK", "sk": "账号2的SK"}
]
```

仅配置需要使用的平台；华为云码道单账号时保留一个对象即可。请使用实际授权结果替换占位符。

### 4. 启用 Actions 并验证

- 按对应平台教程配置工作流权限（需要保存续期状态的平台须允许写入私有仓库）。
- 在 `Actions` 中选择对应签到工作流，点击 `Run workflow`，首次手动验证。
- 查看运行日志与积分结果，确认默认分支包含对应定时工作流后，后续按工作流计划自动运行。

## 运行计划

以下为建议的北京时间运行计划，实际触发以各平台工作流配置为准。

| 平台 | 建议运行时间 |
| --- | --- |
| WorkBuddy | 07:00、12:00、18:00、23:30 |
| Qoder CN | 08:05、20:05 |
| TRAE CN | 08:10、20:10 |
| 华为云码道 | 08:15、20:15 |

## 执行原理

<details>
<summary>⚙️ 云端签到流程（点击展开）</summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取对应平台的授权配置]
    B --> C{凭证有效?}
    C -->|是| D[查询当天签到状态]
    C -->|需要续期| E[按平台授权规则续期]
    E --> D
    D --> F{已签到?}
    F -->|是| H[输出结果]
    F -->|否| G[请求签到并确认结果]
    G --> H
```

WorkBuddy、Qoder CN、TRAE CN 按各自授权规则维护凭证；码道使用正式签发的长期 AK/SK。所有平台独立运行。

</details>

## 项目结构

平台目录按以下约定组织：

```text
Daily-Auto/
├── .github/workflows/
├── platforms/
│   ├── workbuddy/
│   ├── qoder-cn/
│   ├── trae-cn/
│   └── codearts/
├── README.md
└── LICENSE
```

## 常见问题

<details>
<summary>是否需要同时配置四个平台？</summary>

不需要。请根据实际需求选择平台，未来整合版将让未配置的平台安全跳过。

</details>

<details>
<summary>是否需要一直开机？</summary>

不需要。配置好 GitHub Actions 后，由云端定时执行。凭证失效或平台接口更新时可能需要重新配置。

</details>

## 欢迎贡献

欢迎通过 [Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose) 和 [Pull Request](https://github.com/gdemoni/workbuddy-Auto/compare) 参与维护。

- 单个平台的改动尽量集中在对应目录及工作流。
- 提交 PR 时说明问题、改动、验证结果，并关联对应 Issue。
- 不提交真实账号凭证、Token、AK/SK 或私有账号状态。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://star-history.com/#gdemoni/workbuddy-Auto&Date)

## License

[MIT License](LICENSE)
