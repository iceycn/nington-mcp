# 宁盾 MCP 服务器

**宁盾 MCP 服务器** 是一个基于 [MCP 协议](https://modelcontextprotocol.io) 的宁盾动态口令服务。AI 助手（如 Cursor、Claude Desktop、Trae）可以直接生成当前 6 位动态码，用于需要宁盾二次验证的登录。

**核心价值**：把「打开令牌、抄 6 位数字、填进登录框」收成一次工具调用。算法是 crypto:2 / SM3，和「宁盾令牌」一致。激活码只留在本机 MCP 配置里。

**使用它能带来什么**：

- 直接让 AI 取出当前宁盾动态码
- 返回剩余有效秒数，以及前后两个时间窗口的码
- 单独安装、单独配置、单独取码，任何需要宁盾二次验证的登录都能调用
- 可以和 [Cisco VPN MCP](https://github.com/Wandering/login-cisco-vpn) 联动：思科连 VPN 时自动填同一套动态码
- 兼容 Cursor、Claude Desktop、Trae 等 stdio MCP 客户端
- Windows 和 macOS 用同一套代码

---

## 📚 目录

- [功能特性](#-功能特性)
- [为什么选择它](#-为什么选择它)
- [快速开始](#-快速开始)
- [配置说明](#-配置说明)
- [工具列表](#-工具列表)
- [使用示例](#-使用示例)
- [可选联动：Cisco VPN](#-可选联动cisco-vpn)
- [开发](#-开发)
- [常见问题](#-常见问题)
- [注意事项](#-注意事项)

---

## ✨ 功能特性

- **🔢 生成动态码**：`nington_generate_totp` 返回当前 6 位宁盾口令
- **⏱️ 时间窗口**：返回 `remaining`，以及 `prev_code`、`next_code`
- **🔑 两种取码方式**：优先使用调用参数 `activation_code`，未传则读环境变量 `NINGTON_ACTIVATION_CODE`
- **🔗 独立服务**：本服务只负责生成动态码，任何需要宁盾验证的登录都可以调用
- **🔌 可选联动**：Cisco VPN MCP 可以调用同一套生成函数，连接时自动填码
- **🔒 本地计算**：动态码在本机算出，不请求第三方服务
- **⚡ 多客户端**：配置格式是标准 `mcpServers`

---

## 🚀 为什么选择它

没有 MCP 时，登录往往是：

1. 打开宁盾令牌，看当前 6 位数字
2. 在验证码还没过期前填进登录框
3. 网页、VPN、其他系统只要要求宁盾验证，都要再做一遍

接入本服务后：

```
你：生成当前宁盾动态码

AI：已生成。当前码 6 位，剩余 42 秒。
```

宁盾 MCP 本身是独立服务：单独配置激活码后即可取码。Cisco VPN MCP 可以调用同一套动态码算法完成二次验证，这只是联动能力。

---

## 🏁 快速开始

### 环境要求

| 组件 | 版本要求 | 说明 |
|------|----------|------|
| **Python** | ≥ 3.11 | 核心运行环境 |
| **宁盾激活码** | - | 公司发放的激活码原文 |

### 1. 准备激活码

把宁盾激活码原文准备好。它是一段 Base64 文本，后面写进 MCP 配置的 `NINGTON_ACTIVATION_CODE`。不要把激活码提交到 git。

### 2. 安装

#### 方式一：uvx 运行（推荐，无需安装）

```bash
uvx nington-mcp
```

#### 方式二：pip 安装

```bash
pip install nington-mcp
```

#### 方式三：源码安装

```bash
git clone https://github.com/iceycn/nington-mcp.git
cd nington-mcp
pip install -e .
```

安装后这两条启动命令等价：

```bash
nington-mcp
python -m nington_mcp.server
```

### 3. 配置 MCP 客户端

图形界面里的 MCP 客户端经常继承不到终端的 `PATH`。`command` 请写成 Python 的绝对路径：

```bash
python -c "import sys; print(sys.executable)"
```

#### Cursor / Trae

配置文件位置：

| 客户端 | Windows | macOS |
|--------|---------|-------|
| Cursor（当前项目） | 项目下的 `.cursor\mcp.json` | 项目下的 `.cursor/mcp.json` |
| Cursor（所有项目） | `%USERPROFILE%\.cursor\mcp.json` | `~/.cursor/mcp.json` |
| Claude Desktop | `%APPDATA%\Claude\claude_desktop_config.json` | `~/Library/Application Support/Claude/claude_desktop_config.json` |

Windows 示例：

```json
{
  "mcpServers": {
    "nington": {
      "command": "C:\\Users\\YOU\\AppData\\Local\\Programs\\Python\\Python314\\python.exe",
      "args": ["-m", "nington_mcp.server"],
      "env": {
        "NINGTON_ACTIVATION_CODE": "粘贴宁盾激活码"
      }
    }
  }
}
```

macOS 示例。请用自己安装的 Python，例如 Homebrew 的 `/opt/homebrew/bin/python3`：

```json
{
  "mcpServers": {
    "nington": {
      "command": "/opt/homebrew/bin/python3",
      "args": ["-m", "nington_mcp.server"],
      "env": {
        "NINGTON_ACTIVATION_CODE": "粘贴宁盾激活码"
      }
    }
  }
}
```

pip 安装后，如果 `nington-mcp` 已在 PATH 里，也可以写成：

```json
{
  "mcpServers": {
    "nington": {
      "command": "nington-mcp",
      "env": {
        "NINGTON_ACTIVATION_CODE": "粘贴宁盾激活码"
      }
    }
  }
}
```

或使用 uvx：

```json
{
  "mcpServers": {
    "nington": {
      "command": "uvx",
      "args": ["nington-mcp"],
      "env": {
        "NINGTON_ACTIVATION_CODE": "粘贴宁盾激活码"
      }
    }
  }
}
```

可复制的模板见 [examples/mcp.json](examples/mcp.json)。图形界面找不到命令时，把 `command` 换成上面打印出的 Python 路径，并保留 `args: ["-m", "nington_mcp.server"]`。改完后重新加载 MCP。

#### 命令行运行

```bash
# Windows PowerShell
$env:NINGTON_ACTIVATION_CODE = "粘贴宁盾激活码"
nington-mcp

# macOS
export NINGTON_ACTIVATION_CODE="粘贴宁盾激活码"
nington-mcp
```

---

## ⚙️ 配置说明

### 环境变量

| 变量名 | 必填 | 说明 | 默认值 |
|--------|------|------|--------|
| `NINGTON_ACTIVATION_CODE` | ✅ | 宁盾激活码原文。调用时如果另外传入 `activation_code`，以参数为准 | - |

---

## 🔧 工具列表

| 工具名 | 描述 | 必填参数 |
|--------|------|----------|
| `nington_generate_totp` | 生成宁盾当前 6 位动态码（crypto:2 / SM3） | 无。未配置环境变量时需要传 `activation_code` |

成功时返回 JSON，主要字段：

| 字段 | 说明 |
|------|------|
| `ok` | 是否成功 |
| `code` | 当前 6 位动态码 |
| `remaining` | 当前码还剩多少秒 |
| `prev_code` | 上一个时间窗口的码 |
| `next_code` | 下一个时间窗口的码 |
| `company_name` | 激活码里的公司名 |
| `serial` | 令牌序列号 |
| `time_step` | 时间窗口秒数，通常为 60 |

失败时 `ok` 为 `false`，`error` 说明原因，例如缺少激活码或激活码无法解析。

---

## 💡 使用示例

### 生成当前动态码

```
请生成当前宁盾动态码
```

### 查看还剩几秒

```
宁盾这个码还剩多少秒？
```

### 临时使用另一枚令牌

```
用这段激活码生成宁盾动态码：……
```

日常使用把激活码放在 MCP 配置里即可，不必每次把激活码写进对话。

---

## 🔗 可选联动：Cisco VPN

宁盾 MCP 单独安装、单独配置即可使用。Cisco VPN 是其中一个会用到宁盾动态码的场景。

连公司 VPN 时，可以把 [login-cisco-vpn](https://github.com/Wandering/login-cisco-vpn) 装进同一个 Python，并写在同一份 MCP 配置里。思科的 `cisco_vpn_connect` 会调用这里的动态码算法完成二次验证，由思科服务自己填码。

两个进程的环境变量不共享。联动取码时，`NINGTON_ACTIVATION_CODE` 在 `nington` 和 `cisco-vpn` 下面都要写同一份激活码。只使用宁盾 MCP 时，只配置 `nington` 即可。

```bash
pip install nington-mcp
```

联动时再安装思科服务：

```bash
pip install "cisco-vpn-mcp @ git+https://github.com/Wandering/login-cisco-vpn.git"
```

单独取码时调用 `nington_generate_totp`。已经启用 Cisco 联动、并且正在连 VPN 时，直接调用 `cisco_vpn_connect`。同一个 60 秒码成功使用一次后，再拿去填同一处登录通常会被拒绝。

思科仓库里的合并配置模板：`examples/mcp.together.json`。

---

## 🛠️ 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 本地运行
# Windows PowerShell
$env:NINGTON_ACTIVATION_CODE = "粘贴宁盾激活码"
python -m nington_mcp.server
```

测试不使用真实激活码。

---

## ❓ 常见问题

### Q: 提示缺少激活码

A: 在 MCP 配置的 `env` 里加上 `NINGTON_ACTIVATION_CODE`，或在调用工具时传入 `activation_code`。改完配置后重新加载 MCP。

### Q: 提示激活码解析失败

A: 确认填的是激活码原文，没有多余空格或换行，也没有只复制了其中一段。

### Q: `pip install nington-mcp` 失败

A: 确认 Python 版本不低于 3.11，并且能访问 PyPI。源码安装才需要 GitHub 权限。

### Q: MCP 客户端提示找不到命令

A: 先执行 `pip install nington-mcp`。如果图形界面仍找不到 `nington-mcp`，把 `command` 改成 `python -c "import sys; print(sys.executable)"` 打印出的绝对路径，并保留 `args: ["-m", "nington_mcp.server"]`。也可以改用 `uvx`。

### Q: 登录提示动态码错误

A: 同一个 60 秒窗口里的码通常只能成功使用一次。等 `remaining` 归零、进入下一个窗口后再生成。本机时间需要和标准时间接近。

### Q: 宁盾 MCP 要和 Cisco VPN 一起装吗？

A: 宁盾 MCP 是独立服务，配置激活码后调用 `nington_generate_totp` 即可。Cisco VPN 可以选用同一套动态码完成二次验证。

### Q: 已经接了 Cisco VPN MCP，还要不要再配宁盾 MCP？

A: 只连 VPN 时，Cisco 服务在自己的 `env` 里写上激活码就能自动填码。如果还要在别的登录里单独取宁盾动态码，再把宁盾 MCP 也配上。

---

## ⚠️ 注意事项

1. **激活码安全**：激活码可以算出当前动态码，不要发到对话里，也不要提交到代码仓库
2. **只用于本人令牌**：这个服务会根据激活码生成动态码，只在你自己的机器上配置你自己的宁盾令牌
3. **时间窗口**：动态码按约 60 秒更换。剩余不足时先等下一个窗口，避免刚填入就过期
4. **版本更新**：执行 `pip install -U nington-mcp` 升级到最新发布

---

## 🔗 相关项目

- [juejin-release-mcp](https://github.com/iceycn/juejin-release-mcp) - 掘金 MCP 服务器
- [login-cisco-vpn](https://github.com/Wandering/login-cisco-vpn) - Cisco VPN MCP，可选用宁盾动态码完成二次验证
