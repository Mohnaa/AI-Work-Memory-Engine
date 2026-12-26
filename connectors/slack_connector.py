from connectors.common import load_json_export


def fetch_slack_threads():
    """Load a previously exported Slack JSON file; no live API calls are made."""
    return load_json_export("SLACK_EXPORT_PATH")
