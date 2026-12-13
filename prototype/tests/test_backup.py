"""ACN3.1 (NFR3): the owner makes a backup in one step, and a backup restores to a working system.

The backup command is run as the owner would run it at closing time. The copy is then put in
place of a new, empty shop's database, and the restored app must show the same jobs and
accept a log in.
"""
import json
import os
import shutil

from rsms import create_app
from rsms.data_access import job_card_dao

from .conftest import PASSWORD, make_job, staff_id


def run_backup(app, folder):
    result = app.test_cli_runner().invoke(args=["backup", "--to", str(folder)])
    assert result.exit_code == 0, result.output
    return result.output


def test_acn3_1_backup_makes_dated_copies_of_database_and_settings(app, tmp_path):
    with app.app_context():
        make_job()
    with open(app.config["SETTINGS_FILE"], "w", encoding="utf-8") as f:
        json.dump({"shop_name": "Sai Mobile Care"}, f)
    output = run_backup(app, tmp_path / "usb")
    files = sorted(os.listdir(tmp_path / "usb"))
    # the fixed clock in conftest is 9 December 2026, 10:30
    assert files == ["rsms-2026-12-09-103000.sqlite", "settings-2026-12-09-103000.json"]
    assert "Backup saved" in output


def test_acn3_1_backup_restores_to_a_working_system(app, tmp_path):
    with app.app_context():
        first = make_job()
        second = make_job(phone="9123456780", name="Ravi Kumar")
        tech = staff_id("Technician")
    run_backup(app, tmp_path / "usb")
    backup = next((tmp_path / "usb").glob("rsms-*.sqlite"))

    # a new install whose database is replaced by the backup, as the README describes
    restored_db = tmp_path / "restored" / "rsms.sqlite"
    restored_db.parent.mkdir()
    shutil.copy(backup, restored_db)
    restored = create_app({"TESTING": True, "DATABASE": str(restored_db),
                           "SETTINGS_FILE": str(tmp_path / "restored" / "settings.json"),
                           "SECRET_KEY": "test", "PASSWORD_HASH_METHOD": "pbkdf2:sha256:1000"})
    with restored.app_context():
        numbers = {j["job_number"] for j in job_card_dao.search(limit=10)}
        assert numbers == {first["job_number"], second["job_number"]}
        assert staff_id("Technician") == tech

    c = restored.test_client()
    c.get("/login")
    with c.session_transaction() as s:
        token = s["csrf_token"]
    resp = c.post("/login", data={"username": "frontdesk", "password": PASSWORD,
                                  "csrf_token": token})
    assert resp.status_code == 302
    assert first["job_number"] in c.get("/").get_data(as_text=True)


def test_acn3_1_backup_default_folder_is_inside_instance(app, tmp_path, monkeypatch):
    monkeypatch.setattr(app, "instance_path", str(tmp_path / "instance"))
    result = app.test_cli_runner().invoke(args=["backup"])
    assert result.exit_code == 0, result.output
    assert len(os.listdir(tmp_path / "instance" / "backups")) == 1
