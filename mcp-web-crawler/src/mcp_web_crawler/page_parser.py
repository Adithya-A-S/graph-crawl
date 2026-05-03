"""DOM element extraction from web pages using Playwright."""

import hashlib
from typing import Any

from playwright.async_api import Page

from .config import INTERACTIVE_SELECTOR
from .models import BoundingBox, ElementNode

# JavaScript code to extract interactive elements from the DOM
EXTRACT_ELEMENTS_JS = """
(selector) => {
    const elements = document.querySelectorAll(selector);
    const results = [];

    for (const el of elements) {
        // Skip hidden elements
        const style = window.getComputedStyle(el);
        const isVisible = style.display !== 'none' &&
                         style.visibility !== 'hidden' &&
                         style.opacity !== '0' &&
                         el.offsetParent !== null;

        // Get bounding box
        const rect = el.getBoundingClientRect();
        const boundingBox = {
            x: rect.x,
            y: rect.y,
            width: rect.width,
            height: rect.height
        };

        // Skip elements with no size (likely hidden)
        if (rect.width === 0 && rect.height === 0 && !el.closest('head')) {
            continue;
        }

        // Get text content (limited to prevent huge strings)
        let text = (el.textContent || '').trim().slice(0, 200);
        if (el.value) {
            text = el.value.slice(0, 200);
        }
        if (el.placeholder && !text) {
            text = el.placeholder;
        }

        // Find parent section/landmark
        let parentSection = null;
        const landmarks = ['main', 'nav', 'header', 'footer', 'aside', 'section', 'article'];
        let parent = el.parentElement;
        while (parent) {
            if (landmarks.includes(parent.tagName.toLowerCase()) ||
                parent.getAttribute('role') === 'region' ||
                parent.getAttribute('aria-label')) {
                parentSection = parent.getAttribute('aria-label') ||
                               parent.getAttribute('id') ||
                               parent.tagName.toLowerCase();
                break;
            }
            parent = parent.parentElement;
        }

        // Generate a unique selector
        let uniqueSelector = '';
        if (el.id) {
            uniqueSelector = '#' + CSS.escape(el.id);
        } else {
            // Build a path-based selector
            const path = [];
            let current = el;
            while (current && current !== document.body) {
                let selector = current.tagName.toLowerCase();
                if (current.id) {
                    selector = '#' + CSS.escape(current.id);
                    path.unshift(selector);
                    break;
                } else if (current.className && typeof current.className === 'string') {
                    const classes = current.className.trim().split(/\\s+/).filter(c => c && !c.includes(':'));
                    if (classes.length > 0) {
                        selector += '.' + classes.slice(0, 2).map(c => CSS.escape(c)).join('.');
                    }
                }
                // Add nth-child if needed for uniqueness
                const siblings = current.parentElement ?
                    Array.from(current.parentElement.children).filter(c => c.tagName === current.tagName) : [];
                if (siblings.length > 1) {
                    const index = siblings.indexOf(current) + 1;
                    selector += ':nth-of-type(' + index + ')';
                }
                path.unshift(selector);
                current = current.parentElement;
            }
            uniqueSelector = path.join(' > ');
        }

        results.push({
            tag: el.tagName.toLowerCase(),
            selector: uniqueSelector,
            text: text,
            href: el.href || el.getAttribute('href') || null,
            type: el.type || null,
            name: el.name || null,
            ariaLabel: el.getAttribute('aria-label') || null,
            role: el.getAttribute('role') || null,
            isVisible: isVisible,
            boundingBox: boundingBox,
            parentSection: parentSection,
            inputType: el.type || null,
            checked: el.checked || false,
            disabled: el.disabled || false
        });
    }

    return results;
}
"""


