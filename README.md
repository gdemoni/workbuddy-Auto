# 🌱 WorkBuddy Auto

> 把每天重复点击的工作交给 GitHub。  
> 配置一次，云端自动签到、领取支持的奖励并记录积分变化，不需要服务器，也不用一直开着电脑。

![Python](https://img.shields.io/badge/Python-3.11-blue)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 它能做什么

默认 GitHub Actions 使用**免对话签到与领奖模式**，适合希望保留日常福利、减少无效任务请求的场景。

| 功能 | 默认模式的行为 |
| --- | --- |
| 🌞 每日签到 | 调用签到接口，区分首次领取与当天已签到 |
| 🎁 成长任务领奖 | 每轮读取官方最新任务列表，只领取服务端确认完成且仍有效的任务；领奖前再次检查状态 |
| 🐾 Buddy 旅行 | 根据当前旅行状态出发或领取已到达的奖励 |
| 🎮 连登与抽奖 | 按服务端连登天数兑换，使用已有免费抽奖次数 |
| 📊 积分变化统计 | 展示运行前余额、运行后余额、余额差和接口明确确认的奖励金额 |
| 🔄 Token 续期 | 按需续期，每个账号成功后立即原子保存最新状态 |
| 👥 多账号 | 一个 JSON 文件保存多个账号，逐账号运行并隔离异常 |
| 📣 结果报告 | 输出日志、Actions Summary 和可选 PushPlus 微信通知 |

GitHub Actions 默认在北京时间每天 **07:00、12:00 和 23:30** 自动运行。

### 运行模式与命令

默认工作流执行：

```bash
python daily.py --credit-only --no-desktop
```

免对话模式不执行旧聊天、专家、主题、模板、桌面或模拟遥测任务，也不自动使用补签卡、开盲盒。未知待完成任务会进入通知，已下架、过期或锁定的任务跳过。

```bash
python daily.py --credit-only --query          # 只查询前后余额，不签到或领奖
python daily.py --credit-only --discover-tasks # 查看官方最新任务列表，不执行任务
python daily.py --credit-only --only 2         # 只运行第 2 个账号
python daily.py --credit-only --refresh        # 手动触发账号续期
```

以上命令启动时会按需维护账号认证状态。首次配置后可由 Actions 按时执行，无须每天手动运行。

原有完整任务模式仍保留兼容：不带 `--credit-only` 时沿用原流程，包括其支持的成长任务、补签和盲盒等操作。部分任务可能涉及对话消耗、设备条件或已变化的活动规则，是否完成及奖励金额以服务端为准。需要恢复原工作流行为时，将运行命令改回 `python daily.py --no-desktop`。

### 如何查看积分结果

日志、Actions 每轮 Summary 和现有 PushPlus 通知中分别展示运行前后余额、余额差以及已确认奖励。`500`、`1000`、`0` 等整数正确保留末尾的零，小数采用 Decimal 计算；余额查询失败显示“未知”并报告失败，奖励金额缺失时不当作零，也不根据奖品名称猜测金额。

余额差可能包含其他设备消耗、积分到期或异步到账，不能直接当成本轮脚本收入。`credit-report.json` 在运行目录生成并被 Git 忽略；账号凭据不写入报告。

<details>
<summary><strong>⚙️ WorkBuddy 技术原理（点击展开）</strong></summary>

### 核心执行流程

本项目采用 **GitHub Actions + Python + HTTP API** 的架构。默认免对话模式不需要在云端安装或启动 WorkBuddy 桌面客户端。

```mermaid
flowchart TD
    A[GitHub Actions 定时或手动触发] --> B[读取账号认证状态]
    B --> C[按需续期并立即保存新 Token]
    C --> D[查询运行前余额]
    D --> E[签到和支持的旅行、兑换、抽奖流程]
    E --> F[读取最新任务并复查完成状态后领奖]
    F --> G[查询运行后余额]
    G --> H[生成积分报告与可选消息通知]
    H --> I[私有仓库持久化认证状态]
```

### 模块与职责

| 模块 | 实现原理 |
| --- | --- |
| 定时调度 | `.github/workflows/daily.yml` 在 Linux Runner 上定时或手动执行免对话入口 |
| 账号管理 | `daily.py` 首次通过 Secret 初始化，后续读取私有仓库账号状态并按需续期 |
| 免对话执行 | `credit_runtime.py` 负责签到、支持的奖励流程、任务有效性检查和余额快照 |
| 成长任务 | 使用服务端最新列表，不按旧任务名盲目执行；领取前重新检查是否为 `completed` |
| 积分统计 | 使用 Decimal 汇总积分包余额，区分观察到的余额变化与接口确认的奖励 |
| 状态保存 | 按账号原子写入轮换后的凭据，工作流在任务成功或失败后保存私有仓库认证状态 |
| 结果通知 | `daily.py` 汇总日志、Actions Summary 和可选 PushPlus 消息 |

### 设计特点与运行边界

- **云端执行**：默认支持的签到和领奖通过 HTTP 请求完成，本地电脑无需持续开机。
- **状态持久化**：续期成功立即保存，减少后续账号或任务中断导致新凭据丢失的情况。
- **多账号隔离**：逐账号执行，单个账号或单项操作失败后继续处理其他项目，并在最终结果中报告异常。
- **按状态执行**：任务下架、过期或锁定后跳过；未知待完成任务仅报告，不根据标题生成或执行代码。
- **平台限制**：桌面操作等能力属于原完整任务模式，默认免对话工作流不执行；账号资格、服务端规则与接口变更仍可能影响运行。

### 安全与维护

- 运行仓库必须为私有仓库，避免公开真实凭据、账号状态文件或未脱敏日志。
- Token 自动续期不等于永久有效，认证失效时仍需重新登录授权。
- 工作流成功不代表必然获得新增积分；当天已签到或没有可领奖任务时，本轮奖励可以为 0。
- 新增免对话模块使用 HTTPS 证书校验；原完整流程仍有待逐步改进的证书校验及凭据留存方式。

</details>

## 🚀 五分钟部署

### 1. 用模板创建自己的仓库

点击页面右上角：

```text
Use this template
→ Create a new repository
```

+ 仓库名称可以随意填写
+ 可见性必须选择 `Private`
+ 最后点击 `Create repository`

> [!IMPORTANT]
> 使用中的仓库必须保持私有。任务运行后会保存用于自动续期的 Token，不要把自己的运行仓库公开。

### 2. 获取 Token

先在电脑上安装并登录 WorkBuddy，进入主界面后再运行对应命令。按提示填写**当前登录账号的手机号**。

以下四段命令均可**独立运行**，自行读取并处理本机凭据，不依赖其他命令或剪贴板已有内容。支持明文及受支持的 `$wbEncrypted / suite 1` 加密字段；其他客户端版本可能需要进一步适配。

命令只读取认证文件，不修改客户端登录状态、不发送网络请求。加密字段通过本机 WorkBuddy 客户端运行时处理。提取成功不代表已通过服务端有效性验证。

#### 首次配置：获取 手机号:AT:RT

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
    if ($phone -notmatch '^\+?[0-9]{5,20}$') { throw "手机号格式不正确" }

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
                    $icon = ([string]$app.DisplayIcon -replace ',\s*-?\d+\s*$', '').Trim().Trim('"')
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
        if (-not $v -or $v -cnotmatch '^[A-Za-z0-9._~+/-]+=*$') { throw "$name 为空或格式异常" }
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

#### 后续维护：生成 JSON 文件内容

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
    if ($phone -notmatch '^\+?[0-9]{5,20}$') { throw '手机号格式不正确' }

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
                    $icon = ([string]$app.DisplayIcon -replace ',\s*-?\d+\s*$', '').Trim().Trim('"')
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
        if (-not $v -or $v -cnotmatch '^[A-Za-z0-9._~+/-]+=*$') { throw "$name 为空或格式异常" }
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

### 3. 把 Token 放进 GitHub Secret

进入自己刚创建的私有仓库：

```text
Settings
→ Secrets and variables
→ Actions
→ New repository secret
```

填写：

```text
Name: WORKBUDDY_REFRESH_TOKEN
Secret: 手机号:AT:RT
```

运行第 2 步“首次配置”中的 macOS 或 Windows 命令，复制输出的完整一行；多个账号每行一个：

```text
手机号1:AT1:RT1
手机号2:AT2:RT2
```

第 2 步“后续维护”输出的 JSON 用于编辑 `wb_refresh_tokens.json`，与首次配置命令相互独立，不需要改动 `daily.py`。

需要微信通知时，可以再添加一个可选 Secret：

```text
Name: PUSHPLUS_TOKEN
Secret: 你的 PushPlus Token
```

### 4. 允许 Actions 保存新 Token

依次进入：

```text
Settings
→ Actions
→ General
→ Workflow permissions
```

选择 `Read and write permissions`，然后点击 `Save`。

### 5. 点一下，让它跑起来

打开仓库的 `Actions` 页面：

```text
Daily
→ Run workflow
→ Run workflow
```

看到绿色对勾就说明部署成功 🎉

之后它会按照设定时间自动运行，你不需要重复添加 Token，也不需要保持电脑开机。

## 🔄 Token 为什么不用天天换

第一次运行时，工作流会从 `WORKBUDDY_REFRESH_TOKEN` 读取账号信息。

运行成功后，它会：

```text
读取初始 Token
→ 自动刷新
→ 生成 wb_refresh_tokens.json
→ 保存最新 Token
→ 下次继续使用
```

所以正常情况下环境变量只需要配置一次。首次成功运行后，工作流会优先读取私有仓库中的 `wb_refresh_tokens.json`，并持续更新它。

### 后续添加或更换账号：直接生成 JSON

完成首次环境变量配置并成功运行后，后续不需要再修改 `WORKBUDDY_REFRESH_TOKEN`。登录需要添加或更新的 WorkBuddy 桌面账号，重新运行第 2 步对应的 macOS 或 Windows 命令；终端会直接输出可复制的完整 JSON。

从终端输出开头的 `{` 到结尾的 `}` 全部复制，然后在私有仓库中编辑 `wb_refresh_tokens.json`。

单账号模板：

```json
{
  "手机号1": {
    "refresh_token": "RT1",
    "access_token": "AT1"
  }
}
```

多账号模板：

```json
{
  "手机号1": {
    "refresh_token": "RT1",
    "access_token": "AT1"
  },
  "手机号2": {
    "refresh_token": "RT2",
    "access_token": "AT2"
  }
}
```

> [!IMPORTANT]
> 多个账号必须写在同一个 JSON 最外层对象中。除最后一个账号外，每个账号结束的 `}` 后都要加英文逗号 `,`。不要把两个带外层 `{}` 的完整 JSON 直接首尾拼接。

添加新账号时保留原有节点并插入新节点；更新同一账号时，只替换对应手机号节点。提交后手动运行一次 `Daily` 验证，日志应显示正确的账号数量。

可参考仓库中的 [`wb_refresh_tokens.example.jsonc`](wb_refresh_tokens.example.jsonc)。它带有说明注释，仅供阅读；实际运行的 `wb_refresh_tokens.json` 必须保持标准 JSON，不能包含 `//` 或 `#` 注释。

## 📁 仓库里有什么

```text
.github/workflows/daily.yml  GitHub Actions 工作流
daily.py                     账号管理与运行入口
credit_runtime.py            免对话签到、领奖及积分统计
requirements.txt             Python 依赖
wb_refresh_tokens.example.jsonc  多账号填写示例（带注释，不参与运行）
LICENSE                      开源许可证
```

## 🔐 请认真看这几条

- 从模板创建的运行仓库必须保持 `Private`
- 不要公开手机号、AT、RT 或 `wb_refresh_tokens.json`
- 真实 Token 只能放在私有仓库的 `wb_refresh_tokens.json`，不要写进 README、脚本或工作流文件
- 不要让多个仓库同时运行同一个账号，否则 Token 可能互相覆盖
- 更换仓库前，先停用旧仓库的 Actions

## ❓ 常见问题

<details>
<summary><strong>为什么有些桌面任务没有执行？</strong></summary>

默认工作流使用免对话模式，不执行桌面、旧聊天或专家任务。原完整任务模式保留兼容；使用该模式时，依赖 Windows 的流程在 Linux Runner 中会跳过，其他任务仍取决于当前官方规则和账号条件。

</details>

<details>
<summary><strong>为什么提示找不到认证文件？</strong></summary>

请先登录 WorkBuddy 桌面端并进入主界面，然后重新运行获取 Token 的命令。

</details>

<details>
<summary><strong>以后还需要重新添加 Token 吗？</strong></summary>

通常不需要。工作流会自动刷新并保存最新 Token；只有认证彻底失效时才需要重新获取。

</details>

## 📄 许可证

本项目采用 [MIT License](LICENSE)。

如果这个项目帮你省下了一点时间，欢迎点个 ⭐。


## 🤝 欢迎贡献

欢迎通过 Issue 和 Pull Request 参与项目维护与改进。

- [问题反馈（Question）](https://github.com/gdemoni/workbuddy-Auto/issues/new?template=question.yml)：报告异常、兼容性问题或使用疑问。
- [新功能建议（New Feature）](https://github.com/gdemoni/workbuddy-Auto/issues/new?template=new_feature.yml)：提出功能需求或优化建议。
- [Pull Request 模板](.github/pull_request_template.md)：提交代码时请说明问题、改动及验证结果，并关联对应 Issue。

### 贡献流程

1. Fork 本项目到自己的 GitHub 账号。
2. 创建功能分支：`git checkout -b feature/your-feature`。
3. 提交修改：`git add .`，然后执行 `git commit -m "feat: describe your change"`。
4. 推送分支：`git push origin feature/your-feature`。
5. 提交 Pull Request，并填写关联 Issue（如 `Closes #15`）。

### 提交前请注意

- 每个 PR 尽量聚焦一个主题；大型重构、依赖更新及工作流变更建议拆分提交。
- 若修改默认行为、配置格式或兼容性，请说明影响范围、迁移步骤及回滚方案。
- 新功能与缺陷修复应提供相应测试；涉及用户可见变化时同步更新文档。
- 请勿提交真实账号、Token、Cookie、密码、认证文件或未脱敏的日志。
- 安全相关问题请通过 GitHub 私密渠道或联系维护者反馈，不要在公开 Issue 中披露敏感细节。

贡献前请先查看 [现有 Issues](https://github.com/gdemoni/workbuddy-Auto/issues) 和 [Pull Requests](https://github.com/gdemoni/workbuddy-Auto/pulls)，避免重复工作。
