"""In-memory graph builder for crawl results."""

from datetime import datetime

from .models import (
    ContainsEdge,
    CrawlMetadata,
    CrawlResult,
    ElementNode,
    GraphEdges,
    GraphNodes,
    LinksToEdge,
    NavigatesToEdge,
    PageNode,
)


class GraphBuilder:
    """Builds an in-memory graph of pages and elements."""

    def __init__(self, base_url: str):
        """Initialize the graph builder.

        Args:
            base_url: The starting URL for the crawl
        """
        self.base_url = base_url
        self.start_time = datetime.utcnow()

        # Storage
        self._pages: dict[str, PageNode] = {}
        self._elements: dict[str, ElementNode] = {}

        # Edges
        self._contains: list[ContainsEdge] = []
        self._navigates_to: list[NavigatesToEdge] = []
        self._links_to: list[LinksToEdge] = []

        # Track max depth
        self._max_depth = 0

    def add_page(self, page: PageNode) -> None:
        """Add a page node to the graph.

        Args:
            page: The page node to add
        """
        self._pages[page.id] = page
        if page.depth > self._max_depth:
            self._max_depth = page.depth

    def add_element(self, element: ElementNode) -> None:
        """Add an element node to the graph.

        Also creates a 'contains' edge from the page to the element.

        Args:
            element: The element node to add
        """
        self._elements[element.id] = element

        # Create contains edge
        self._contains.append(
            ContainsEdge(source=element.page_id, target=element.id)
        )

    def add_navigation(
        self, element_id: str, target_page_id: str, trigger: str = "click"
    ) -> None:
        """Add a navigation edge from an element to a page.

        Args:
            element_id: ID of the element that triggers navigation
            target_page_id: ID of the target page
            trigger: The trigger action (click, submit, etc.)
        """
        self._navigates_to.append(
            NavigatesToEdge(source=element_id, target=target_page_id, trigger=trigger)
        )

    def add_page_link(
        self, source_page_id: str, target_page_id: str, element_id: str
    ) -> None:
        """Add a link edge from one page to another.

        Args:
            source_page_id: ID of the source page
            target_page_id: ID of the target page
            element_id: ID of the linking element
        """
        self._links_to.append(
            LinksToEdge(
                source=source_page_id, target=target_page_id, element_id=element_id
            )
        )

    def get_page(self, page_id: str) -> PageNode | None:
        """Get a page by ID."""
        return self._pages.get(page_id)

    def get_element(self, element_id: str) -> ElementNode | None:
        """Get an element by ID."""
        return self._elements.get(element_id)

    def has_page(self, page_id: str) -> bool:
        """Check if a page exists in the graph."""
        return page_id in self._pages

    def page_count(self) -> int:
        """Get the number of pages in the graph."""
        return len(self._pages)

    def element_count(self) -> int:
        """Get the number of elements in the graph."""
        return len(self._elements)

    def to_result(self) -> CrawlResult:
        """Convert the graph to a CrawlResult.

        Returns:
            The complete crawl result with metadata, nodes, and edges
        """
        end_time = datetime.utcnow()
        duration_ms = int((end_time - self.start_time).total_seconds() * 1000)

        metadata = CrawlMetadata(
            base_url=self.base_url,
            crawled_at=self.start_time,
            total_pages=len(self._pages),
            total_elements=len(self._elements),
            max_depth_reached=self._max_depth,
            crawl_duration_ms=duration_ms,
        )

        nodes = GraphNodes(
            pages=list(self._pages.values()),
            elements=list(self._elements.values()),
        )

        edges = GraphEdges(
            contains=self._contains,
            navigates_to=self._navigates_to,
            links_to=self._links_to,
        )

        return CrawlResult(metadata=metadata, nodes=nodes, edges=edges)