def _classify_element(element_data: dict[str, Any]) -> str:
    """Classify an element into a type category."""
    tag = element_data.get("tag", "").lower()
    role = element_data.get("role", "")
    input_type = element_data.get("inputType", "")
    href = element_data.get("href")

    # Check by role first
    if role:
        role_mapping = {
            "button": "clickable",
            "link": "link",
            "tab": "tab",
            "menuitem": "menu_item",
            "checkbox": "checkbox",
            "radio": "radio",
            "switch": "toggle",
            "combobox": "select",
            "listbox": "select",
        }
        if role in role_mapping:
            return role_mapping[role]

    # Check by tag
    if tag == "a" and href:
        return "link"
    if tag == "button":
        return "clickable"
    if tag == "select":
        return "select"
    if tag == "textarea":
        return "input"
    if tag == "input":
        input_type_mapping = {
            "checkbox": "checkbox",
            "radio": "radio",
            "submit": "clickable",
            "button": "clickable",
            "text": "input",
            "password": "input",
            "email": "input",
            "number": "input",
            "tel": "input",
            "url": "input",
            "search": "input",
            "date": "input",
            "time": "input",
            "datetime-local": "input",
            "file": "input",
            "hidden": "input",
        }
        return input_type_mapping.get(input_type, "input")

    # Fallback for interactive elements
    if tag in ["summary", "details"]:
        return "toggle"
    if tag == "label":
        return "label"

    return "clickable"


def _generate_element_id(page_id: str, selector: str, index: int) -> str:
    """Generate a unique element ID."""
    content = f"{page_id}:{selector}:{index}"
    hash_val = hashlib.md5(content.encode()).hexdigest()[:8]
    return f"elem_{hash_val}"


async def extract_elements(page: Page, page_id: str) -> list[ElementNode]:
    """Extract all interactive elements from a page.

    Args:
        page: Playwright page object
        page_id: ID of the page these elements belong to

    Returns:
        List of ElementNode objects
    """
    try:
        raw_elements = await page.evaluate(EXTRACT_ELEMENTS_JS, INTERACTIVE_SELECTOR)
    except Exception:
        # If JavaScript evaluation fails, return empty list
        return []

    elements: list[ElementNode] = []
    for i, elem_data in enumerate(raw_elements):
        element_type = _classify_element(elem_data)

        bounding_box = None
        if elem_data.get("boundingBox"):
            bb = elem_data["boundingBox"]
            bounding_box = BoundingBox(
                x=bb.get("x", 0),
                y=bb.get("y", 0),
                width=bb.get("width", 0),
                height=bb.get("height", 0),
            )

        element = ElementNode(
            id=_generate_element_id(page_id, elem_data.get("selector", ""), i),
            page_id=page_id,
            selector=elem_data.get("selector", ""),
            tag=elem_data.get("tag", ""),
            element_type=element_type,
            text=elem_data.get("text", ""),
            aria_label=elem_data.get("ariaLabel"),
            role=elem_data.get("role"),
            href=elem_data.get("href"),
            is_visible=elem_data.get("isVisible", True),
            bounding_box=bounding_box,
            parent_section=elem_data.get("parentSection"),
        )
        elements.append(element)

    return elements


async def detect_page_type(page: Page) -> tuple[str, bool, bool]:
    """Detect the type of page and presence of forms/tables.

    Returns:
        Tuple of (page_type, has_form, has_table)
    """
    detection_js = """
    () => {
        const hasForm = document.querySelectorAll('form').length > 0;
        const hasTable = document.querySelectorAll('table').length > 0;
        const hasNav = document.querySelectorAll('nav').length > 0;
        const hasArticle = document.querySelectorAll('article').length > 0;
        const hasAside = document.querySelectorAll('aside').length > 0;
        const inputCount = document.querySelectorAll('input, textarea, select').length;
        const linkCount = document.querySelectorAll('a[href]').length;

        let pageType = 'page';

        // Detect dashboard-like pages
        if (hasAside && (hasTable || document.querySelectorAll('[class*="card"], [class*="widget"]').length > 2)) {
            pageType = 'dashboard';
        }
        // Detect form pages
        else if (hasForm && inputCount > 3) {
            pageType = 'form';
        }
        // Detect list/table pages
        else if (hasTable || document.querySelectorAll('[class*="list"], ul, ol').length > 2) {
            pageType = 'list';
        }
        // Detect article/content pages
        else if (hasArticle || document.querySelectorAll('article, [class*="content"], [class*="post"]').length > 0) {
            pageType = 'article';
        }
        // Detect navigation-heavy pages (like homepages)
        else if (hasNav && linkCount > 10) {
            pageType = 'navigation';
        }

        return { pageType, hasForm, hasTable };
    }
    """

    try:
        result = await page.evaluate(detection_js)
        return (
            result.get("pageType", "page"),
            result.get("hasForm", False),
            result.get("hasTable", False),
        )
    except Exception:
        return ("page", False, False)
