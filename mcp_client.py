
import os
import asyncio

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_groq import ChatGroq

load_dotenv(override=True)


# ==========================================
# 1. API KEYS
# ==========================================

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
AVIATION_API_KEY = os.getenv("AVIATION_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

for key_name, key_value in {
    "TAVILY_API_KEY": TAVILY_API_KEY,
    "AVIATION_API_KEY": AVIATION_API_KEY,
    "OPENWEATHER_API_KEY": OPENWEATHER_API_KEY,
    "GROQ_API_KEY": GROQ_API_KEY,
}.items():
    if not key_value:
        raise ValueError(f"{key_name} not found in .env")


# ==========================================
# 2. MCP SERVER URLS
# ==========================================

AVIATION_MCP_URL = "http://aviationstack:8001/mcp"
WEATHER_MCP_URL = "http://weather:8002/mcp"


# ==========================================
# 3. MCP CLIENT CONFIGURATION
# ==========================================

client = MultiServerMCPClient({

    "tavily": {
        "transport": "streamable_http",
        "url": (
            "https://mcp.tavily.com/mcp/"
            f"?tavilyApiKey={TAVILY_API_KEY}"
        )
    },

    "aviationstack": {
        "transport": "streamable_http",
        "url": AVIATION_MCP_URL
    },

    "weather": {
        "transport": "streamable_http",
        "url": WEATHER_MCP_URL
    }

})


# ==========================================
# 4. GLOBAL TOOL STORAGE
# ==========================================

all_tools = {}
search_tool = None
aviation_tools = {}
weather_tools = {}


# ==========================================
# 5. INITIALIZE MCP
# ==========================================

async def initialize_mcp():

    global all_tools
    global search_tool
    global aviation_tools
    global weather_tools

    if all_tools:
        return

    print("\nInitializing MCP Servers...")

    try:

        tools = await client.get_tools()

        if not tools:
            raise RuntimeError("No MCP tools found!")

        all_tools = {
            tool.name: tool
            for tool in tools
        }

        print("\n========== AVAILABLE MCP TOOLS ==========")

        for tool in tools:
            print("Tool:", tool.name)
            print("Description:", tool.description)
            print("Schema:", tool.args)

        # Tavily tools
        search_tool = next(
            (
                tool for tool in tools
                if "tavily_search" in tool.name.lower()
            ),
            None
        )

        # AviationStack tools
        aviation_tools = {
            tool.name: tool
            for tool in tools
            if any(
                word in tool.name.lower()
                for word in ["airport", "airline", "flight"]
            )
        }

        # Weather tools
        weather_tools = {
            tool.name: tool
            for tool in tools
            if tool.name in [
                "get_current_weather",
                "get_forecast"
            ]
        }

        print(
            "\nTavily:",
            search_tool.name if search_tool else "Not found"
        )

        print("Aviation:", list(aviation_tools.keys()))
        print("Weather:", list(weather_tools.keys()))

        print("\nMCP Initialization Complete!")

    except Exception as e:

        all_tools = {}
        search_tool = None
        aviation_tools = {}
        weather_tools = {}

        raise RuntimeError(
            f"MCP initialization failed: {type(e).__name__}: {e}"
        ) from e


# ==========================================
# 6. GENERIC TOOL CALL
# ==========================================

async def call_tool(tool_name: str, arguments: dict = None):

    await initialize_mcp()

    tool = all_tools.get(tool_name)

    if tool is None:
        raise ValueError(
            f"Tool '{tool_name}' not found. "
            f"Available tools: {list(all_tools.keys())}"
        )

    return await tool.ainvoke(arguments or {})


# ==========================================
# 7. TAVILY SEARCH
# ==========================================

async def tavily_mcp_search(query: str):

    await initialize_mcp()

    if search_tool is None:
        raise RuntimeError("Tavily search tool unavailable")

    return await search_tool.ainvoke({
        "query": query
    })


# Compatibility function for agents.py
async def tavily_search(query: str):
    return await tavily_mcp_search(query)


# ==========================================
# 8. AVIATION TOOLS
# ==========================================

async def aviation_mcp_call(
    tool_name: str,
    arguments: dict = None
):

    await initialize_mcp()

    tool = aviation_tools.get(tool_name)

    if tool is None:
        raise ValueError(
            f"Aviation tool '{tool_name}' not found. "
            f"Available: {list(aviation_tools.keys())}"
        )

    return await tool.ainvoke(arguments or {})


async def get_airports(arguments: dict = None):

    await initialize_mcp()

    tool = next(
        (
            t for n, t in aviation_tools.items()
            if "airport" in n.lower()
        ),
        None
    )

    if tool is None:
        raise RuntimeError("Airport tool unavailable")

    return await tool.ainvoke(arguments or {})


async def get_airlines(arguments: dict = None):

    await initialize_mcp()

    tool = next(
        (
            t for n, t in aviation_tools.items()
            if "airline" in n.lower()
        ),
        None
    )

    if tool is None:
        raise RuntimeError("Airline tool unavailable")

    return await tool.ainvoke(arguments or {})


async def get_flights(arguments: dict):

    await initialize_mcp()

    tool = next(
        (
            t for n, t in aviation_tools.items()
            if "flight" in n.lower()
        ),
        None
    )

    if tool is None:
        raise RuntimeError("Flight tool unavailable")

    return await tool.ainvoke(arguments)


# Compatibility functions for your earlier agents.py

async def list_airports(search: str = "", limit: int = 10):

    return await get_airports({
        "search": search,
        "limit": limit,
        "offset": 0
    })


async def list_airlines(search: str = "", limit: int = 10):

    return await get_airlines({
        "search": search,
        "limit": limit,
        "offset": 0
    })


# ==========================================
# 9. WEATHER TOOLS
# ==========================================

async def weather_mcp_search(city: str):

    return await call_tool(
        "get_current_weather",
        {"city": city}
    )


async def forecast_mcp_search(city: str):

    return await call_tool(
        "get_forecast",
        {"city": city}
    )


async def current_weather(city: str):

    return await weather_mcp_search(city)


async def forecast(city: str):

    return await forecast_mcp_search(city)


# ==========================================
# 10. GROQ MODEL
# ==========================================

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    temperature=0,
    api_key=GROQ_API_KEY
)


# ==========================================
# 11. DESTINATION EXTRACTOR
# ==========================================

async def extract_destination(query: str):

    prompt = f"""
    Extract only the destination city or country
    from the following travel request.

    Return only the destination name.

    Travel request: {query}
    """

    response = await llm.ainvoke(prompt)

    return response.content.strip()


# ==========================================
# 12. TEST MCP CLIENT
# ==========================================

async def main():

    await initialize_mcp()

    print("\n========== TESTING AIRPORTS ==========")

    airports = await list_airports("Tokyo", limit=10)
    print(airports)

    print("\n========== TESTING WEATHER ==========")

    weather = await weather_mcp_search("Tokyo")
    print(weather)

    print("\n========== TESTING FORECAST ==========")

    forecast_data = await forecast_mcp_search("Tokyo")
    print(forecast_data)

    print("\nMCP Client is Ready!")


if __name__ == "__main__":
    asyncio.run(main())
