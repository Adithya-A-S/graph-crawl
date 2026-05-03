"""Pydantic models for the crawl result graph."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    """Bounding box coordinates for an element."""

    x: float
    y: float
    width: float
    height: float


class PageNode(BaseModel):
    """Represents a crawled page in the graph."""

    id: str = Field(description="Unique identifier for the page")
    url: str = Field(description="Full URL of the page")
    title: str = Field(default="", description="Page title from <title> tag")
    page_type: str = Field(
        default="page", description="Detected page type (dashboard, form, list, etc.)"
    )
    has_form: bool = Field(default=False, description="Whether page contains a form")
    has_table: bool = Field(default=False, description="Whether page contains a table")
    depth: int = Field(default=0, description="Crawl depth from base URL")


class ElementNode(BaseModel):
    """Represents an interactive UI element in the graph."""

    id: str = Field(description="Unique identifier for the element")
    page_id: str = Field(description="ID of the page containing this element")
    selector: str = Field(description="CSS selector to locate the element")
    tag: str = Field(description="HTML tag name (lowercase)")
    element_type: str = Field(
        description="Classification: link, input, select, checkbox, radio, clickable, tab, menu_item, toggle"
    )
    text: str = Field(default="", description="Visible text content")
    aria_label: Optional[str] = Field(
        default=None, description="ARIA label if present"
    )
    role: Optional[str] = Field(default=None, description="ARIA role if present")
    href: Optional[str] = Field(default=None, description="href attribute for links")
    is_visible: bool = Field(default=True, description="Whether element is visible")
    bounding_box: Optional[BoundingBox] = Field(
        default=None, description="Element position and size"
    )
    parent_section: Optional[str] = Field(
        default=None, description="Parent section/landmark if any"
    )


class Edge(BaseModel):
    """Represents a relationship between nodes."""

    source: str = Field(description="Source node ID")
    target: str = Field(description="Target node ID")


class ContainsEdge(Edge):
    """Page contains an element."""

    pass


class NavigatesToEdge(Edge):
    """Element navigates to a page when triggered."""

    trigger: str = Field(default="click", description="Trigger action (click, submit)")


class LinksToEdge(Edge):
    """Page links to another page via an element."""

    element_id: str = Field(description="ID of the linking element")


class GraphNodes(BaseModel):
    """Container for all nodes in the graph."""

    pages: list[PageNode] = Field(default_factory=list)
    elements: list[ElementNode] = Field(default_factory=list)


class GraphEdges(BaseModel):
    """Container for all edges in the graph."""

    contains: list[ContainsEdge] = Field(default_factory=list)
    navigates_to: list[NavigatesToEdge] = Field(default_factory=list)
    links_to: list[LinksToEdge] = Field(default_factory=list)


class CrawlMetadata(BaseModel):
    """Metadata about the crawl operation."""

    base_url: str = Field(description="Starting URL for the crawl")
    crawled_at: datetime = Field(
        default_factory=datetime.utcnow, description="Timestamp when crawl started"
    )
    total_pages: int = Field(default=0, description="Number of pages crawled")
    total_elements: int = Field(default=0, description="Number of elements extracted")
    max_depth_reached: int = Field(default=0, description="Maximum depth reached")
    crawl_duration_ms: int = Field(default=0, description="Total crawl time in ms")


class CrawlResult(BaseModel):
    """Complete crawl result with graph structure."""

    metadata: CrawlMetadata
    nodes: GraphNodes = Field(default_factory=GraphNodes)
    edges: GraphEdges = Field(default_factory=GraphEdges)
