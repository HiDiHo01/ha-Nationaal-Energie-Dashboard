# Nationaal Energie Dashboard voor Home Assistant

Nederlands | [English](README.en.md)

**[Projectwebsite](https://hidiho01.github.io/ha-Nationaal-Energie-Dashboard/)**

Krijg inzicht en maak bewuste keuzes met historische, actuele en voorspellende energiedata.

Dit project ontwikkelt een custom integratie voor [Home Assistant](https://www.home-assistant.io/) op basis van de API van het [Nationaal Energie Dashboard (NED)](https://ned.nl/). Het doel is Nederlandse energiedata beschikbaar te maken voor sensoren, dashboards en automatiseringen in Home Assistant.

> **Ontwikkelstatus:** fase 1 is gedeeltelijk gestart met de contractonafhankelijke packagebasis. BL-003 blijft open voor contractafhankelijke functionaliteit. De beperkte lokale alpha is offline getest; er is nog geen publieke installeerbare release beschikbaar.

De hoofdbranch bevat sinds de merge van PR #39 een beperkte lokale alpha (0.1.0a1): echte sleutelvalidatie, een zelfstandige UTC-kwartierparser en vijf nationale vermogenssensoren. Alleen de lokale, exact bijbehorende wheel is toegestaan voor de proefinstallatie; geen HACS-installatie of publieke release. CO₂, forecast en het geschatte hernieuwbare aandeel blijven gereserveerd totdat de contractvoorwaarden zijn vervuld. Alle vier workflows op 93095c8 zijn geslaagd; lokale wheelverificatie en functionele eigenaarstest blijven vereist; BL-003 en algemene fasepoorten blijven open.

Reviewherstel R39-01–08: status-first foutafhandeling, Retry-After, budget per HTTP-poging, afzonderlijke datasetbeschikbaarheid en ontvangsttijd. Gebruik de gecontroleerde lokale launcher voor de aparte testomgeving. De native lifecycle-, wheelpreflight- en minimale Core-procesproeven zijn geslaagd op 93095c8. Geen nieuwe live probes of release.

R39-09–12 en CodeRabbit: periodieke polling uitsluitend voor actieve entity-contexten (eerste refresh alle vijf), halfopen 30-minutenvenster, geen herstelmelding zonder vers gesloten kwartier; alle actieve datasets zonder bruikbare waarde geven een updatefout en bij setup een native retry. HTTP asctime-date wordt als UTC verwerkt volgens RFC 9110 §5.6.7. De launcherproef op 93095c8 is geslaagd met een tijdelijke venv en minimale localhost-HTTP-configuratie, zonder NED-entry of sleutel; volledige default_config, browser en eigenaarstest blijven open.

## Dashboardconcept

![AI-gegenereerde conceptweergave van het NED-dashboard in Home Assistant](docs/images/home-assistant-dashboard-concept.png)

*Conceptillustratie met fictieve waarden, grafieken en voorbeeld-entity-ID's; geen screenshot van een werkende integratie. De afgebeelde CO₂-voorspelling, het geschatte hernieuwbare aandeel en andere geplande onderdelen blijven afhankelijk van het [integratieplan](docs/INTEGRATION_PLAN.md) en de contractvalidatie.*

## Energiedata

De NED API biedt volgens de bronbeschrijving onder meer de volgende gegevens. De geteste nationale P0-kwartierqueries zijn gevalideerd op structuur en dekking; verdere contract- en meetsemantiekvalidatie blijft open. Vijf nationale vermogenssensoren zijn geïmplementeerd; overige functionaliteit blijft gepland.

| Gegevens | Beschrijving |
| --- | --- |
| Elektriciteitsproductie | Nederlandse opwek, zowel totaal als per energiedrager |
| Zonne-energie | Actuele en historische gegevens en voorspellingen |
| Windenergie | Gegevens en voorspellingen voor wind op land en op zee |
| Gas | Gasafzet en voorspellingen voor huishoudens en kleine bedrijven |
| CO₂ | Emissies en emissiefactoren |
| Historische gegevens | Voor bepaalde energiedragers beschikbaar vanaf 2016 |
| Voorspellingen | Voor geselecteerde datasets tot een week vooruit |

Afhankelijk van de dataset zijn intervallen van 10 minuten, 15 minuten, een uur, een dag, een maand of een jaar beschikbaar. De NED-handleiding noemt vermogen (kW), intervalenergie (kWh), CO₂-emissies (kg) en emissiefactoren (kg CO₂/kWh). NED heeft schriftelijk bevestigd dat emissies in kg CO₂, emissiefactoren in kg CO₂/kWh en ValidFrom/ValidTo altijd in UTC worden geleverd (geregistreerd op 4 december 2026). De eerder opgehaalde OpenAPI-beschrijving noemt ten onrechte ton; correctie van het schema en overige meetsemantiek blijven open. Vermogen en energie zijn niet altijd exact onderling afleidbaar. Nationale zonneproductie omvat eigen gebruik, nationale elektriciteitsvraag omvat distributieverliezen en actuele offshoredata kunnen tijdelijk uit voorspellingen bestaan. Voor lokale dagtotalen is aggregatie uit volledig gevalideerde UTC-kwartieren beoogd; API-dagaggregaten blijven uitgesloten zolang de kalenderafwijkingen openstaan. Zie het [contractonderzoek](docs/API_REFERENCE.md).

## Beoogde functionaliteit

De eerste acht prioritaire nationale sensoren zijn CO₂-intensiteit, CO₂-intensiteit voorspelling, aandeel hernieuwbare elektriciteitsproductie, zon, wind op land, wind op zee, totaal elektriciteitsverbruik en totale elektriciteitsproductie. De vijf vermogenssensoren zijn in de alpha geïmplementeerd; CO₂, forecast en hernieuwbaar aandeel blijven gepland. Het hernieuwbare aandeel wordt een herkenbaar gelabelde schatting op basis van zon, wind, bijstook van biomassa en 53% van de afvalelektriciteit (voorlopige CBS-jaarfactor 2025); overige gemengde bronnen zijn niet inbegrepen. De zes gebruikte datasets moeten eerst contractueel en gezamenlijk worden gevalideerd; BL-003 blijft open.

- Configuratie via de Home Assistant-gebruikersinterface.
- Selecteerbare energiegegevens en sensoren.
- Historische, actuele en voorspelde energiedata, voor zover ondersteund door de API.
- Correcte eenheden, tijdzonebewuste tijdstempels en passende sensorclassificaties.
- Gebruik van energiedata in dashboards en automatiseringen.
- Opname in de algemene Home Assistant Marketplace-catalogus.

## API-sleutel

Drie handmatig gerapporteerde authenticatieproeven bevestigen voor dezelfde nationale zonnequery HTTP 200 (geldige key), 401 (ontbrekend) en 403 (ongeldig). De verondersteld beperkte key krijgt toegang; rechtensemantiek blijft open. De alphaclient en Config Flow onderscheiden 401 van 403 zonder foutpayloads te loggen; de lokale eigenaarstest vereist geslaagde CI en de exacte wheel.

Voor toegang tot de NED API is een persoonlijke API-sleutel vereist.

1. Maak een account aan op [ned.nl](https://ned.nl/).
2. Open **Mijn account** en ga naar het tabblad **API**.
3. Genereer een API-sleutel.
4. Bewaar deze veilig voor de toekomstige configuratie van de integratie.

Het beoogde API-basisadres is `https://api.ned.nl/v1`. Deel API-sleutels nooit via GitHub-issues, commits of diagnostische gegevens.

## Installatie en configuratie

[Lokale alpha-test (uitsluitend aparte Core-testomgeving)](docs/user/nl/alpha-test.md).

Gebruik buiten Home Assistant de [zelfstandige Python-packagehandleiding](docs/user/nl/ned-api.md): lokale wheel, offline importcontrole en begrensd voorbeeld. Geen PyPI-release. De [publicatievoorbereiding](docs/PYPI_PUBLICATION.md) wijzigt de bestaande lokale installatie of fasepoorten niet.

**Huidige repositorypin voor Home Assistant Core: 2026.12.1 (niet vrijgegeven).** De ontwikkeling richt zich altijd op de nieuwste officieel stabiele Core-release; de baseline wordt vóór iedere ontwikkeltaak gecontroleerd. De nieuwste stable is ook het minimum voor iedere nieuwe integratierelease. Oudere Core-versies en prereleases hoeven niet ondersteund te worden. De actuele baseline is een ontwikkeldoel, nog geen geteste compatibiliteitsclaim.

**Securityblokkade (22 december 2026):** de nieuwste stable is Core 2026.12.3. De repository pint nog 2026.12.1; de kandidaat-upgrade is niet geaccepteerd doordat de verplichte orjson-distributie de dependency-audit blokkeert. Geen alpha-vrijgave of installatieadvies voor de oude baseline. Zie de [technische diagnose](docs/DEVELOPMENT.md#securityblokkade-core-2026123--22-december-2026).

Het distributiedoel is Home Assistant Marketplace. Voor de [HACS-licentiecontrole](https://www.hacs.xyz/docs/publish/include/#check-license) is GPL-3.0-only gekozen, een OSI-goedgekeurde licentie. GitHub-licentieherkenning is bevestigd; daadwerkelijke catalogustoelating moet nog worden aangetoond. De runtime-distributiestrategie is gevalideerd met een synthetische wheel; volledige productie-installatie blijft open. Tijdens ontwikkeling wordt lokaal getest. Er is nog geen installeerbare release. Officieel aangeboden versies mogen volgens de gebruiksvoorwaarden binnen Home Assistant worden gebruikt.

## Ontwikkeling en kwaliteit

Het ontwikkeldoel is een onderhoudbare integratie die voldoet aan de toepasselijke criteria van de [Home Assistant Integration Quality Scale](https://contributors.home-assistant.io/core/quality-scale/), met Platinum als streefniveau. Dit is geen reeds behaalde of officieel toegekende kwalificatie.

Technische uitgangspunten:

- Python-doelversie volgt de nieuwste stabiele Home Assistant Core-release (momenteel Python 3.14; minimum 3.14.2, ontwikkelversie 3.14.10).
- Asynchrone API-communicatie met hergebruik van de Home Assistant-websessie.
- Centrale gegevenscoördinatie en API-bewuste polling.
- Strikte typeannotaties, invoervalidatie en consistente foutafhandeling.
- Veilige herauthenticatie, herconfiguratie en diagnostiek zonder gevoelige gegevens.
- Geautomatiseerde tests, linting, typecontrole en CI-validatie.

## Taalondersteuning

De integratie en gebruikershandleidingen worden in het Nederlands en Engels ontwikkeld, met de native taalkeuze van Home Assistant en Engels als fallback. De daadwerkelijke integratievertalingen volgen bij de implementatie. Zie ook de [changelog](CHANGELOG.md).

## Roadmap

Zie de [uitvoeringsroute in het integratieplan](docs/INTEGRATION_PLAN.md#0-uitvoeringsroute-vanaf-4-december-2026) en de [geprioriteerde backlog](docs/BACKLOG.md). Eerst review, gecombineerde CI en afzonderlijke lokale alpha-proef; daarna volledige contractacceptatie, aanvullende sensoren, forecast/historie, Platinum-bewijs en pas na toestemming distributie. De checklist hieronder betreft volledige faseacceptatie.

- [x] Repositorystructuur en ontwikkelrichtlijnen vastleggen.
- [ ] NED API-client en datamodellen implementeren.
- [ ] Configuratieflow en gegevenscoördinator implementeren.
- [ ] Sensoren en voorspellingen beschikbaar maken.
- [ ] Nederlandse en Engelse integratievertalingen, diagnostiek en foutafhandeling toevoegen.
- [x] Ontwikkeltooling, pre-commit en basis-CI inrichten.
- [x] Offline alpha-lifecycle, wheelpreflight en minimale Core-procesproef op 93095c8.
- [ ] Functionele lokale eigenaarstest en volledige kwaliteitsvalidatie afronden.
- [x] Marketplace-toelatingsvoorwaarden en runtime-distributiestrategie bevestigen (fase 0; daadwerkelijke catalogustoelating en installatie blijven open).
- [ ] Marketplace-compatibiliteit, metadata, branding en installatie-/updatetests realiseren.
- [ ] HACS- en Hassfest-validatie en Platinum-criteria aantoonbaar afronden.
- [ ] Na toestemming een volledige GitHub-release publiceren en een catalogus-PR bij hacs/default indienen.
- [ ] Catalogusopname na acceptatie verifiëren.

## Auteursrecht en gebruik

**Open source onder [GNU GPL versie 3 uitsluitend (GPL-3.0-only)](LICENSE).**

Gebruik, wijziging en verspreiding, ook commercieel, zijn toegestaan volgens de GPL. Bij verspreiding gelden de toepasselijke broncode-, copyleft- en vermeldingsverplichtingen. Auteursrecht en rechten van derden blijven behouden. Zie [licentietoelichting](USAGE_TERMS.md). Er is nog geen officiële projectrelease beschikbaar.

## Ondersteuning en bijdragen

Meld fouten en functievoorstellen via [GitHub Issues](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/issues). Vermeld waar relevant de Home Assistant-versie, integratieversie en stappen om het probleem te reproduceren. Verwijder persoonlijke gegevens en API-sleutels uit logbestanden.

## Referenties

- [Nationaal Energie Dashboard](https://ned.nl/)
- [Officiële NED API-documentatie, handleiding en datacatalogus](https://ned.nl/nl/api)
- [NED API](https://api.ned.nl/v1)
- [Home Assistant](https://www.home-assistant.io/)
- [Home Assistant Integration Quality Scale](https://contributors.home-assistant.io/core/quality-scale/)
- [Home Assistant Marketplace](https://contributors.home-assistant.io/marketplace/)
- [Catalogusopname](https://contributors.home-assistant.io/marketplace/guides/catalog/)

## Disclaimer

Dit is een onafhankelijk project en geen officiële integratie van het Nationaal Energie Dashboard of Home Assistant. De beschikbaarheid, actualiteit en nauwkeurigheid van energiedata zijn afhankelijk van de bron en de betreffende dataset.

Op 9 december 2026 bevestigde NED aanvullend percentage als fractie [0, 1], de directe CO₂-formule en factor 0/null, tijdzone-ID 0/1, halfopen geldigheid en 23/24/25-uursdagen. NED actualiseert ieder uur zonder gegarandeerde publicatiefrequentie of maximale vertraging; de lokale 30-minutengrens kan dus onbeschikbaarheid geven. Historie kan worden gecorrigeerd. De limiet is 200 verzoeken per vijf minuten voor alle accounts; het lokale budget blijft 120. De actieve alpha blijft beperkt tot vermogen.
