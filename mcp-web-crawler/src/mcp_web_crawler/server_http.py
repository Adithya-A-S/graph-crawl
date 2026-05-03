import click
import uvicorn

from .server import mcp


@click.command()
@click.option("--port", default=8080, help="Port to listen on")
@click.option("--host", default="0.0.0.0", help="Host to bind to")
def main(port: int, host: str):
    """Run MCP server with Streamable HTTP transport."""
    mcp.settings.host = "*"
    app = mcp.streamable_http_app()
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    main()
