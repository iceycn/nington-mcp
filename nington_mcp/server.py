from __future__ import annotations

import json
import os

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool

from nington_mcp.totp import generate_from_activation

ENV_ACTIVATION_CODE = "NINGTON_ACTIVATION_CODE"


def tool_definitions():
    return [
        {
            "name": "nington_generate_totp",
            "description": (
                "生成宁盾当前 6 位动态码（crypto:2 / SM3）。"
                "优先用参数 activation_code；未传则读环境变量 NINGTON_ACTIVATION_CODE。"
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "activation_code": {
                        "type": "string",
                        "description": (
                            "宁盾激活码 Base64；可省略，此时使用 mcp.json 里的 "
                            "NINGTON_ACTIVATION_CODE"
                        ),
                    },
                },
            },
        },
    ]


def resolve_activation_code(arguments=None) -> str | None:
    arguments = arguments or {}
    code = (arguments.get("activation_code") or "").strip()
    if code:
        return code
    return (os.environ.get(ENV_ACTIVATION_CODE) or "").strip() or None


def handle_tool(name, arguments=None):
    arguments = arguments or {}
    if name != "nington_generate_totp":
        return {"ok": False, "error": f"未知工具: {name}"}
    activation_code = resolve_activation_code(arguments)
    if not activation_code:
        return {
            "ok": False,
            "error": f"缺少激活码：请传 activation_code，或在 mcp.json env 配置 {ENV_ACTIVATION_CODE}",
        }
    try:
        return generate_from_activation(str(activation_code))
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}


async def list_tools(ctx, params) -> ListToolsResult:
    return ListToolsResult(
        tools=[
            Tool(name=item["name"], description=item["description"], inputSchema=item["inputSchema"])
            for item in tool_definitions()
        ]
    )


async def call_tool(ctx, params) -> CallToolResult:
    payload = handle_tool(params.name, params.arguments or {})
    return CallToolResult(content=[TextContent(type="text", text=json.dumps(payload, ensure_ascii=False))])


server = Server(
    "nington-mcp",
    on_list_tools=list_tools,
    on_call_tool=call_tool,
)


async def main():
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


def main_sync() -> None:
    import asyncio

    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
