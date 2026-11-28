"""A client that streams report exports to an upstream service.

It reuses one keep-alive connection per client, so a connection the upstream
closed while idle surfaces as a reset on the next write.
"""

import logging

logger = logging.getLogger("export.client")


class StubUpstream:
    def __init__(self, drop_first_connection: bool) -> None:
        self._drop_next = drop_first_connection
        self.received: list[tuple[str, bytes]] = []
        self.connections = 0

    def connect(self) -> "_Connection":
        self.connections += 1
        drop, self._drop_next = self._drop_next, False
        return _Connection(self, closed_by_peer=drop)


class _Connection:
    def __init__(self, upstream: StubUpstream, closed_by_peer: bool) -> None:
        self._upstream = upstream
        self._closed_by_peer = closed_by_peer

    def send(self, name: str, body: bytes) -> int:
        if self._closed_by_peer:
            logger.warning(
                "keep-alive connection to export-upstream:8443 was idle 61.2s "
                "(upstream idle timeout 60s)"
            )
            raise ConnectionResetError(54, "Connection reset by peer")
        self._upstream.received.append((name, body))
        return len(body)


class ExportClient:
    def __init__(self, upstream: StubUpstream) -> None:
        self._upstream = upstream
        self._conn: _Connection | None = None

    def export(self, name: str, rows: list[dict]) -> int:
        body = "\n".join(",".join(str(v) for v in row.values()) for row in rows)
        if self._conn is None:
            self._conn = self._upstream.connect()
        return self._conn.send(name, body.encode())
