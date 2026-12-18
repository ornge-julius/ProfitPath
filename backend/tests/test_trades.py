from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import trades

# Made-up ids. The tests use a fake Supabase client, so never put real ids here.
ACCOUNT_ID = "11111111-1111-1111-1111-111111111111"
AUTH_USER_ID = "22222222-2222-2222-2222-222222222222"  # Supabase auth id from the token
USER_ID = "33333333-3333-3333-3333-333333333333"  # users.id, what trades.user_id references
AUTH_HEADER = {"Authorization": "Bearer good-token"}


class FakeSupabase:
    """Records what the endpoint does instead of calling Supabase."""

    def __init__(self, valid_token="good-token", insert_error=None):
        self.valid_token = valid_token
        self.insert_error = insert_error
        # Rows the accounts lookup returns. Set to [] to simulate a missing or foreign account.
        self.account_rows = [{"user_id": USER_ID}]
        self.postgrest_token = None
        self.inserted_rows = None
        self.current_table = None
        self.account_filters = {}
        self.auth = SimpleNamespace(get_user=self.get_user)
        self.postgrest = SimpleNamespace(auth=self.set_postgrest_token)

    def get_user(self, token):
        if token != self.valid_token:
            raise Exception("invalid JWT")
        return SimpleNamespace(user=SimpleNamespace(id=AUTH_USER_ID))

    def set_postgrest_token(self, token):
        self.postgrest_token = token

    def table(self, name):
        assert name in ("accounts", "trades")
        self.current_table = name
        return self

    def select(self, columns):
        return self

    def eq(self, column, value):
        self.account_filters[column] = value
        return self

    def limit(self, count):
        return self

    def insert(self, rows):
        self.inserted_rows = rows
        return self

    def execute(self):
        if self.current_table == "accounts":
            return SimpleNamespace(data=self.account_rows)
        if self.insert_error:
            raise Exception(self.insert_error)
        data = []
        for index, _row in enumerate(self.inserted_rows):
            data.append({"id": index + 1})
        return SimpleNamespace(data=data)


@pytest.fixture
def fake_supabase(monkeypatch):
    # Keep a DEFAULT_ACCOUNT_ID from the developer's shell out of the tests
    monkeypatch.delenv("DEFAULT_ACCOUNT_ID", raising=False)
    fake = FakeSupabase()
    monkeypatch.setattr(trades, "get_supabase_client", lambda: fake)
    return fake


@pytest.fixture
def client():
    return TestClient(trades.app)


def make_trade(**overrides):
    trade = {
        "symbol": "SPY",
        "position_type": 2,
        "entry_price": 1.62,
        "exit_price": 1.85,
        "quantity": 2,
        "entry_date": "2025-09-16T00:00:00",
        "exit_date": "2025-09-16T00:00:00",
    }
    trade.update(overrides)
    return trade


def make_body(trades_list=None):
    if trades_list is None:
        trades_list = [make_trade()]
    return {"account_id": ACCOUNT_ID, "trades": trades_list}


def test_missing_auth_header_returns_401(client, fake_supabase):
    response = client.post("/api/trades", json=make_body())
    assert response.status_code == 401
    assert fake_supabase.inserted_rows is None


def test_invalid_token_returns_401(client, fake_supabase):
    response = client.post("/api/trades", json=make_body(), headers={"Authorization": "Bearer bad"})
    assert response.status_code == 401
    assert fake_supabase.inserted_rows is None


def test_unknown_field_returns_422(client, fake_supabase):
    body = make_body([make_trade(entryPrice=1.0)])
    response = client.post("/api/trades", json=body, headers=AUTH_HEADER)
    assert response.status_code == 422
    assert fake_supabase.inserted_rows is None


def test_non_json_body_returns_422(client, fake_supabase):
    headers = {"Content-Type": "text/csv", **AUTH_HEADER}
    response = client.post("/api/trades", content="symbol,quantity\nSPY,1", headers=headers)
    assert response.status_code == 422
    assert fake_supabase.inserted_rows is None


def test_empty_trades_list_returns_422(client, fake_supabase):
    response = client.post("/api/trades", json=make_body([]), headers=AUTH_HEADER)
    assert response.status_code == 422


def test_profit_is_computed_when_missing(client, fake_supabase):
    response = client.post("/api/trades", json=make_body(), headers=AUTH_HEADER)
    assert response.status_code == 201
    # (1.85 * 100 - 1.62 * 100) * 2 = 46
    assert fake_supabase.inserted_rows[0]["profit"] == pytest.approx(46.0)


