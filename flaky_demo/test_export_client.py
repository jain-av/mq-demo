ROWS = [
    {"id": 1, "region": "us-east", "revenue": 1200},
    {"id": 2, "region": "eu-west", "revenue": 950},
]


def test_export_sends_every_row(export_client, upstream):
    sent = export_client.export("q3-revenue.csv", ROWS)
    assert sent > 0
    ((name, body),) = upstream.received
    assert name == "q3-revenue.csv"
    assert body.decode().count("\n") == len(ROWS) - 1


def test_exports_reuse_one_connection(export_client, upstream):
    export_client.export("a.csv", ROWS)
    export_client.export("b.csv", ROWS)
    assert upstream.connections == 1


def test_an_empty_export_sends_an_empty_body(export_client, upstream):
    assert export_client.export("empty.csv", []) == 0
