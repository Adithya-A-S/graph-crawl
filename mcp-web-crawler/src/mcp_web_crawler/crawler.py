"""BFS web crawler with Playwright."""

import asyncio
import hashlib
from collections import deque
from urllib.parse import urljoin, urlparse

from playwright.async_api import Browser, async_playwright

from .config import DEFAULT_TIMEOUT_MS, DEFAULT_WAIT_UNTIL
from .graph_builder import GraphBuilder
from .models import CrawlResult, PageNode
from .page_parser import detect_page_type, extract_elements


def _generate_page_id(url: str) -> str:
    """Generate a unique page ID from URL."""
    # Normalize URL for ID generation
    parsed = urlparse(url)
    normalized = f"{parsed.netloc}{parsed.path}".rstrip("/")
    hash_val = hashlib.md5(normalized.encode()).hexdigest()[:8]
    return f"page_{hash_val}"


def _normalize_url(url: str) -> str:
    """Normalize a URL for deduplication."""
    parsed = urlparse(url)
    # Remove fragment and trailing slash
    normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/")
    if parsed.query:
        normalized += f"?{parsed.query}"
    return normalized


def _is_internal(url: str, base_domain: str) -> bool:
    """Check if a URL is internal to the base domain."""
    try:
        parsed = urlparse(url)
        # Must have http(s) scheme
        if parsed.scheme not in ("http", "https"):
            return False
        # Check domain matches
        return parsed.netloc == base_domain or parsed.netloc.endswith(
            f".{base_domain}"
        )
    except Exception:
        return False


def _resolve_url(href: str, base_url: str) -> str | None:
    """Resolve a potentially relative URL to absolute."""
    if not href:
        return None

    # Skip javascript:, mailto:, tel:, etc.
    if any(
        href.startswith(prefix)
        for prefix in ("javascript:", "mailto:", "tel:", "data:", "#")
    ):
        return None

    try:
        resolved = urljoin(base_url, href)
        return _normalize_url(resolved)
    except Exception:
        return None


async def crawl_website(
    base_url: str, max_pages: int = 50, max_depth: int = 3
) -> CrawlResult:
    """Crawl a website using BFS and extract UI elements.

    Args:
        base_url: Starting URL for the crawl
        max_pages: Maximum number of pages to crawl
        max_depth: Maximum depth from the base URL

    Returns:
        CrawlResult containing the graph of pages and elements
    """
    # Parse base URL to get domain
    parsed_base = urlparse(base_url)
    base_domain = parsed_base.netloc
    normalized_base = _normalize_url(base_url)

    # Initialize graph
    graph = GraphBuilder(base_url)

    # BFS queue: (url, depth)
    queue: deque[tuple[str, int]] = deque([(normalized_base, 0)])
    visited: set[str] = set()

    # URL to page ID mapping for link resolution
    url_to_page_id: dict[str, str] = {}

    async with async_playwright() as p:
        browser: Browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        )
        page = await context.new_page()

        while queue and graph.page_count() < max_pages:
            url, depth = queue.popleft()

            # Skip if already visited
            if url in visited:
                continue
            visited.add(url)

            # Skip if exceeds max depth
            if depth > max_depth:
                continue

            try:
                # Navigate to page
                response = await page.goto(
                    url,
                    wait_until=DEFAULT_WAIT_UNTIL,
                    timeout=DEFAULT_TIMEOUT_MS,
                )

                # Skip non-HTML responses
                if response and not response.headers.get(
                    "content-type", ""
                ).startswith("text/html"):
                    continue

                # Get final URL after redirects
                final_url = page.url
                normalized_final = _normalize_url(final_url)

                # Skip if final URL was already visited
                if normalized_final in visited and normalized_final != url:
                    continue
                visited.add(normalized_final)

                # Create page node
                page_id = _generate_page_id(normalized_final)
                url_to_page_id[normalized_final] = page_id

                # Get page title
                title = await page.title()

                # Detect page type
                page_type, has_form, has_table = await detect_page_type(page)

                page_node = PageNode(
                    id=page_id,
                    url=normalized_final,
                    title=title,
                    page_type=page_type,
                    has_form=has_form,
                    has_table=has_table,
                    depth=depth,
                )
                graph.add_page(page_node)

                # Extract elements
                elements = await extract_elements(page, page_id)
                for element in elements:
                    graph.add_element(element)

                    # Process links for BFS
                    if element.href and element.element_type == "link":
                        resolved_url = _resolve_url(element.href, normalized_final)
                        if resolved_url and _is_internal(resolved_url, base_domain):
                            if resolved_url not in visited:
                                queue.append((resolved_url, depth + 1))

                            # Track navigation relationship
                            if resolved_url in url_to_page_id:
                                target_page_id = url_to_page_id[resolved_url]
                                graph.add_navigation(element.id, target_page_id)
                                graph.add_page_link(page_id, target_page_id, element.id)

            except Exception as e:
                # Log error but continue crawling
                print(f"Error crawling {url}: {e}")
                continue

            # Small delay to be polite
            await asyncio.sleep(0.1)

        await browser.close()

    # Second pass: add navigation edges for discovered pages
    for element in graph._elements.values():
        if element.href and element.element_type == "link":
            resolved_url = _resolve_url(element.href, graph.base_url)
            if resolved_url and resolved_url in url_to_page_id:
                target_page_id = url_to_page_id[resolved_url]
                if target_page_id != element.page_id:
                    # Check if edge already exists
                    existing = any(
                        e.source == element.id and e.target == target_page_id
                        for e in graph._navigates_to
                    )
                    if not existing:
                        graph.add_navigation(element.id, target_page_id)
                        graph.add_page_link(element.page_id, target_page_id, element.id)

    return graph.to_result()
