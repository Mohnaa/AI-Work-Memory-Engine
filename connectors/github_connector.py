from connectors.common import load_json_export


def fetch_github_prs():
    """Load a previously exported GitHub JSON file; no live API calls are made."""
    return load_json_export("GITHUB_EXPORT_PATH")
