"""MCP server for website UI element graph crawling."""

from mcp.server.fastmcp import FastMCP

from .config import DEFAULT_MAX_DEPTH, DEFAULT_MAX_PAGES
from .crawler import crawl_website
from .models import CrawlResult

# Create the MCP server
mcp = FastMCP("Web Crawler")


@mcp.tool()
async def crawl_site(
    base_url: str,
    max_pages: int = DEFAULT_MAX_PAGES,
    max_depth: int = DEFAULT_MAX_DEPTH,
) -> CrawlResult:
    """Crawl a website and return a graph of UI elements and their relationships.

    Args:
        base_url: The starting URL to crawl (e.g., "https://example.com")
        max_pages: Maximum number of pages to crawl (default: 50)
        max_depth: Maximum depth from base URL to crawl (default: 3)

    Returns:
        A CrawlResult containing:
        - metadata: Crawl statistics (pages, elements, duration)
        - nodes: Pages and interactive UI elements
        - edges: Relationships (contains, navigates_to, links_to)
    """
    # Validate URL
    if not base_url.startswith(("http://", "https://")):
        base_url = f"https://{base_url}"

    # Clamp values to reasonable limits
    max_pages = min(max(1, max_pages), 200)
    max_depth = min(max(1, max_depth), 10)

    # Run the crawler
    result = await crawl_website(base_url, max_pages, max_depth)

    return result


def main():
    """Entry point for the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
