---
lang: nl
title: Documentatie
description: Vereisten, ontwikkelstatus en ondersteuning.
permalink: /nl/documentation/
other_lang: en
other_url: /en/documentation/
---
## Installatie en vereisten

Beveiligingsmeldingen voor orjson en Pillow blokkeren de lokale eigenaarstest op Core 2026.12.4 (30 december 2026). Wacht tot de audits slagen en de baseline is geaccepteerd. Volg daarna de [instructies voor de lokale alpha](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/blob/main/docs/user/nl/alpha-test.md). Installeer de alpha niet via HACS of een publieke package-index.

De integratie is nog in ontwikkeling. Er is geen installeerbare release. Een beperkte lokale alpha met vijf nationale vermogenssensoren is op 4 december 2026 gemerged via [PR #39](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/pull/39). Zie de [uitvoeringsroute](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/blob/main/docs/INTEGRATION_PLAN.md#0-uitvoeringsroute-vanaf-4-december-2026) voor de resterende contract- en kwaliteitsvoorwaarden. De beoogde distributie verloopt via Home Assistant Marketplace. GPL-3.0-only is gekozen om te voldoen aan de [HACS-licentievoorwaarde](https://www.hacs.xyz/docs/publish/include/#check-license). GitHub-licentieherkenning is bevestigd; daadwerkelijke catalogustoelating blijft open. De runtime-distributiestrategie is gevalideerd met een synthetische wheel; volledige productie-installatie moet nog worden aangetoond.

De hoofdbranch bevat een beperkte lokale alpha (0.1.0a1): echte sleutelvalidatie, een zelfstandige UTC-kwartierparser en vijf nationale vermogenssensoren. Alleen de lokale, exact bijbehorende wheel is toegestaan voor de proefinstallatie; geen HACS-installatie of publieke release. CO₂, forecast en het geschatte hernieuwbare aandeel blijven gereserveerd totdat de contractvoorwaarden zijn vervuld. Alle vier workflows op 93095c8 zijn geslaagd; lokale wheelverificatie en functionele eigenaarstest blijven vereist; BL-003 en algemene fasepoorten blijven open.

Reviewherstel R39-01–08: status-first foutafhandeling, Retry-After, budget per HTTP-poging, afzonderlijke datasetbeschikbaarheid en ontvangsttijd. Gebruik de gecontroleerde lokale launcher voor de aparte testomgeving. De native lifecycle-, wheelpreflight- en minimale Core-procesproeven zijn geslaagd op 93095c8. Geen nieuwe live probes of release.

R39-09–12 en CodeRabbit: periodieke polling uitsluitend voor actieve entity-contexten (eerste refresh alle vijf), halfopen 30-minutenvenster, geen herstelmelding zonder vers gesloten kwartier; alle actieve datasets zonder bruikbare waarde geven een updatefout en bij setup een native retry. HTTP asctime-date wordt als UTC verwerkt volgens RFC 9110 §5.6.7. De launcherproef op 93095c8 is geslaagd met een tijdelijke venv en minimale localhost-HTTP-configuratie, zonder NED-entry of sleutel; volledige default_config, browser en eigenaarstest blijven open.

## NED API-sleutel

Drie handmatig gerapporteerde authenticatieproeven bevestigen voor dezelfde nationale zonnequery HTTP 200 (geldige key), 401 (ontbrekend) en 403 (ongeldig). De verondersteld beperkte key krijgt toegang; rechtensemantiek blijft open. De alphaclient en Config Flow onderscheiden 401 van 403 zonder foutpayloads te loggen; de lokale eigenaarstest vereist geslaagde CI en de exacte wheel.

Maak voor toekomstig gebruik een account aan bij [NED](https://ned.nl/), open Mijn account → API en genereer een persoonlijke API-sleutel. Bewaar deze veilig. Deel nooit sleutels in issues of logs.

## Status van het API-contract

De geteste nationale P0-kwartierqueries zijn structureel gevalideerd. De NED-handleiding noemt vermogen (kW), intervalenergie (kWh), CO₂-emissies (kg) en emissiefactoren (kg CO₂/kWh). NED heeft schriftelijk bevestigd dat emissies in kg CO₂, emissiefactoren in kg CO₂/kWh en ValidFrom/ValidTo altijd in UTC worden geleverd (geregistreerd op 4 december 2026). De eerder opgehaalde OpenAPI-beschrijving noemt ten onrechte ton; correctie van het schema en overige meetsemantiek blijven open. Vermogen en energie zijn niet altijd exact onderling afleidbaar. Nationale zonneproductie omvat eigen gebruik, nationale elektriciteitsvraag omvat distributieverliezen en actuele offshoredata kunnen tijdelijk uit voorspellingen bestaan. Voor lokale dagtotalen is aggregatie uit volledig gevalideerde UTC-kwartieren beoogd; API-dagaggregaten blijven uitgesloten zolang de kalenderafwijkingen openstaan. De beperkte alpha is getest en gemerged; er is geen publieke release. Op 9 december bevestigde NED percentage als fractie [0, 1], de directe CO₂-formule en factor 0/null, UTC/DST en halfopen geldigheid. NED actualiseert elk uur zonder gegarandeerde publicatiefrequentie of maximale vertraging; de voorlopige lokale 30-minutengrens kan onbeschikbaarheid geven. Historische waarden kunnen worden gecorrigeerd. De externe limiet is 200 verzoeken per vijf minuten voor alle accounts; het lokale budget blijft 120. Zie het [contractonderzoek](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/blob/main/docs/API_REFERENCE.md).

## Prioritaire sensoren

De eerste acht prioritaire nationale sensoren zijn CO₂-intensiteit, CO₂-intensiteit voorspelling, aandeel hernieuwbare elektriciteitsproductie, zon, wind op land, wind op zee, totaal elektriciteitsverbruik en totale elektriciteitsproductie. De vijf vermogenssensoren zijn in de alpha geïmplementeerd; CO₂, forecast en hernieuwbaar aandeel blijven gepland. Het hernieuwbare aandeel wordt een herkenbaar gelabelde schatting op basis van zon, wind, bijstook van biomassa en 53% van de afvalelektriciteit (voorlopige CBS-jaarfactor 2025); overige gemengde bronnen zijn niet inbegrepen. De zes gebruikte datasets moeten eerst contractueel en gezamenlijk worden gevalideerd; BL-003 blijft open.

## Meer informatie

- [Nederlandse projectdocumentatie](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/blob/main/README.md)
- [Changelog](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/blob/main/CHANGELOG.md)
- [Meld een probleem](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/issues)
- [NED API-documentatie](https://ned.nl/nl/api)
- [Home Assistant](https://www.home-assistant.io/)
