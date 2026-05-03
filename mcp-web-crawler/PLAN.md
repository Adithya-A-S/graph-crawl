# MCP Server: Website UI Element Graph Crawler

## Summary
Create a Python MCP server that crawls websites, extracts interactive UI elements, and returns a JSON graph of their relationships.

**Input**: Base URL + optional max_pages/max_depth
**Output**: JSON graph with pages, elements, and relationships

---

## Tech Stack
- **MCP Framework**: Python SDK with FastMCP (`mcp[cli]`)
- **Browser Automation**: Playwright (async)
- **Models**: Pydantic for typed JSON output
- **Transport**: stdio (works with Claude Desktop)

---

## File Structure
```
D:\v0-hackathon\mcp-web-crawler\
├── pyproject.toml
├── src/mcp_web_crawler/
│   ├── __init__.py
│   ├── server.py          # MCP server entry point
│   ├── crawler.py         # BFS crawler (adapted from flurf2.0)
│   ├── page_parser.py     # DOM element extraction (port from flurf2.0)
│   ├── graph_builder.py   # In-memory graph → JSON
│   ├── models.py          # Pydantic schemas
│   └── config.py          # Constants
```

---

## JSON Graph Schema

```json
{
  "metadata": {
    "base_url": "https://example.com",
    "crawled_at": "2026-05-03T12:00:00Z",
    "total_pages": 15,
    "total_elements": 234,
    "max_depth_reached": 3,
    "crawl_duration_ms": 45000
  },
  "nodes": {
    "pages": [
      {"id": "page_abc", "url": "...", "title": "...", "page_type": "dashboard", ...}
    ],
    "elements": [
      {"id": "elem_def", "page_id": "page_abc", "selector": "#btn", "element_type": "clickable", "text": "Submit", ...}
    ]
  },
  "edges": {
    "contains": [{"source": "page_abc", "target": "elem_def"}],
    "navigates_to": [{"source": "elem_def", "target": "page_xyz", "trigger": "click"}],
    "links_to": [{"source": "page_abc", "target": "page_xyz", "element_id": "elem_def"}]
  }
}
```

---

## MCP Tool Definition

```python
@mcp.tool()
async def crawl_site(
    base_url: str,
    max_pages: int = 50,
    max_depth: int = 3
) -> CrawlResult:
    """Crawl a website and return a graph of UI elements and their relationships."""
```

---

## Implementation Steps

### 1. Project Setup
- Create `mcp-web-crawler/` directory
- Write `pyproject.toml` with dependencies: `mcp[cli]`, `playwright`, `pydantic`
- Run `playwright install chromium`

### 2. Core Models (`models.py`)
- `PageNode`: id, url, title, page_type, has_form, has_table, depth
- `ElementNode`: id, page_id, selector, tag, element_type, text, aria_label, role, href, is_visible, bounding_box, parent_section
- `Edge`: type, source, target, trigger/section
- `CrawlResult`: metadata, nodes, edges

### 3. Element Extraction (`page_parser.py`)
Port from `D:\gitlab\flurf2.0\ETL\dom_crawler\page_parser.py`:
- JavaScript-based DOM extraction via `page.evaluate()`
- Interactive selectors: `a[href]`, `button`, `input`, `select`, `textarea`, `[role="button"]`, etc.
- Element classification: link, input, select, checkbox, radio, clickable, tab, menu_item, toggle
- Metadata: selector, text, aria_label, bounding_box, parent_section, visibility

### 4. Graph Builder (`graph_builder.py`)
- In-memory storage for pages and elements
- Methods: `add_page()`, `add_element()`, `add_navigation()`, `add_page_link()`
- `to_json()` → returns `CrawlResult`

### 5. BFS Crawler (`crawler.py`)
Adapt from `D:\gitlab\flurf2.0\ETL\dom_crawler\crawler.py`:
- Queue-based BFS with depth tracking
- Domain filtering (internal links only)
- URL resolution and deduplication
- Playwright navigation with `wait_until="networkidle"`

### 6. MCP Server (`server.py`)
- FastMCP setup with `crawl_site` tool
- Entry point: `mcp.run()`

---

## Key Code to Port from flurf2.0

| File | What to Port |
|------|--------------|
| `ETL/dom_crawler/page_parser.py` | JavaScript extraction code, element classification, `extract_elements()` |
| `ETL/dom_crawler/crawler.py` | BFS algorithm, `_is_internal()`, `_resolve_url()` |
| `ETL/dom_crawler/config.py` | `INTERACTIVE_SELECTORS` list |

---

## Verification
1. Install: `pip install -e .` + `playwright install chromium`
2. Run server: `python -m mcp_web_crawler.server`
3. Test with MCP Inspector or Claude Desktop
4. Verify crawl output on a test site (e.g., https://example.com)

---

## Dependencies
```toml
[project]
dependencies = [
    "mcp[cli]>=1.2.0",
    "playwright>=1.40.0",
    "pydantic>=2.0.0",
]
```
