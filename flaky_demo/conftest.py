import pytest

from export_client import ExportClient, StubUpstream
from flake_switch import armed
from search_index import SearchIndex
from session_cache import SessionCache, SteppingClock

# Flakes fire only on the queue's draft PR, and only on its first attempt (see
# flake_switch). Failing on the author's own PR too would block it from ever
# being queued, since this check is required -- and a PR made green to get past
# that is then merged on its own result, so the queue never sees a failure to
# investigate.
_SLOW_REFRESH_SECONDS = 30.0


@pytest.fixture
def index() -> SearchIndex:
    return SearchIndex(refresh_interval=0.0)


@pytest.fixture
def lagging_index() -> SearchIndex:
    """An index whose refresh runs behind the writer, as it does in staging."""
    return SearchIndex(
        refresh_interval=_SLOW_REFRESH_SECONDS if armed("refresh") else 0.0
    )


# The upstream drops one idle connection per run, not one per test.
_drop_pending = [armed("export")]


@pytest.fixture
def upstream() -> StubUpstream:
    """The export service, which drops idle keep-alive connections."""
    drop, _drop_pending[0] = _drop_pending[0], False
    return StubUpstream(drop_first_connection=drop)


@pytest.fixture
def export_client(upstream: StubUpstream) -> ExportClient:
    return ExportClient(upstream)


@pytest.fixture
def clock() -> SteppingClock:
    """Wall clock; on a shared runner NTP can step it mid-test."""
    return SteppingClock(step_backwards_after=1 if armed("session") else None)


@pytest.fixture
def sessions(clock: SteppingClock) -> SessionCache:
    return SessionCache(ttl_seconds=900, clock=clock)
