"""Configuration constants for the web crawler."""

# Interactive element selectors to extract from pages
INTERACTIVE_SELECTORS = [
    "a[href]",
    "button",
    "input",
    "select",
    "textarea",
    "[role='button']",
    "[role='link']",
    "[role='tab']",
    "[role='menuitem']",
    "[role='checkbox']",
    "[role='radio']",
    "[role='switch']",
    "[role='combobox']",
    "[role='listbox']",
    "[role='option']",
    "[onclick]",
    "[tabindex]:not([tabindex='-1'])",
    "label[for]",
    "summary",
    "details",
]

# Combine into a single selector string
INTERACTIVE_SELECTOR = ", ".join(INTERACTIVE_SELECTORS)

# Default crawl settings
DEFAULT_MAX_PAGES = 50
DEFAULT_MAX_DEPTH = 3
DEFAULT_TIMEOUT_MS = 30000
DEFAULT_WAIT_UNTIL = "networkidle"

# Element types for classification
ELEMENT_TYPES = {
    "link": ["a"],
    "input": ["input", "textarea"],
    "select": ["select"],
    "button": ["button"],
    "checkbox": ["input[type='checkbox']"],
    "radio": ["input[type='radio']"],
}
