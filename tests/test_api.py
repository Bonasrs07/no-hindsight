"""The answers of the demo, on Cloudflare (with a small stand-in) and on your computer."""

import asyncio
import json
import sys
import threading
import types
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

import api
from serve import make_server

QUESTION = {"kind": "stormy", "number": "3", "rule": "follow", "cost": "0.1"}
QUERY = "kind=stormy&number=3&rule=follow&cost=0.1"


def test_an_answer_has_three_stories_of_the_same_days():
    data = api.simulate(QUESTION)
    assert len(data["prices"]) == 500
    for name in ("rule", "hold", "hindsight"):
        assert len(data[name]["worth"]) == 500
    assert data["hold"]["trades"] == [(1, "buy")]


@pytest.mark.parametrize(
    "wrong",
    [{"kind": "real"}, {"rule": "hold"}, {"cost": "-1"}, {"number": "0"}, {"number": "51"},
     {"number": "1e9"}, {"number": "²"}, {"number": "9" * 9999}, {"number": ""}],
)  # fmt: skip
def test_only_the_offered_choices_are_accepted(wrong):
    with pytest.raises(ValueError):
        api.simulate(QUESTION | wrong)


@pytest.fixture
def ask_cloudflare(monkeypatch):
    class Response:
        def __init__(self, body, status, headers):
            self.data, self.status, self.headers = json.loads(body), status, headers

    fake = types.SimpleNamespace(Response=Response, WorkerEntrypoint=object)
    monkeypatch.setitem(sys.modules, "workers", fake)  # only exists inside Cloudflare
    monkeypatch.delitem(sys.modules, "entry", raising=False)
    import entry

    return lambda path: asyncio.run(
        entry.Default().fetch(types.SimpleNamespace(url=f"https://demo.test{path}"))
    )


def test_cloudflare_and_your_computer_give_the_same_answer(ask_cloudflare):
    server = make_server(0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    home = f"http://127.0.0.1:{server.server_port}"
    try:
        there = ask_cloudflare(f"/api/simulate?{QUERY}")
        with urlopen(f"{home}/api/simulate?{QUERY}") as here:
            assert there.status == here.status == 200
            assert there.data == json.load(here)
        with pytest.raises(HTTPError, match="400"):
            urlopen(f"{home}/api/simulate?kind=real")
    finally:
        server.shutdown()
        server.server_close()


def test_cloudflare_refuses_what_it_does_not_know(ask_cloudflare):
    assert ask_cloudflare("/api/simulate?kind=real").status == 400
    assert ask_cloudflare("/api/other").status == 404
