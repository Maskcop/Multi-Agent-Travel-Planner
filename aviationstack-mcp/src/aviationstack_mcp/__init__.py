
"""AviationStack MCP server entry point."""

from .server import mcp


def main():
    mcp.settings.host = "0.0.0.0"
    mcp.settings.port = 8001

    mcp.settings.transport_security.enable_dns_rebinding_protection = True
    mcp.settings.transport_security.allowed_hosts = [
        "aviationstack:8001",
        "aviationstack:8001",
        "localhost:8001",
        "127.0.0.1:8001",
    ]

    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
