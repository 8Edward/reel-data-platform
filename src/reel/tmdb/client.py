import logging
import time
from itertools import count

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

log = logging.getLogger(__name__)

BASE = "https://api.themoviedb.org/3"


class TMDBAuthError(Exception):
    """TMDB rejected the API token (HTTP 401 or 403)."""


def make_session(token: str) -> requests.Session:
    """Return a session with the TMDB token header and retries for transient errors."""
    retry = Retry(
        total=5,
        backoff_factor=0.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
    )

    session = requests.Session()
    session.headers.update(
        {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))

    return session


def discover_movies(session, date_from, date_to):
    """Yield movies released between date_from and date_to, walking all result pages."""
    for page in count(1):
        r = session.get(
            f"{BASE}/discover/movie",
            params={
                "primary_release_date.gte": date_from.isoformat(),
                "primary_release_date.lte": date_to.isoformat(),
                "sort_by": "primary_release_date.asc",
                "include_adult": "false",
                "language": "en-US",
                "page": page,
            },
            timeout=(3.05, 30),
        )
        if r.status_code in (401, 403):
            raise TMDBAuthError(
                f"TMDB rejected the token (HTTP {r.status_code}). Check the TMDB_API_TOKEN value."
            )
        r.raise_for_status()
        data = r.json()
        yield from data["results"]
        if page >= min(data["total_pages"], 500):
            if data["total_pages"] > 500:
                log.warning(
                    "TMDB has %s pages for %s..%s; only the first 500 are reachable, the rest is skipped. "
                    "Narrow the date range.",
                    data["total_pages"],
                    date_from,
                    date_to,
                )
            return
        time.sleep(0.1)
