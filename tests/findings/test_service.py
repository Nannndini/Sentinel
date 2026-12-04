"""Unit tests for FindingService using in-memory SQLite."""

import logging
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from backend.app.findings.service import (
    FindingFilters,
    FindingNotFoundError,
    FindingService,
    FindingServiceError,
)
from backend.app.models.base import Base
from backend.app.models.finding import Finding, FindingSource, FindingStatus, Severity
from backend.app.models.secret import Secret, SecretType
from backend.app.repositories.finding_repository import FindingRepository


@pytest.fixture
def session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        yield db
    engine.dispose()


def add_finding(session: Session, **overrides: object) -> Finding:
    secret = Secret(secret_type=SecretType.API_KEY, fingerprint=uuid4().hex)
    session.add(secret)
    session.flush()
    values: dict[str, object] = {
        "secret_id": secret.id,
        "source": FindingSource.GIT,
        "repository": "org/repo",
        "confidence": 0.9,
        "risk_score": 55.0,
        "severity": Severity.HIGH,
        "status": FindingStatus.DISCOVERED,
    }
    values.update(overrides)
    finding = Finding(**values)
    session.add(finding)
    session.commit()
    return finding


def test_list_findings_empty(session: Session) -> None:
    page = FindingService(session).list_findings()

    assert page.items == []
    assert page.total == 0
    assert (page.limit, page.offset) == (50, 0)


def test_list_findings_with_filters(session: Session) -> None:
    add_finding(session, severity=Severity.HIGH)
    add_finding(session, severity=Severity.LOW)

    page = FindingService(session).list_findings(FindingFilters(severity=Severity.LOW))

    assert page.total == 1
    assert page.items[0].severity == Severity.LOW


def test_list_findings_pagination(session: Session) -> None:
    for _ in range(3):
        add_finding(session)

    page = FindingService(session).list_findings(limit=2, offset=1)

    assert page.total == 3
    assert len(page.items) == 2
    assert (page.limit, page.offset) == (2, 1)


def test_get_finding(session: Session) -> None:
    finding = add_finding(session)

    assert FindingService(session).get_finding(finding.id).id == finding.id


def test_get_finding_not_found(session: Session) -> None:
    with pytest.raises(FindingNotFoundError):
        FindingService(session).get_finding(uuid4())


@pytest.mark.parametrize("method", ["list_filtered", "get_by_id"])
def test_database_errors_are_controlled(session, monkeypatch, caplog, method) -> None:
    caplog.set_level(logging.DEBUG, logger="backend.app.findings.service")

    def fail(*args, **kwargs):
        raise OperationalError("SELECT", {}, Exception("password=hunter2"))

    monkeypatch.setattr(FindingRepository, method, fail)
    service = FindingService(session)

    with pytest.raises(FindingServiceError) as exc_info:
        if method == "list_filtered":
            service.list_findings()
        else:
            service.get_finding(uuid4())

    assert str(exc_info.value) == "findings are unavailable"
    assert exc_info.value.__cause__ is None
    assert "hunter2" not in caplog.text


def test_get_summary_empty(session: Session) -> None:
    summary = FindingService(session).get_summary()

    assert summary.total == 0
    assert all(count == 0 for count in summary.by_severity.values())
    assert all(count == 0 for count in summary.by_status.values())
    assert summary.by_target == []


def test_get_summary_aggregates_and_filters_by_target(session: Session) -> None:
    add_finding(session, target_id="target-a", severity=Severity.HIGH)
    add_finding(
        session,
        target_id="target-a",
        severity=Severity.LOW,
        status=FindingStatus.CONFIRMED,
    )
    add_finding(session, target_id="target-b", severity=Severity.CRITICAL)

    service = FindingService(session)
    all_summary = service.get_summary()
    target_summary = service.get_summary("target-a")

    assert all_summary.total == 3
    assert all_summary.by_severity == {
        Severity.LOW: 1,
        Severity.MEDIUM: 0,
        Severity.HIGH: 1,
        Severity.CRITICAL: 1,
    }
    assert all_summary.by_status[FindingStatus.DISCOVERED] == 2
    assert all_summary.by_status[FindingStatus.CONFIRMED] == 1
    assert dict(all_summary.by_target) == {"target-a": 2, "target-b": 1}

    assert target_summary.total == 2
    assert target_summary.by_severity[Severity.HIGH] == 1
    assert target_summary.by_severity[Severity.LOW] == 1
    assert target_summary.by_severity[Severity.CRITICAL] == 0
    assert target_summary.by_status[FindingStatus.DISCOVERED] == 1
    assert target_summary.by_status[FindingStatus.CONFIRMED] == 1
    assert target_summary.by_target == [("target-a", 2)]


def test_summary_database_errors_are_controlled(session, monkeypatch, caplog) -> None:
    caplog.set_level(logging.DEBUG, logger="backend.app.findings.service")

    def fail(*args, **kwargs):
        raise OperationalError("SELECT", {}, Exception("password=hunter2"))

    monkeypatch.setattr(FindingRepository, "summary", fail)

    with pytest.raises(FindingServiceError) as exc_info:
        FindingService(session).get_summary()

    assert str(exc_info.value) == "findings are unavailable"
    assert exc_info.value.__cause__ is None
    assert "hunter2" not in caplog.text