def test_profit_is_kept_when_sent(client, fake_supabase):
    body = make_body([make_trade(profit=22.91)])
    response = client.post("/api/trades", json=body, headers=AUTH_HEADER)
    assert response.status_code == 201
    assert fake_supabase.inserted_rows[0]["profit"] == 22.91


def test_open_trade_without_exit_has_no_profit(client, fake_supabase):
    body = make_body([make_trade(exit_price=None, exit_date=None)])
    response = client.post("/api/trades", json=body, headers=AUTH_HEADER)
    assert response.status_code == 201
    assert fake_supabase.inserted_rows[0]["profit"] is None


def test_rows_get_ownership_from_server_and_insert_as_user(client, fake_supabase):
    body = make_body([make_trade(), make_trade(symbol="QQQ")])
    response = client.post("/api/trades", json=body, headers=AUTH_HEADER)

    assert response.status_code == 201
    assert response.json() == {"inserted": 2, "ids": [1, 2]}
    assert fake_supabase.postgrest_token == "good-token"
    # The account lookup is scoped to the caller's auth id
    assert fake_supabase.account_filters == {"id": ACCOUNT_ID, "auth_user_id": AUTH_USER_ID}
    for row in fake_supabase.inserted_rows:
        # users.id from the account, not the auth id from the token
        assert row["user_id"] == USER_ID
        assert row["account_id"] == ACCOUNT_ID
        assert row["source"] == "API"


def test_user_id_in_payload_is_rejected(client, fake_supabase):
    body = make_body([make_trade(user_id="someone-else")])
    response = client.post("/api/trades", json=body, headers=AUTH_HEADER)
    assert response.status_code == 422


def test_supabase_error_returns_400(client, fake_supabase):
    fake_supabase.insert_error = "new row violates row-level security policy"
    response = client.post("/api/trades", json=make_body(), headers=AUTH_HEADER)
    assert response.status_code == 400
    assert "row-level security" in response.json()["detail"]


def test_zero_position_type_is_rejected(client, fake_supabase):
    # The app only understands 1 (call) and 2 (put), so 0 must not reach the database.
    body = make_body([make_trade(position_type=0)])
    response = client.post("/api/trades", json=body, headers=AUTH_HEADER)
    assert response.status_code == 422


def test_account_not_found_or_not_owned_returns_404(client, fake_supabase):
    fake_supabase.account_rows = []
    response = client.post("/api/trades", json=make_body(), headers=AUTH_HEADER)
    assert response.status_code == 404
    assert fake_supabase.inserted_rows is None


DEFAULT_ACCOUNT_ID = "44444444-4444-4444-4444-444444444444"


def test_missing_account_id_uses_default_from_env(client, fake_supabase, monkeypatch):
    monkeypatch.setenv("DEFAULT_ACCOUNT_ID", DEFAULT_ACCOUNT_ID)
    response = client.post("/api/trades", json={"trades": [make_trade()]}, headers=AUTH_HEADER)

    assert response.status_code == 201
    assert fake_supabase.account_filters["id"] == DEFAULT_ACCOUNT_ID
    assert fake_supabase.inserted_rows[0]["account_id"] == DEFAULT_ACCOUNT_ID
    assert fake_supabase.inserted_rows[0]["user_id"] == USER_ID


def test_account_id_in_body_overrides_default(client, fake_supabase, monkeypatch):
    monkeypatch.setenv("DEFAULT_ACCOUNT_ID", DEFAULT_ACCOUNT_ID)
    response = client.post("/api/trades", json=make_body(), headers=AUTH_HEADER)

    assert response.status_code == 201
    assert fake_supabase.inserted_rows[0]["account_id"] == ACCOUNT_ID


def test_missing_account_id_without_default_returns_400(client, fake_supabase):
    response = client.post("/api/trades", json={"trades": [make_trade()]}, headers=AUTH_HEADER)

    assert response.status_code == 400
    assert fake_supabase.inserted_rows is None


def test_invalid_default_account_id_returns_500(client, fake_supabase, monkeypatch):
    monkeypatch.setenv("DEFAULT_ACCOUNT_ID", "not-a-uuid")
    response = client.post("/api/trades", json={"trades": [make_trade()]}, headers=AUTH_HEADER)

    assert response.status_code == 500
    assert fake_supabase.inserted_rows is None
