from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base
from models import Knowledge
from search import search_knowledge


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_search_finds_case_insensitive_partial_matches():
    db = make_session()
    try:
        db.add_all([
            Knowledge(source="slack", author="A", channel="eng",
                      content="Deployment checklist updated", timestamp="2026-01-01"),
            Knowledge(source="teams", author="B", channel="ops",
                      content="Quarterly planning notes", timestamp="2026-01-02"),
        ])
        db.commit()
        results = search_knowledge(db, "DEPLOY")
        assert len(results) == 1
        assert results[0].source == "slack"
    finally:
        db.close()


def test_search_returns_empty_list_when_no_match():
    db = make_session()
    try:
        db.add(Knowledge(source="slack", content="Release notes", timestamp="2026-01-01"))
        db.commit()
        assert search_knowledge(db, "nonexistent") == []
    finally:
        db.close()
