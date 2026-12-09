# PyPI-publicatievoorbereiding — ned-api

Status 9 december 2026: voorbereiding onder ADR-003, geen publieke release, geen wijziging van de bestaande fasepoorten. De afzonderlijke featurebranch is gebaseerd op main a962692; PR #55 is niet geïntegreerd. Het huidige package is de beperkte lokale alpha 0.1.0a1, geen algemene NED-client of vrijgegeven productie-integratie.

## Kandidaat en naam

- Distributie: ned-api (genormaliseerde PyPI-naam); import: ned_api. Exacte manifestpin ned-api==0.1.0a1. Python >=3.14.2, ontwikkelbaseline 3.14.10; Core 2026.11.3. Geen Home Assistant-runtime-afhankelijkheid in het package.
- Runtime-dependencies: aiohttp >=3.14.5,<4 en yarl >=1.25.1,<2. Geen dependency- of versie-upgrade in dit werkpakket. De rootlock blijft leidend voor ontwikkel-CI.
- SPDX GPL-3.0-only en byte-identieke package-LICENSE; [USAGE_TERMS.md](../USAGE_TERMS.md) blijft van toepassing. Geen aanspraak op rechten van NED, derden of officiële affiliatie.
- Openbare naamcontrole: [project](https://pypi.org/project/ned-api/) en [JSON](https://pypi.org/pypi/ned-api/json). De directe controle in de ontwikkelomgeving was niet bereikbaar (DNS). De workflow doet uitsluitend een read-only JSON-GET, zonder credentials. HTTP 404 betekent geen openbaar project op dat moment, niet een gegarandeerd vrije of gereserveerde naam. HTTP 200 vereist onderzoek naar bestaande eigenaar en versie; een overeenkomstige repository-URL bewijst geen eigendom. Onbekende status, conflicterend project of bestaande versie blokkeert publicatie. Geen automatische naamswijziging.
- Vóór publicatie verifieert de eigenaar vanuit het eigen PyPI-account de naam/rol, eventuele reserveringsbeperkingen en bestaande versies. Bij een conflict: stop en bepaal een nieuw ontwerpbesluit met de eigenaar; wijzig manifest/importnaam niet stilzwijgend.

## Build en verificatie zonder publicatie

[Package release preparation](../.github/workflows/pypi-publish.yaml) voert op push en PR uitsluitend buildvalidatie, synthetische poorttests en de openbare naamcontrole uit. Handmatige dispatch heeft standaard publish=false. De [buildvalidator](../scripts/check_package_release.sh) bouwt met de gepinde uv_build-backend de sdist en daaruit de wheel, verifieert beide metadata, README in UTF-8, GPL-licentiebestand, getypeerde bronbestanden, Python- en dependencygrenzen en manifestpin. Twine 6.2.0 draait uitsluitend check --strict in een aparte tijdelijke toolomgeving (direct gepind; tooltransitieven niet deel van de rootlock). De afzonderlijke runtime-venv gebruikt constraints uit de bestaande lock en installeert de lokale wheel zonder index of dependency-resolutie. Controleer geïnstalleerde packagebytes, geïsoleerde import, afwezigheid van Home Assistant, pip check en SHA256 van beide distributies.

De gewone [Baseline CI](../.github/workflows/ci.yaml) blijft verplicht, inclusief offline regressies, coverage, native HA-requirements, minimale Core-procesproef en audits. Experimentele Python-next blijft afzonderlijk; HACS, volledige installatie, upgrade/verwijdering, functionele eigenaarstest en overige fasecriteria blijven ongewijzigd. Een succesvolle build is geen contractacceptatie of vrijgave.

## Toekomstige, afzonderlijk te autoriseren publicatie

Niet uitvoeren tijdens de voorbereiding. De eigenaar moet eerst alle toepasselijke BL-003/014/015/016- en fasepoorten aantoonbaar afronden en expliciete toestemming geven voor één concrete releaseversie en volledige main-SHA. De workflow valideert de exacte main-CI (Baseline CI en Hassfest); de eigenaar controleert ook alle overige toepasselijke acceptatievoorwaarden. De bestaande lokale-alpha-uitzondering verleent geen publicatiemandaat.

Na afzonderlijke toestemming en gecontroleerde integratie van de workflow op main:

1. Configureer zelf een GitHub Environment met naam pypi, required reviewer HiDiHo01, alleen geselecteerde branch main (geen tagregels). Schakel beheerders-bypass uit. De eigenaar-dispatch en eigenaar-review zijn beide vereist; bij een eenpersoonsrepository moet self-review mogelijk zijn. Configureer geen PyPI API-token of NED-secret. Geen rechten of instellingen zijn in deze voorbereiding gewijzigd.
2. Configureer op PyPI via de [Trusted Publisher-instellingen](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) een pending publisher voor een nieuw project (of een normale publisher voor een eigen bestaand project): project ned-api, GitHub owner HiDiHo01, repository ha-Nationaal-Energie-Dashboard, workflow pypi-publish.yaml, environment pypi. Controleer naam en rol in het account; geen automatische registratie. De eerste succesvolle upload creëert bij een pending publisher het project.
3. Leg de expliciet goedgekeurde exacte main-SHA vast in de repositoryvariabele NED_PYPI_APPROVED_SHA. Alleen voor de vrijgegeven versie, pas na bewijs van alle toepasselijke poorten. Gebruik geen globale enable-switch. Een nieuwe SHA vereist nieuwe autorisatie.
4. Start als eigenaar de workflow op main met publish=true, expected_sha gelijk aan de goedgekeurde 40-teken-SHA en expected_version gelijk aan de beoordeelde packageversie. De build en authorize-jobs hebben geen OIDC-recht; een ontbrekende variabele, naamconflict, gewijzigde main, verkeerde actor, ontbrekende goedkeuring, onvoldoende environmentconfiguratie of falende verplichte CI blokkeert publicatie. De [synthetische poorttests](../scripts/test_pypi_gate.sh) oefenen de echte Bash-voorwaarden met een gemockte gh, zonder netwerk of tokens.
5. Bekijk de buildresultaten en beide hashes. Keur de beschermde pypi-job expliciet goed met commentaar Authorize ned-api VERSION FULL_SHA (vervang beide placeholders exact). De job controleert de geregistreerde goedkeuring van de eigenaar, exacte huidige main en hashmanifest tegen de build-output, downloadt uitsluitend de twee distributies uit dezelfde workflowrun en voert de op commit-SHA gepinde PyPA-publishaction met attestations uit. Alleen deze job heeft id-token: write. Geen checkout, rebuild, permanent uploadtoken, TestPyPI-route, skip-existing of automatische release. Bij een retry is een nieuwe dispatch en nieuwe goedkeuring vereist.
6. Verwijder de SHA-variabele na gebruik en annuleer wachtende runs wanneer toestemming wordt ingetrokken. Bij gedeeltelijke upload of bestaande versie niet overschrijven: onderzoek en vraag zo nodig toestemming voor een nieuwe versie. Na echte publicatie verifieert de eigenaar PyPI-provenance, hashes, installatie uit de publieke index in schone testomgeving en native requirements; geen nieuwe live NED-verzoeken zonder aparte toestemming.

Bronnen, geraadpleegd 9 december 2026: [PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/using-a-publisher/), [beveiligingsmodel](https://docs.pypi.org/trusted-publishers/security-model/), [GitHub environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [GitHub review history](https://docs.github.com/en/rest/actions/workflow-runs#get-the-review-history-for-a-workflow-run), [PyPA publishaction](https://github.com/pypa/gh-action-pypi-publish), [uv build](https://docs.astral.sh/uv/concepts/projects/build/).

## Openstaande acceptatie

- [ ] Definitieve CI op de voorbereiding en review van de nieuwe workflow.
- [ ] Naam en bevoegdheid van de eigenaar op PyPI aantoonbaar bevestigd.
- [ ] Alle bestaande release- en fasepoorten afgerond; lokale runtime/eigenaarstest en resterend contractbewijs.
- [ ] Environment, pending publisher/Trusted Publisher en expliciete SHA-autorisatie door eigenaar geconfigureerd.
- [ ] Afzonderlijk geautoriseerde werkelijke publicatie, provenance en publieke installatieverificatie.

Synthetische tests en buildchecks bewijzen geen native environment-goedkeuring, OIDC-uitwisseling of PyPI-publicatie. Deze onderdelen blijven open en worden niet in deze opdracht uitgevoerd.
