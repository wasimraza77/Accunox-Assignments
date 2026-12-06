
import json
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlparse
def fetch_records(url, list_key=None):
    if urlparse(url).scheme not in ('http', 'https'):
        raise ValueError('API URL must use HTTP or HTTPS')
    with urlopen(url, timeout=15) as response:
        records = json.load(response)
    if list_key is not None:
        if not isinstance(records, dict) or list_key not in records:
            raise ValueError(f'API response must contain {list_key}')
        records = records[list_key]
    if not isinstance(records, list) or not all(isinstance(r, dict) for r in records):
        raise ValueError('API must return a JSON array of objects')
    return records
def output_path(value):
    path = Path(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
def required_text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{key} must be nonempty text')
    return value.strip()
