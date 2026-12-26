from connectors.common import load_json_export


def fetch_teams_messages():
    """Load a previously exported Teams JSON file; no live API calls are made."""
    return load_json_export("TEAMS_EXPORT_PATH")
