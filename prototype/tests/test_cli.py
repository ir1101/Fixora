"""The shop PC commands: sample data for a demonstration and setting a password (FR1)."""
from rsms.data_access import job_card_dao, staff_dao
from rsms.services import auth_service


def run(app, args, input=None):
    return app.test_cli_runner().invoke(args=args, input=input)


def test_seed_demo_adds_four_jobs_in_different_statuses(app):
    result = run(app, ["seed-demo"])
    assert result.exit_code == 0 and "Added 4 sample jobs, 5 parts" in result.output
    with app.app_context():
        jobs = job_card_dao.search(limit=10)
        assert sorted(j["status"] for j in jobs) == ["Awaiting parts", "In repair",
                                                     "Ready for pickup", "Received"]


def test_set_password_lets_the_owner_log_in_with_it(app):
    result = run(app, ["set-password", "owner"], input="shop-owner-2027\nshop-owner-2027\n")
    assert result.exit_code == 0 and "Password set for" in result.output
    with app.app_context():
        assert auth_service.authenticate("owner", "shop-owner-2027") is not None
        assert "shop-owner-2027" not in staff_dao.get_by_username("owner")["password_hash"]


def test_set_password_refuses_an_unknown_username_and_a_short_password(app):
    assert run(app, ["set-password", "nobody"]).exit_code != 0
    result = run(app, ["set-password", "owner"], input="short\nshort\n")
    assert result.exit_code != 0 and "8 to 128 characters" in result.output


def test_seed_demo_jobs_have_quotes_and_one_is_ready_to_bill(app):
    from rsms.services import billing_service, parts_service, quote_service
    assert run(app, ["seed-demo"]).exit_code == 0
    with app.app_context():
        jobs = {j["status"]: j for j in job_card_dao.search(limit=10)}
        assert quote_service.get_live_quote(jobs["Awaiting parts"]["job_id"])["to_order"]
        assert billing_service.prepare_bill(jobs["Ready for pickup"]["job_id"])["total"] == 247800
        low = [p["part_name"] for p in parts_service.list_parts() if p["is_low"]]
        assert "Charging port, USB-C" in low
