import json
from typing import Any, Dict

import requests


DEFAULT_HEADERS = {
    "User-Agent": "ChildPovertySignalHub/1.0 (+https://github.com/your-org/child-poverty-signal-hub)",
    "Accept": "application/json,text/html;q=0.9,*/*;q=0.8",
}


def get_json(url: str, params: Dict[str, Any] | None = None, timeout: int = 20) -> Dict[str, Any]:
    response = requests.get(url, params=params, headers=DEFAULT_HEADERS, timeout=timeout)
    response.raise_for_status()
    return response.json()


def get_text(url: str, timeout: int = 20) -> str:
    response = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    response.raise_for_status()
    return response.text


def safe_json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True)
