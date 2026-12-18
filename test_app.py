from fastapi.testclient import TestClient
import pytest
import database
from main import app


@pytest.fixture(autouse=True)
def setup_test_db(tmp_path):
    database.DB_NAME = str(tmp_path / "test_expenses.db")
    database.init_db()
    yield


client = TestClient(app)


def test_create_and_list_expense():
    res = client.post(
        "/expenses",
        json={"title": "Laptop Stand", "category": "Office", "amount": 1200.0},
    )
    assert res.status_code == 201
    assert res.json()["title"] == "Laptop Stand"

    list_res = client.get("/expenses")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1


def test_csv_automation_validation():
    csv_data = (
        "title,category,amount\n"
        "Coffee,Food,150\n"
        "Coffee,Food,150\n"
        "InvalidItem,Food,-50\n"
        "Book,Study,450\n"
    )
    res = client.post(
        "/expenses/upload-csv",
        files={"file": ("sample.csv", csv_data, "text/csv")},
    )
    assert res.status_code == 200
    assert res.json() == {"inserted_records": 2, "skipped_invalid_or_duplicate": 2}

