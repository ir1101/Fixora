"""Checks that the code keeps to the frozen design (chapter 6; NFR5, NFR7, NFR8; risk R2)."""
import ast
import importlib.util
import re
import sqlite3
from pathlib import Path

import pytest

from rsms.data_access import status_log_dao
from rsms.data_access.db import get_db
from rsms.services import job_service

from .conftest import job_form, make_job, staff_id

PACKAGE = Path(__file__).resolve().parent.parent / "rsms"
REPO = PACKAGE.parent.parent


def imports_of(path):
    """Return every module name a Python file imports, with relative imports made absolute."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    package = ".".join(path.relative_to(PACKAGE.parent).with_suffix("").parts[:-1])
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = package.split(".")
            base = base[:len(base) - node.level + 1] if node.level else []
            module = ".".join(base + ([node.module] if node.module else []))
            names.add(module)
            names.update(f"{module}.{a.name}" for a in node.names)
    return names


def layer_files(layer):
    return sorted((PACKAGE / layer).glob("*.py"))


def test_design_review_name_check_passes():
    """Risk R2, finding D1: the names match across the dictionary, diagrams and both schemas."""
    spec = importlib.util.spec_from_file_location("check_names", REPO / "tools" / "check_names.py")
    check_names = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check_names)
    assert check_names.main() == 0


@pytest.mark.parametrize("path", layer_files("routes"), ids=lambda p: p.name)
def test_acn7_1_routes_do_not_import_data_access(path):
    assert not any(m.startswith("rsms.data_access") for m in imports_of(path))


@pytest.mark.parametrize("path", layer_files("data_access"), ids=lambda p: p.name)
def test_acn7_1_data_access_does_not_import_upper_layers(path):
    assert not any(m.startswith(("rsms.services", "rsms.routes")) for m in imports_of(path))


@pytest.mark.parametrize("path", layer_files("services"), ids=lambda p: p.name)
def test_acn7_1_services_do_not_import_routes(path):
    assert not any(m.startswith("rsms.routes") for m in imports_of(path))


def test_acn7_1_only_data_access_runs_sql():
    sql = re.compile(r"\.(execute|executemany|executescript)\(|\b(SELECT|INSERT|UPDATE|DELETE)\b ")
    offenders = [str(p.relative_to(PACKAGE)) for p in PACKAGE.rglob("*.py")
                 if p.parent.name != "data_access" and sql.search(p.read_text(encoding="utf-8"))]
    assert offenders == []


@pytest.mark.usefixtures("ctx")
def test_acn8_1_only_name_phone_and_email_are_kept_about_a_customer():
    columns = {r[1] for r in get_db().execute("PRAGMA table_info(Customer)")}
    assert columns == {"customer_id", "name", "phone", "email", "created_at", "erased_at"}
    for table in ("Customer", "Device", "JobCard"):
        names = " ".join(r[1] for r in get_db().execute(f"PRAGMA table_info({table})"))
        assert not re.search(r"unlock|password|passcode|pin\b|pattern", names)


@pytest.mark.usefixtures("ctx")
def test_acn5_1_a_save_that_fails_part_way_stores_nothing(monkeypatch):
    def broken(*args):
        raise RuntimeError("disk full")
    monkeypatch.setattr(job_service.status_log_dao, "insert", broken)
    with pytest.raises(RuntimeError):
        make_job()
    for table in ("Customer", "Device", "JobCard", "StatusLog"):
        assert get_db().execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0


@pytest.mark.usefixtures("ctx")
def test_acn5_2_status_history_cannot_be_changed_or_deleted():
    job = make_job()
    db = get_db()
    for statement in ("UPDATE StatusLog SET note = 'x'", "DELETE FROM StatusLog"):
        with pytest.raises(sqlite3.IntegrityError, match="Status history"):
            db.execute(statement)
    assert len(status_log_dao.list_for_job(job["job_id"])) == 1


def test_acn5_2_no_code_deletes_a_job_or_its_history():
    code = " ".join(p.read_text(encoding="utf-8") for p in PACKAGE.rglob("*.py"))
    assert not re.search(r"DELETE\s+FROM\s+(JobCard|StatusLog)", code, re.IGNORECASE)


@pytest.mark.usefixtures("ctx")
def test_schema_refuses_what_the_services_refuse():
    """Defence in depth (section 6.5.3): the database itself refuses bad values."""
    db = get_db()
    desk = staff_id("Front desk")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO Customer (name, phone, created_at)"
                   " VALUES ('A', '12345', '2026-12-09 10:00:00')")
    job = make_job()
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE JobCard SET status = 'Closed' WHERE job_id = ?", (job["job_id"],))
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE JobCard SET promised_date = '31/12/2026' WHERE job_id = ?",
                   (job["job_id"],))
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO StatusLog (job_id, to_status, changed_by, changed_at)"
                   " VALUES (?, 'Lost', ?, '2026-12-09 10:00:00')", (job["job_id"], desk))
    assert job_form()["promised_date"] > "2026-12-09"
