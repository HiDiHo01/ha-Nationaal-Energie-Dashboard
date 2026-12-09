---
name: energy-data-semantics
description: "Validate energy, power, CO2, forecast, interval aggregation, statistics and DST semantics for NED datasets."
---

# Energiedata en tijdreeksen

Lees eerst [AGENTS.md](../../../AGENTS.md), [AI_POLICY.md](../../../AI_POLICY.md), [home-assistant.md](../../../home-assistant.md) en de relevante delen van het [integratieplan](../../../docs/INTEGRATION_PLAN.md). Deze skill verleent geen extra rechten en vervangt geen actuele primaire bronnen.

## Werkwijze

1. Controleer bronunit, meetinterval, classificatie, activiteit en betekenis in de NED-datacatalogus. Neem geen aan dat utilization vermogen of percentage betekent zonder bewijs.
2. Gebruik timezone-aware datetimes en UTC intern (ValidFrom/ValidTo zijn volgens de schriftelijke NED-bevestiging altijd UTC); gebruik Europe/Amsterdam voor kalenderaggregaties. Test overgangen naar zomer- en wintertijd, ontbrekende intervallen en revisies.
3. Gebruik gemeten volume waar beschikbaar. Bereken energie uit vermogen alleen wanneer de bronsemantiek dat rechtvaardigt. Controleer dimensies bij omzettingen en weeg CO2-intensiteit naar energie.
4. Scheid forecasts van actuele statistieken; gebruik geen TOTAL_INCREASING voor intervalenergie. Nationale data is geen huishoudelijke productie of verbruik.
5. Test grenswaarden, negatieve waarden waar geldig, null, nul, NaN, onvolledige dekking, gelijke scores en vroegste optimale vensters. Verifieer HA device/state classes tegen de actuele sensordocumentatie.
6. Documenteer semantische keuzes, dekking, onzekerheid en tests; gebruik ha-quality-verification.

## Meetsemantiek: relaties en eenheden

