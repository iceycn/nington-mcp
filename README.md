# 宁盾 MCP

用标准 [MCP](https://modelcontextprotocol.io)（stdio）生成宁盾当前 6 位动态码。算法是 crypto:2 / SM3，和「宁盾令牌」一致。激活码只放在本机 MCP 配置里，不要提交到仓库。

Windows 和 macOS 用同一套代码。两边的差别只是 Python 路径，以及 MCP 配置文件放在哪里。

## 和 Cisco VPN MCP 一起用

连公司 VPN 时，把本服务和 [login-cisco-vpn](https://github.com/Wandering/login-cisco-vpn) 装进同一个 Python，并写在同一份 MCP 配置里。思科的 `cisco_vpn_connect` 会自己调用这里的动态码算法完成二次验证。

两个进程的环境变量不共享。`NINGTON_ACTIVATION_CODE` 在 `nington` 和 `cisco-vpn` 下面都要写同一份激活码。连 VPN 时直接调用 `cisco_vpn_connect`，不要先取一次动态码再拿去登录。单独查看当前动态码时才调用 `nington_generate_totp`。

思科仓库里的合并配置模板：`examples/mcp.together.json`。

## 工具

`nington_generate_totp`

不传参数时，读取环境变量 `NINGTON_ACTIVATION_CODE`。也可以在调用时传入 `activation_code`。返回 JSON 里包含当前动态码 `code`、剩余秒数 `remaining`，以及相邻窗口的 `prev_code` 和 `next_code`。

## 安装

需要 Python 3.11 或更高版本。私有仓库需要本机已经能访问 GitHub。

```bash
pip install "nington-mcp @ git+https://github.com/Wandering/nington-mcp.git"
```

或者克隆后安装：

```bash
git clone https://github.com/Wandering/nington-mcp.git
cd nington-mcp
pip install .
```

启动命令：

```bash
nington-mcp
python -m nington_mcp.server
```

图形界面里的 MCP 客户端经常继承不到终端的 `PATH`。`command` 请写成 Python 的绝对路径：

```bash
python -c "import sys; print(sys.executable)"
```

## 环境变量

| 变量 | 必填 | 说明 |
|---|---|---|
| `NINGTON_ACTIVATION_CODE` | 是 | 宁盾激活码原文。调用工具时如果另外传入 `activation_code`，以参数为准 |

## 接到标准 MCP 客户端

配置格式在 Cursor、Claude Desktop 和其他 stdio MCP 客户端里相同。模板见 [examples/mcp.json](examples/mcp.json)。把 `command` 换成上一节打印出的 Python 绝对路径，把激活码换成你自己的。

改完后重新加载 MCP。

### Windows

配置文件放在下面任一位置：

| 客户端 | 路径 |
|---|---|
| Cursor（当前项目） | 项目下的 `.cursor\mcp.json` |
| Cursor（所有项目） | `%USERPROFILE%\.cursor\mcp.json` |
| Claude Desktop | `%APPDATA%\Claude\claude_desktop_config.json` |

`command` 示例：

```text
C:\Users\YOU\AppData\Local\Programs\Python\Python314\python.exe
```

### macOS

配置文件放在下面任一位置：

| 客户端 | 路径 |
|---|---|
| Cursor（当前项目） | 项目下的 `.cursor/mcp.json` |
| Cursor（所有项目） | `~/.cursor/mcp.json` |
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` |

`examples/mcp.json` 里的 `command` 是 Windows 路径。macOS 上改成你的 Python 绝对路径，例如 Homebrew 的 `/opt/homebrew/bin/python3`。不要用系统自带的 `/usr/bin/python3` 装第三方包，它经常没有权限。

`args` 和 `env` 与 Windows 相同：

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

## 开发

```bash
pip install -e ".[dev]"
python -m pytest
```

测试不使用真实激活码。

## 安全

不要把激活码写进代码、示例或 git。这个服务会根据激活码算出当前动态码，只在你自己的机器上配置你自己的宁盾令牌。
