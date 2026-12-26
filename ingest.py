from database import Base, SessionLocal, engine
from models import Knowledge
from connectors.github_connector import fetch_github_prs
from connectors.slack_connector import fetch_slack_threads
from connectors.teams_connector import fetch_teams_messages


def ingest_data() -> int:
    """Import configured JSON exports into the configured database."""
    Base.metadata.create_all(bind=engine)
    records = fetch_teams_messages() + fetch_slack_threads() + fetch_github_prs()

    if not records:
        print("No export records found. Configure export paths in .env.")
        return 0

    with SessionLocal() as db:
        try:
            db.add_all(
                Knowledge(
                    source=item["source"],
                    author=item.get("author"),
                    channel=item.get("channel"),
                    content=item["content"],
                    timestamp=str(item.get("timestamp", "")),
                )
                for item in records
            )
            db.commit()
        except Exception:
            db.rollback()
            raise

    print(f"Ingested {len(records)} records.")
    return len(records)


if __name__ == "__main__":
    ingest_data()
