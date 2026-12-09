# Zelfstandige NED API-library — lokale alpha 0.1.0a1

Nederlands | [English](../en/ned-api.md)

De distributie `ned-api` wordt geïmporteerd als `ned_api` en vereist geen Home Assistant. Dit is een ongepubliceerde alpha, geen ondersteunde productierelease. Het package vereist Python >=3.14.2; de gevalideerde ontwikkelbaseline is 3.14.10. Gebruik voor Home Assistant de afzonderlijke [Core-alpha-handleiding](alpha-test.md), niet deze zelfstandige installatie.

## Installeren vanuit een beoordeelde commit

Gebruik een nieuwe checkout, aparte virtuele omgeving en vertrouwde packagebronnen voor Python, uv, de buildbackend en runtime-dependencies. Het voorbeeld gebruikt de eerder volledig gevalideerde PR #39-commit [e5525d9](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/commit/e5525d92ae1721326bcac93e269a9c4aa9722e38); het [CI-bewijs](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/47271036855) geldt niet voor latere documentatierevisies. Controleer voor een andere revisie eerst alle toepasselijke checks en vervang de volledige SHA. Installeer geen gelijknamig `ned-api` van een publieke index.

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

De build mag de gepinde buildbackend (uv_build 0.13.10) ophalen; dependencyvoorbereiding mag vertrouwde indexes gebruiken. De NED-wheelinstallatie zelf heeft geen indexfallback. De directe dependencyversies komen overeen met de baseline-lock; indirecte dependencies zijn in deze zelfstandige omgeving niet volledig gelockt. De import-/versiecontrole doet geen NED-verzoeken. De rootlock blijft leidend voor ontwikkel-CI.

## Ondersteunde nationale datasets

| Enum | Type | Activity |
| --- | --- | --- |
| `NedPowerDataset.SOLAR` | 2 | 1 |
| `NedPowerDataset.WIND_ONSHORE` | 1 | 1 |
| `NedPowerDataset.WIND_OFFSHORE` | 51 | 1 |
| `NedPowerDataset.CONSUMPTION` | 59 | 2 |
| `NedPowerDataset.PRODUCTION` | 27 | 1 |

Alle datasets gebruiken point 0, classification 2 (current), granularity 4 (15 minuten) en querytijdzone 0 (UTC). Historische datums selecteren records met classificatie current, geen forecasts. Capacity is native kW; deel door 1000 voor MW.

## Eén begrensd verzoek (optionele eigenaarstest)

Sla het voorbeeld op als `example.py` buiten de productieomgeving. **Voer het uitsluitend uit wanneer een live functionele eigenaarstest afzonderlijk is toegestaan.** Het gebruikt een geldige persoonlijke sleutel via een gemaskeerde prompt en doet één logisch historisch zonnedagverzoek. Geen negatieve probes, automatische applicatieretries of belastingproeven.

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

Voer uitsluitend onder die toestemming uit:

```bash
"$NED_PYTHON" example.py
```

## Publieke API en beperkingen

- `NedQuarterClient(session, budget).async_read_day(api_key, dataset, day)` retourneert een gesorteerde tuple van immutable `NedPowerReading`-objecten met `valid_from`, `valid_to` (UTC-aware datetimes) en `capacity_kw` (float). Een geslaagde lege collectie is mogelijk; ontbrekende intervallen worden niet met nul gevuld. De zelfstandige client filtert geen onafgesloten intervallen en bewaakt niet de coordinator-freshness; gebruik alleen de historische dag uit dit voorbeeld.
- `NedAuthenticationClient(session, budget).async_validate_api_key(api_key)` retourneert None bij positief bewijs voor één historische zonnequery, niet alle rechten. Afzonderlijk aanroepen kost een verzoek; voorafgaand aan het voorbeeld is dit niet nodig.
- De aanroeper beheert en sluit de aiohttp-sessie. Hergebruik één `NedRequestBudget()` over clients op één event loop. Met een normale sessie reserveert deze twee slots per logische call binnen het lokale budget van 120 pogingen/300 seconden. HTTP 429 blokkeert nieuwe verzoeken minstens 300 seconden, met respect voor langere geldige Retry-After; boven 24 uur blijft het procesbudget onbeperkt geblokkeerd. Herstart niet om cooldown te omzeilen.
- `NedApiError` is de basisexception: 401 -> `NedAuthenticationError`, 403 -> `NedAccessDeniedError` (ambigu), 429 of uitgeput budget -> `NedRateLimitError`; transport/time-out/ongeldige respons/invoer hebben eigen exceptions. Log nooit sleutels, headers, ruwe responses of configuratie.
- Geen willekeurige datasets, paginering, CO₂, forecasts, energieaggregatie, revisieselectie of productiegarantie. Volledige contractacceptatie BL-003 blijft open.

Zie de [packagereferentie](../../../packages/ned-api/README.md), [contractonderzoek](../../API_REFERENCE.md) en [reviewbewijs](../../PR39_REVIEW.md). Deze instructies impliceren geen packagepublicatie of nieuwe live test.

Op 9 december 2026 bevestigde NED aanvullend percentage als fractie [0, 1], de directe CO₂-formule en factor 0/null, tijdzone-ID 0/1, halfopen geldigheid en 23/24/25-uursdagen. NED actualiseert ieder uur zonder gegarandeerde publicatiefrequentie of maximale vertraging; de lokale 30-minutengrens kan dus onbeschikbaarheid geven. Historie kan worden gecorrigeerd. De limiet is 200 verzoeken per vijf minuten voor alle accounts; het lokale budget blijft 120. De actieve alpha blijft beperkt tot vermogen.
