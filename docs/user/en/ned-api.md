# Standalone NED API package — local alpha 0.1.0a1

[Nederlands](../nl/ned-api.md) | English

The distribution `ned-api` imports as `ned_api` and does not require Home Assistant. It is an unpublished alpha, not a supported production release. The package requires Python >=3.14.2; the validated development baseline is 3.14.10. For Home Assistant use the separate [Core alpha guide](alpha-test.md), not these standalone commands.

## Install from a reviewed commit

Use a fresh checkout, a dedicated virtual environment and trusted package sources for Python, uv, the build backend and runtime dependencies. The example pins the previously fully validated PR #39 commit [e5525d9](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/commit/e5525d92ae1721326bcac93e269a9c4aa9722e38); its [CI evidence](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/47271036855) does not cover subsequent documentation revisions. For another revision, first verify all applicable checks and substitute its full SHA. Do not install an unrelated `ned-api` from a public index.

```bash
git clone --branch feature/integration-offline-draft \
  https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard.git
cd ha-Nationaal-Energie-Dashboard

git checkout --detach e5525d92ae1721326bcac93e269a9c4aa9722e38
git diff --exit-code HEAD --

uv venv --python 3.14.10 .ned-venv
NED_PYTHON="$PWD/.ned-venv/bin/python"

uv build --wheel --no-sources \
  --out-dir dist/ned-alpha packages/ned-api

uv pip install --python "$NED_PYTHON" \
  "aiohttp==3.14.5" "yarl==1.25.1"

uv pip install --python "$NED_PYTHON" --no-index --no-deps --no-cache \
  dist/ned-alpha/ned_api-0.1.0a1-py3-none-any.whl

uv pip check --python "$NED_PYTHON"
"$NED_PYTHON" -c 'from importlib.metadata import version; import ned_api; assert version("ned-api") == "0.1.0a1"; print(version("ned-api"))'
```

The build may retrieve its pinned build backend (uv_build 0.13.10); dependency preparation may use trusted indexes. Installation of the NED wheel itself has no index fallback. The direct dependency pins match the baseline lock; transitive dependencies in this standalone environment are not fully locked. The import/version check makes no NED requests. The root lock remains authoritative for development CI.

## Supported national datasets

| Enum | Type | Activity |
| --- | --- | --- |
| `NedPowerDataset.SOLAR` | 2 | 1 |
| `NedPowerDataset.WIND_ONSHORE` | 1 | 1 |
| `NedPowerDataset.WIND_OFFSHORE` | 51 | 1 |
| `NedPowerDataset.CONSUMPTION` | 59 | 2 |
| `NedPowerDataset.PRODUCTION` | 27 | 1 |

All use point 0, classification 2 (current), granularity 4 (15 minutes) and query timezone 0 (UTC). Historical dates select current-classification records, not forecasts. Capacity is native kW; divide by 1000 for MW.

## One bounded request (optional owner test)

Save the example as `example.py` outside the production environment. **Do not run it unless a live functional owner test is separately authorized.** It uses a valid personal key through a masked prompt and makes one logical historical solar-day request. No negative probes, automatic application retries or load tests.

```python
"""Read one historical solar day during an authorized owner test."""

import asyncio
from datetime import UTC, datetime, timedelta
from getpass import getpass

from aiohttp import ClientSession

from ned_api import (
    NedApiError,
    NedPowerDataset,
    NedQuarterClient,
    NedRequestBudget,
)


async def main(api_key: str) -> int:
    """Read and display validated power intervals."""
    day = datetime.now(UTC).date() - timedelta(days=2)
    budget = NedRequestBudget()

    try:
        async with ClientSession() as session:
            client = NedQuarterClient(session, budget)
            readings = await client.async_read_day(
                api_key=api_key,
                dataset=NedPowerDataset.SOLAR,
                day=day,
            )
    except NedApiError as error:
        print(f"NED request failed: {error}")
        return 1

    for reading in readings:
        print(
            f"{reading.valid_from.isoformat()} | {reading.capacity_kw / 1000:,.2f} MW"
        )
    print(f"Retrieved {len(readings)} intervals.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(getpass("NED API key: "))))
```

Run only under that authorization:

```bash
"$NED_PYTHON" example.py
```

## Public API and limitations

- `NedQuarterClient(session, budget).async_read_day(api_key, dataset, day)` returns a sorted tuple of immutable `NedPowerReading` objects with `valid_from`, `valid_to` (UTC-aware datetimes) and `capacity_kw` (float). A successful empty collection is possible; missing intervals are not zero-filled. The standalone client does not filter unfinished intervals or enforce coordinator freshness; use only the historical day in this example.
- `NedAuthenticationClient(session, budget).async_validate_api_key(api_key)` returns None on positive evidence for one historical solar query, not all permissions. Calling it separately adds a request; it is unnecessary before the example.
- The caller owns and closes the aiohttp session. Reuse a single `NedRequestBudget()` across clients on one event loop. With a normal session it reserves two slots per logical call against the 120-attempt/300-second local budget. HTTP 429 blocks new requests for at least 300 seconds, honoring longer valid Retry-After; a delay above 24 hours blocks the process budget indefinitely. Do not restart to bypass cooldown.
- `NedApiError` is the base exception: 401 -> `NedAuthenticationError`, 403 -> `NedAccessDeniedError` (ambiguous), 429 or exhausted budget -> `NedRateLimitError`; transport/timeout/invalid response/input have separate exceptions. Never log keys, headers, raw responses or configuration.
- No arbitrary datasets, pagination, CO₂, forecasts, energy aggregation, revision selection or production guarantee. Full contract acceptance BL-003 remains open.

See the [package reference](../../../packages/ned-api/README.md), [contract investigation](../../API_REFERENCE.md) and [review evidence](../../PR39_REVIEW.md). No package publication or new live test is implied by these instructions.

On 9 December 2026 NED additionally confirmed percentage as a fraction in [0, 1], the direct CO₂ formula and zero/null factor, timezone IDs 0/1, half-open validity and 23/24/25-hour days. NED refreshes hourly without guaranteed publication frequency or maximum delay; the local 30-minute cutoff can therefore cause unavailability. Historical values may be corrected. The quota is 200 requests per five minutes for all accounts; the local budget remains 120. The active alpha remains limited to power.
