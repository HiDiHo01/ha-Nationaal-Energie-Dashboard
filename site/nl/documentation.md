---
lang: nl
title: Documentatie
description: Vereisten, ontwikkelstatus en ondersteuning.
permalink: /nl/documentation/
other_lang: en
other_url: /en/documentation/
---
## Installatie en vereisten

De integratie is nog in ontwikkeling. Er is geen installeerbare release. Een beperkte lokale alpha met vijf nationale vermogenssensoren wordt ontwikkeld in [PR #39](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/pull/39). Zie de [uitvoeringsroute](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/blob/main/docs/INTEGRATION_PLAN.md#0-uitvoeringsroute-vanaf-4-december-2026) voor de resterende contract- en kwaliteitsvoorwaarden. De beoogde distributie verloopt via Home Assistant Marketplace. GPL-3.0-only is gekozen om te voldoen aan de [HACS-licentievoorwaarde](https://www.hacs.xyz/docs/publish/include/#check-license). GitHub-licentieherkenning is bevestigd; daadwerkelijke catalogustoelating blijft open. De runtime-distributiestrategie is gevalideerd met een synthetische wheel; volledige productie-installatie moet nog worden aangetoond.

## NED API-sleutel

Maak voor toekomstig gebruik een account aan bij [NED](https://ned.nl/), open Mijn account → API en genereer een persoonlijke API-sleutel. Bewaar deze veilig. Deel nooit sleutels in issues of logs.

## Status van het API-contract

De geteste nationale P0-kwartierqueries zijn structureel gevalideerd. De NED-handleiding noemt vermogen (kW), intervalenergie (kWh), CO₂-emissies (kg) en emissiefactoren (kg CO₂/kWh). NED heeft schriftelijk bevestigd dat emissies in kg CO₂, emissiefactoren in kg CO₂/kWh en ValidFrom/ValidTo altijd in UTC worden geleverd (geregistreerd op 4 december 2026). De eerder opgehaalde OpenAPI-beschrijving noemt ten onrechte ton; correctie van het schema en overige meetsemantiek blijven open. Vermogen en energie zijn niet altijd exact onderling afleidbaar. Nationale zonneproductie omvat eigen gebruik, nationale elektriciteitsvraag omvat distributieverliezen en actuele offshoredata kunnen tijdelijk uit voorspellingen bestaan. Voor lokale dagtotalen is aggregatie uit volledig gevalideerde UTC-kwartieren beoogd; API-dagaggregaten blijven uitgesloten zolang de kalenderafwijkingen openstaan. Op main is de integratie nog niet geïmplementeerd. Zie het [contractonderzoek](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/blob/main/docs/API_REFERENCE.md).

## Prioritaire sensoren

De eerste acht prioritaire nationale sensoren zijn CO₂-intensiteit, CO₂-intensiteit voorspelling, aandeel hernieuwbare elektriciteitsproductie, zon, wind op land, wind op zee, totaal elektriciteitsverbruik en totale elektriciteitsproductie. Dit is geplande functionaliteit. Het hernieuwbare aandeel wordt een herkenbaar gelabelde schatting op basis van zon, wind, bijstook van biomassa en 53% van de afvalelektriciteit (voorlopige CBS-jaarfactor 2025); overige gemengde bronnen zijn niet inbegrepen. De zes gebruikte datasets moeten eerst contractueel en gezamenlijk worden gevalideerd; BL-003 blijft open.

## Meer informatie

- [Nederlandse projectdocumentatie](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/blob/main/README.md)
- [Changelog](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/blob/main/CHANGELOG.md)
- [Meld een probleem](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/issues)
- [NED API-documentatie](https://ned.nl/nl/api)
- [Home Assistant](https://www.home-assistant.io/)