De [NED-definities](https://ned.nl/nl/definities) documenteren capacity = 4 × volume bij kwartierdata. Vergelijk op recordniveau; marginale tellingen bewijzen geen numerieke gelijkheid. De benuttingsformule en het voorbeeld ondersteunen een ratio: na toepasselijke validatie ratio × 100 voor procentpresentatie; geen waardegrootteheuristiek, afkapping of deling door nul. Zie [velddefinities](../../../docs/API_REFERENCE.md#velddefinities-en-presentatie) voor de broncontrole van 4 december en de resterende onzekerheden. De eerder opgehaalde OpenAPI-omschrijving noemt ton; NED bevestigt schriftelijk kg CO₂ voor emission en kg CO₂/kWh voor emissionfactor ([contractregistratie](../../../docs/API_REFERENCE.md#leveranciersverduidelijking)). Gebruik alleen positieve waarden voor de twee diagnostische hypothesen tegen volume × emissionfactor; behandel 3 kW en 1% uit de [semantiekprobe](../../../docs/API_REFERENCE.md#gerichte-kwartiersemantiekprobe-scope-semantics) niet als productieacceptatiegrenzen. Onderscheid null, ontbrekend, nul, ongeldig en niet-toepasselijk; geen emissiemeting uit nul voor niet-ondersteunde velden. De handleiding beschrijft nul emissie zonder opgegeven factor, maar garandeert daarmee geen JSON-representatie of werkelijk gemeten nul. Current kan upstream forecasts bevatten, expliciet gedocumenteerd voor type 51. Zonneproductie omvat eigen gebruik, type 59 distributieverliezen; zie [datasetsemantiek](../../../docs/API_REFERENCE.md#datasetsemantiek-en-herkomst). Geen meetherkomst afleiden uit classificatie alleen. Geen automatische conversie zonder bewijs.

[Live-resultaat SEM-001/SEM-002](../../../docs/API_REFERENCE.md#live-resultaat-scope-semantics--24-november-2026), 24 november 2026: 576 kwartierrecords, 314 exact, 230 afwijking > 0 t/m 3 kW, 32 > 3 kW (24 wind land en 8 zon). Gebruik geldig API-volume primair, behoud beide metrieken onafhankelijk; geen correctie of afkeur op grond van deze diagnostiek. Alle 192 positieve type 27-vergelijkingen ondersteunen kg binnen 1%, geen ton; begrensd runtimebewijs; formele eenheden en formule inmiddels bevestigd; afronding, emissiemix, toepasselijkheid en OpenAPI-correctie blijven open. Een groene structurele probe bewijst geen universele meetsemantiek.

## Dagaggregatie: grenzen afzonderlijk valideren

Controleer bij iedere kalenderaggregatie de verwachte start, het exclusieve einde en de duur onafhankelijk. Een juiste response-tijdzone-ID, recordtelling of duur bewijst geen juiste kalenderdekking. Bereken de verwachte kalendergrenzen in de gevraagde tijdzone en vergelijk in UTC; offsets zijn ontvangen minus verwacht. Gebruik 92/96/100 kwartieren voor de Nederlandse 23/24/25-uursdagen waar volledige kwartierdekking is bevestigd. Tel volumes pas op nadat ook de meetsemantiek is vastgesteld.

Volg het door de eigenaar bevestigde [implementatiebesluit in §15](../../../docs/INTEGRATION_PLAN.md#15-tijdzonebeheer-en-historie): granularity 4, granularitytimezone 0, timezone-aware UTC-opslag. Bereken twee opeenvolgende lokale middernachten met ZoneInfo("Europe/Amsterdam") en converteer afzonderlijk naar UTC. Vraag alle overlappende UTC-kalenderdagen op, selecteer volledige kwartieren in het halfopen doelinterval, dedupliceer revisies en controleer aaneensluiting en classificatie. Bereken lokale dagtotalen pas bij bewezen meetsemantiek en volledige geldige dekking; geen nulvulling. Test 92/96/100 kwartieren en UTC-dagoverlap. Dit is de gekozen strategie, nog geen gevalideerde productie-implementatie.

Bewezen NED-regressie (24 november 2026, nationale historische zon, granularity 6): [live-run 45478763623](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45478763623/job/138745945524) bevestigt TZ-002 (24 in plaats van 25 uur, begin 0 s, einde -3600 s) en TZ-003 (24 uur, beide grenzen +82800 s). Beide tijdzone-ID's kloppen, beide dekkingen falen. Zie [API_REFERENCE.md](../../../docs/API_REFERENCE.md). Generaliseer niet naar andere datasets of dagen; verander upstream-tijdstempels niet en gebruik deze dagaggregaten niet voor energieberekeningen. Behoud strikte validatie en documenteer oorzaken als onbekend. Nieuwe live-probes uitsluitend bij expliciete autorisatie en een concrete nieuwe hypothese.

## Leveranciersbevestiging

Historische stand op 4 december 2026, aangevuld door de bevestiging van 9 december hieronder. Door de eigenaar aangeleverde leveranciersreactie: emission in kg CO₂, emissionfactor in kg CO₂/kWh, ValidFrom en ValidTo altijd UTC; voor capacity, volume en percentage verwijst NED naar de [definities](https://ned.nl/nl/definities), voor overige vragen naar de [handleiding](https://ned.nl/nl/handleiding-api). Beide openbare pagina’s op 4 december geraadpleegd. De e-mail is niet onafhankelijk geauthenticeerd. De eenheidsvraag van SEM-002 is bevestigd; OpenAPI-correctie, afronding, mixbetekenis, percentage-schaal, SEM-001, TZ-001/002/003, filters, revisies, forecastdekking, autorisatie en limietdetails blijven open. UTC-responsevelden bevestigen geen correcte kalendergrenzen of querytijdzone. Geen nieuwe live probe of scope-uitbreiding.

## Aanvulling 9 december 2026

NED bevestigt [schriftelijk](../../../docs/API_REFERENCE.md#leveranciersverduidelijking) percentage als fractie [0, 1], emission = volume × emissionfactor voor relevante datasets, directe CO₂ en factor 0 (geen toegeschreven uitstoot) versus null (geen berekende factor). Geen automatische afkapping, nulvulling of kg/tonconversie; geen exacte tolerantie zonder bewijs. Querytijdzone 0/1, UTC-response, DST-daglengtes en halfopen geldigheid zijn bevestigd, maar TZ-002/TZ-003 blijven open. Uuractualisatie zonder SLA en historische correcties vereisen expliciet freshness- en revisiebeleid; bestaande fasepoorten blijven geldig.
