from dataclasses import dataclass
from secrets import token_urlsafe
from time import monotonic


@dataclass(frozen=True)
class UserSession:
    access_token: str
    organization: str
    display_name: str
    username: str
    tenant_id: str
    expires_at: float


class EphemeralSessionStore:
    def __init__(self, maximum_sessions: int = 5000):
        self._sessions: dict[str, UserSession] = {}
        self.maximum_sessions = maximum_sessions

    def create(self, session: UserSession) -> str:
        self._prune()
        if len(self._sessions) >= self.maximum_sessions:
            oldest_key = min(self._sessions, key=lambda key: self._sessions[key].expires_at)
            self._sessions.pop(oldest_key, None)
        session_id = token_urlsafe(32)
        self._sessions[session_id] = session
        return session_id

    def get(self, session_id: str | None) -> UserSession | None:
        if not session_id:
            return None
        session = self._sessions.get(session_id)
        if session is None:
            return None
        if session.expires_at <= monotonic():
            self._sessions.pop(session_id, None)
            return None
        return session

    def delete(self, session_id: str | None) -> None:
        if session_id:
            self._sessions.pop(session_id, None)

    def _prune(self) -> None:
        now = monotonic()
        expired = [key for key, session in self._sessions.items() if session.expires_at <= now]
        for key in expired:
            self._sessions.pop(key, None)


sessions = EphemeralSessionStore()
