from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from mcp_server.tools import mcp_tools
import json


app = Server("mcp-ai-tools")


@app.list_tools()
async def list_tools():
    definitions = mcp_tools.get_tool_definitions()
    return [
        Tool(
            name=d.name,
            description=d.description,
            inputSchema=d.input_schema
        )
        for d in definitions
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict):
    result = {}

    if name == "dgp_govern_table":
        result = mcp_tools.govern_table(
            table_name=arguments.get("table_name", ""),
            table_alias=arguments.get("table_alias", ""),
            description=arguments.get("description", ""),
            fields=arguments.get("fields", [])
        )
    elif name == "dgp_validate_field":
        result = mcp_tools.validate_field(
            table_name=arguments.get("table_name", ""),
            field_name=arguments.get("field_name", ""),
            field_value=arguments.get("field_value")
        )
    elif name == "dgp_get_schema":
        result = mcp_tools.get_schema(
            table_name=arguments.get("table_name", "")
        )
    elif name == "dgp_list_tables":
        result = {"tables": mcp_tools.list_tables()}
    elif name == "query_data":
        result = {
            "table_name": arguments.get("table_name"),
            "fields": arguments.get("fields", []),
            "message": "数据查询功能通过 NL2SQL 服务实现"
        }
    else:
        result = {"error": f"未知工具: {name}"}

    return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]


async def run_mcp_server():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(run_mcp_server())