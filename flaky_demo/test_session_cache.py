SESSION = {"user": "u-17", "scopes": ["reports:read"]}


def test_a_fresh_session_is_served_from_cache(sessions):
    sessions.put("u-17", SESSION)
    assert sessions.get("u-17") == SESSION


def test_an_expired_session_is_evicted(sessions, clock):
    sessions.put("u-17", SESSION)
    clock.advance(901)
    assert sessions.get("u-17") is None


def test_an_unknown_user_has_no_session(sessions):
    assert sessions.get("u-404") is None
