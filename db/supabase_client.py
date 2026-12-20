from supabase import create_client, Client
from dotenv import load_dotenv
import os
import threading

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in .env")

# Route handlers run in a threadpool (sync def), so a single shared
# supabase-py client gets used from many threads at once. That client wraps
# a synchronous httpx session and is not safe for concurrent use — under
# parallel dashboard calls it dropped connections mid-response
# (RemoteDisconnected / IncompleteRead), which the frontend showed as
# "Failed to load dashboard". Give each thread its own client instead.
_local = threading.local()


def _thread_client() -> Client:
    client = getattr(_local, "client", None)
    if client is None:
        client = create_client(SUPABASE_URL, SUPABASE_KEY)
        _local.client = client
    return client


class _ThreadLocalSupabase:
    """Proxy that resolves to the calling thread's own Supabase client."""

    def __getattr__(self, name):
        return getattr(_thread_client(), name)


supabase = _ThreadLocalSupabase()
