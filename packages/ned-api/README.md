# NED API-library

Zelfstandige async Python-library zonder Home Assistant-afhankelijkheid. Broncode onder src/ned_api. Verantwoordelijkheden: transport, authenticatie, parsing, catalogus, datamodellen, retries, rate limiting en exceptions.

De contractonafhankelijke packagebasis en exception-hiërarchie zijn gestart onder de beperkte vrijgave van fase 1. BL-003 blijft open. Het package bevat generiek transport en een beperkte kwartierclient voor vijf nationale vermogensdatasets; volledige NED-datasetondersteuning ontbreekt. De distributienaam ned-api en versie 0.1.0a1 zijn interne alpha-buildmetadata, geen gepubliceerde release. De naam wordt vóór publicatie gecontroleerd. De runtime-distributiestrategie is eerder synthetisch gevalideerd. Publicatie van het package vereist toestemming. Zie [integratieplan](../../docs/INTEGRATION_PLAN.md).

De actuele broncontrole en ontbrekende contractbewijzen staan in [API_REFERENCE.md](../../docs/API_REFERENCE.md).

Bouw lokaal vanuit de repository-root met `uv build --wheel --no-sources packages/ned-api`. De root `uv.lock` blijft leidend voor de gelockte ontwikkeltests; het zelfstandige package declareert een test-extra voor installatie buiten Home Assistant. Gebruik geen productiecredentials. Het lokale LICENSE-bestand is een ongewijzigde kopie van de canonieke repositorylicentie; CI controleert gelijkheid.

## Installatie en gebruik / Installation and usage

[Handleiding Nederlands](../../docs/user/nl/ned-api.md) | [English guide](../../docs/user/en/ned-api.md). Beide beschrijven een afzonderlijke Python-venv, exacte lokaal gebouwde wheel, offline importcontrole, publieke API en een optioneel begrensd voorbeeld. Geen live uitvoering zonder afzonderlijke toestemming; voor Home Assistant geldt de afzonderlijke Core-launcher.

## Generieke transportlaag

NedTransport leent een vertrouwde certificaatvaliderende aiohttp-sessie en voert GET uit tegen één gevalideerde HTTPS-origin. Standaard ClientTimeout(total=15.0) en maximaal 2 MiB verzamelde responsebytes; dit zijn configureerbare interne ontwerpwaarden, geen NED-limieten. Absolute paden zonder URL-componenten, geen redirects, ssl=True, geen automatische decompressie; vraag identity-encoding aan en wijs andere Content-Encoding af. Geef status en bytes terug als immutable TransportResponse (body niet in repr), zonder statusmapping, JSON-parsing of applicatieretries; vertrouwde callers kunnen requestheaders meegeven en de genormaliseerde media type wordt geretourneerd. Cancellation blijft intact; transportfouten krijgen geschoonde exceptions zonder ruwe exceptionketen. De caller blijft eigenaar van de sessie en levert uitsluitend niet-gevoelige queryparameters. De wire- en TLS-werking, compressiecompatibiliteit en API-contract zijn niet live getest.

Runtime-dependencies: aiohttp >=3.14.5,<4 en yarl >=1.25.1,<2, beide aanwezig in de bestaande rootlock. Zie [transport.py](src/ned_api/transport.py). Alleen een begrensde lokale eigenaarstest na geslaagde CI en exacte wheelinstallatie is voorzien.

De [native requirements-proef](../../scripts/check_runtime_distribution.sh) bouwt de werkelijke wheel en installeert deze naast de synthetische proef via de echte Home Assistant requirements-manager vanuit een tijdelijke offline wheelhouse. [CI-validatie geslaagd](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45502356362/job/138828614103) op Core 2026.11.3/Python 3.14.10; beide wheels geïnstalleerd, alle bestaande dependencyversies behouden en 165 packages consistent. Geen packagepublicatie of integratieload.

## Authenticatieclient en beperkte kwartierclient

`NedAuthenticationClient` gebruikt een geleende aiohttp-sessie, een vaste HTTPS-origin, de X-AUTH-TOKEN-header en één begrensde nationale historische zonnequery (UTC, twee dagen eerder). Alleen HTTP 200 met een niet-lege collectie die de volledige kwartierparser doorstaat ondersteunt toegang tot die query. HTTP 401 geeft NedAuthenticationError; HTTP 403 geeft NedAccessDeniedError zonder een onderscheid tussen sleutel- en rechtenfout. Zie de [handmatige observaties](../../docs/API_REFERENCE.md#handmatige-authenticatieobservaties--25-november-2026). Andere statussen en lege collecties leveren geen bewezen authenticatiefout op. Geen retries, redirects, keylogging of teruggegeven payload. De HA-koppeling gebruikt dezelfde parser en een gedeeld verzoekbudget; nieuwe synthetische tests zijn toegevoegd, geen live-validatie in deze wijziging. BL-003 en publicatietoestemming blijven ongewijzigd.

Zie de [alpha-scope](../../docs/API_REFERENCE.md#beperkte-lokale-alpha--25-november-2026) en [lokale testinstructies](../../docs/user/nl/alpha-test.md). Geen HACS of publieke index voor de lokale wheel. Maximaal 120 pogingen per 300 seconden per Core-proces; 429 blokkeert nieuwe pogingen minstens 300 seconden; respecteer langere geldige Retry-After (HTTP-seconden/datum) en stop het procesbudget bij een instructie boven 24 uur. Core-sessies tellen iedere middlewarepoging; gewone geleende sessies zonder extra retry-middleware reserveren conservatief twee slots per call. Niet-200 errorbody's worden niet gelezen. Geen bevestigde upstream quota-scope of Retry-After-semantiek.

Zie [reviewherstel](../../docs/PR39_REVIEW.md). Geen nieuwe live contractprobes.
