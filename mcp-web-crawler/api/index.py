"""Vercel serverless function for MCP Streamable HTTP transport."""
from mcp.server.fastmcp import FastMCP

from mcp_web_crawler.config import DEFAULT_MAX_DEPTH, DEFAULT_MAX_PAGES
from mcp_web_crawler.crawler import crawl_website
from mcp_web_crawler.models import CrawlResult

mcp = FastMCP("Web Crawler")


@mcp.tool()
async def crawl_site(
    base_url: str,
    max_pages: int = DEFAULT_MAX_PAGES,
    max_depth: int = DEFAULT_MAX_DEPTH,
) -> CrawlResult:
    """Crawl a website and return a graph of UI elements and their relationships."""
    if not base_url.startswith(("http://", "https://")):
        base_url = f"https://{base_url}"

    max_pages = min(max(1, max_pages), 200)
    max_depth = min(max(1, max_depth), 10)

    result = await crawl_website(base_url, max_pages, max_depth)
    return result


app = mcp.streamable_http_app()
