from app.services.workspace_store import EphemeralWorkspaceStore


def test_workspace_expires_and_is_not_persisted():
    now = [100.0]
    store = EphemeralWorkspaceStore(ttl_seconds=60, maximum_workspaces=2)
    store_module_monotonic = __import__("app.services.workspace_store", fromlist=["monotonic"])
    original_clock = store_module_monotonic.monotonic
    store_module_monotonic.monotonic = lambda: now[0]
    try:
        workspace = store.get("session-one")
        workspace.repositories["repo"] = {"name": "Private repository"}
        assert store.get("session-one").repositories["repo"]["name"] == "Private repository"

        now[0] += 61
        assert store.get("session-one").repositories == {}
    finally:
        store_module_monotonic.monotonic = original_clock
