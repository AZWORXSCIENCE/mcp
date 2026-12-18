"""Independent official SDK probe. Requires mcp==2.3.0 (CI only)."""
import asyncio,os,sys
from importlib.metadata import version
from pathlib import Path
from mcp import Client,StdioServerParameters
async def main():
    assert version("mcp")=="2.3.0"
    server=StdioServerParameters(command=sys.executable,args=["-B",str(Path(__file__).with_name("mcp_server.py")),os.environ["KG_ROOT"],os.environ["AGENTS_ROOT"]])
    async with Client(server,mode="auto") as client:
        assert client.protocol_version=="2026-07-28"
        tools=await client.list_tools()
        assert [t.name for t in tools.tools]==["graph.query"]
        resources=await client.list_resources()
        assert len(resources.resources)==4
        print("Official MCP SDK 2.3.0 discovery, tool and resource list succeeded.")
if __name__=="__main__":asyncio.run(main())
