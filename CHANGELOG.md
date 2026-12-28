# Changelog / Wijzigingen

## Unreleased

### Nederlands

- Abonnements-onafhankelijke securityreview: CodeQL Python en GitHub Actions security-extended met fail-closed SARIF-poort toegevoegd aan Baseline CI; inhoudelijke commitgebonden beoordeling verplicht, afzonderlijke Codex Security Review indien kosteloos beschikbaar. Bestaande audits en vrijgavepoorten ongewijzigd; native CodeQL/SARIF-validatie op dee4ae7 geslaagd, distributieaudits blijven geblokkeerd.

- Reviewherstel PR #75: de launcherprepare na de startomgevingsaudit gebruikt uitsluitend een vooraf gevulde private uv-buildcache in offline modus. De audit blijft fataal; de dubbele documentdatum en ontbrekende NL/EN-alphalinks zijn gecorrigeerd. Nieuwe CI vereist.

- Core, pytest-homeassistant en het HACS-minimum bijgewerkt naar 2026.12.3. De afzonderlijke lockworkflow levert een controleerbare uv.lock. CI verifieert de native meteorjson-binding. De audits blokkeren vrijgave vanwege orjson en Pillow.
- De integratie heeft een eigen pictogram in twee resoluties en staat in de categorie Energie.

- Twine 7.0.0 in de afzonderlijke release-toolchain; exacte geïnstalleerde toolversies gecontroleerd tegen de canonieke directe pins en backendmetadata, met regressietests. Hash-lock en publicatiepoorten behouden; geen runtimewijziging of upload.

- Verplichte ontwikkelregel: altijd ontwikkelen voor de nieuwste officieel stabiele Home Assistant Core-release, met baselinecontrole vóór iedere ontwikkeltaak en oplevering, gecontroleerde gekoppelde upgrades en behoud van alle kwaliteits- en publicatiepoorten.

- De historische kandidaat 2026.12.1 uit PR #62 gebruikte eveneens Python 3.14.10 met minimum 3.14.2.

- Beveiligingsreview PyPI: actuele intrekkingsref, hervalidatie van CI en naamstatus, numerieke eigenaar-ID, hashgebonden deployment-goedkeuring, strikte artifactallowlist en hash-gelockte buildtoolchain. Geen publicatie of fasevrijgave.

- PyPI-publicatievoorbereiding voor de zelfstandige ned-api-alpha: wheel/sdist-metadata, README, licentie, onafhankelijke installatie en gesloten Trusted Publishing-workflow. Geen upload, runtimewijziging of fasevrijgave.

- 9 december 2026: aanvullende schriftelijke NED-contractbevestiging (percentage, directe CO₂-formule en factor 0/null, UTC/DST, halfopen intervallen, uuractualisatie zonder SLA, revisies en quota). Offline contractdiagnostiek en regressies uitgebreid; vijf actieve sensoren, requestbudget en fasepoorten ongewijzigd. Geen nieuwe live-probe of release.

- Tweetalige zelfstandige Python-packagehandleiding toegevoegd voor lokale wheelinstallatie, offline importcontrole, begrensd gebruiksvoorbeeld en API-beperkingen. Geen runtimewijziging, live test of publicatie.

- AI-gegenereerd dashboardconcept met fictieve waarden toegevoegd aan beide README-versies; geen nieuwe functionaliteit of releaseclaim.

- Uitvoeringsroute geactualiseerd met branchgebonden CI-bewijs van PR #39/#46, vijf actieve alpha-sensoren en drie gereserveerde sensoren, contractafhankelijkheden, native Core-lifecycle, forecast/historie en Platinum-/distributiepoorten. Geen nieuwe implementatie, contractvrijgave of publicatie.

- Schriftelijke NED-bevestiging geregistreerd: emission in kg CO₂, emissionfactor in kg CO₂/kWh en ValidFrom/ValidTo altijd UTC. SEM-002 gedeeltelijk opgelost; resterende contractvragen en fasepoorten blijven open. De NED-velddefinities voor capacity, volume en percentage opnieuw gecontroleerd; ratio-interpretatie onderbouwd, universele schaal en SEM-001 blijven open. Ook de API-handleiding opnieuw gecontroleerd voor datumfilters, UTC, collectiewaarden, authenticatie en revisies. Datasetbetekenis, modelherkomst en revisiebeperkingen verduidelijkt. Contractdocumentatie, skills en tweetalige gebruikersdocumentatie gesynchroniseerd; geen runtimewijziging of live API-test.

- 4 december 2026: NED bevestigt (door de eigenaar aangeleverde reactie, 4 december 2026) emission in kg CO₂, emissionfactor in kg CO₂/kWh en validfrom/validto in UTC. De eerder vastgestelde OpenAPI-omschrijving in ton blijft een documentatieafwijking; afronding, mixbetekenis en overige contractvragen blijven open. [Baseline CI 45527511010](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45527511010/job/138914399504) op 93095c8: 205/205 offline tests, 553 statements en 126 branches volledig gedekt, vijf upstream waarschuwingen; alle vier workflows geslaagd. Native wheelinstallatie, hashpreflight, negatieve manifest-/wheelproeven en twee Core-start/stopcycli met minimale localhost-configuratie en verplichte frontend geslaagd; beide omgevingen geaudit zonder bekende kwetsbaarheden. Geen NED-entry of live NED-verzoeken. Volledige default_config, browser, lokale eigenaarstest en publieke installatie blijven onbewezen. Nieuwe documentatierevisies vereisen eigen CI.

- R39-09–12 en CodeRabbit: periodieke polling uitsluitend voor actieve entity-contexten (eerste refresh alle vijf), halfopen 30-minutenvenster, geen herstelmelding zonder vers gesloten kwartier; alle actieve datasets zonder bruikbare waarde geven een updatefout en bij setup een native retry. HTTP asctime-date wordt als UTC verwerkt volgens RFC 9110 §5.6.7. De launcherproef gebruikt een tijdelijke venv met minimale localhost-HTTP-configuratie, geen NED-entry of sleutel; volledige frontend- en eigenaarstest blijven open.

- R39-01–08: status-first foutafhandeling, Retry-After, per-attempt limiter, gedeeltelijke datasetbeschikbaarheid, ontvangsttijd en gesloten-intervalbeleid, één actieve coordinator, native lifecycle-tests, gecontroleerde lokale launcher en Quality Scale-matrix. Definitieve CI nog vereist; geen live NED-probes of publicatie.

- Beperkte lokale alpha 0.1.0a1: echte sleutelvalidatie en vijf nationale vermogensdatasets, strikte UTC-kwartierparser, gedeeld proceslokaal verzoekbudget, exact gepinde lokale wheel en regressietests. Geen nieuwe live tests of packagepublicatie; CO₂, forecast en hernieuwbaar aandeel blijven gereserveerd. Nieuwe CI moet nog worden bevestigd.

- Config Flow-adapter gekoppeld aan de echte authenticatieclient achter de bestaande gesloten vrijgavecontrole; uitgebreide offline regressietests. Gitleaks rapporteert alleen regel-ID en bronlocatie bij een fout; sensor-ID-opbouw behoudt identiteit, zonder scanuitzonderingen. Definitieve CI nog niet bevestigd.

- AUTH-001–005: drie handmatig gerapporteerde observaties vastgelegd, conceptmapping 401/403, NL/EN-foutmeldingen en synthetische regressietests toegevoegd; autorisatie blijft open, geen live koppeling of fasevrijgave. Eerdere Ruff/Pylint-bevindingen aangepakt; CI nog niet bevestigd.

- Offline ontwikkelconcept voor de acht sensoren, gemaskeerde Config Flow, vertalingen, en een begrensde afzonderlijke authenticatieclient; synthetische tests toegevoegd, CI en runtimevalidatie niet bevestigd. Geen live koppeling, fasevrijgave of publicatie.

- Acht prioritaire nationale sensoren vastgelegd; CO₂-forecast volgt fase 4 en het geschatte hernieuwbare elektriciteitsaandeel krijgt een expliciete rekenmethode met voorlopige CBS-afvalfactor 0.53 en vereist aanvullende contractvalidatie. Geen sensorimplementatie of wijziging van de fasepoorten.

- Contractonafhankelijke asynchrone HTTPS-transportlaag met sessie-injectie, responslimiet, time-outs en geschoonde exceptions; 38 nieuwe synthetische tests. NED-specifieke verwerking blijft geblokkeerd door BL-003.

- Beperkte fase 1 gestart op eigenaarsbesluit: zelfstandige packagebasis, getypeerde exception-hiërarchie en eerste synthetische tests; BL-003 blijft open. Wheel- en kwaliteitsvalidatie op de productie-baseline volgt via CI.

- Openbare documentatie in beide talen afgestemd op de waargenomen kwartiercontracten, de onbevestigde emissie-eenheid en de uitsluiting van upstream-dagaggregaten.

- Gerichte dagaggregatieprobe voor TZ-002/TZ-003 met twee vaste aanvragen, intervalduur en afzonderlijke grensafwijkingen; beide afwijkingen live bevestigd, oorzaakanalyse blijft open.

- Nationale P0-datasets en paginering live gevalideerd voor de geteste queries; NL-kwartierdekking voor historische zon bevestigd, afwijkende recordtijdzone en twee dagaggregatie-afwijkingen vastgelegd. Verdere contractvalidatie blijft open.

- Tweetalige projectsite gemigreerd naar Jekyll met gedeelde layouts, gelockte gems en gecontroleerde Pages-deployment.

- Eerste geauthenticeerde NED-contractobservaties geslaagd via de beveiligde opt-in workflow; OpenAPI-veldtypeverschillen vastgelegd. Volledige contractvalidatie blijft open.

- Repositoryfundament, technische ontwikkelrichtlijnen en autonome documentatie- en skillonderhoudsregels.
- Gelockte Python-ontwikkelomgeving, pre-commit, VS Code, Baseline CI en dependency-audits.
- Branchbescherming en gecontroleerde Dependabot-auto-merge; echte botmergevalidatie staat nog open.
- Nederlands en Engels als verplichte gebruikerstalen, beide README-versies en automatische documentatie- en vertaalcontroles.
- Marketplace als beoogd distributiekanaal; GPL-3.0-only gekozen om aan de OSI-licentievoorwaarde te voldoen. GitHub-herkenning bevestigd; catalogustoelating blijft open.
- Synthetische runtime-wheel via native Home Assistant requirements-manager gevalideerd; initiële ADR's vastgelegd. Volledige installatie blijft open.
- Beperkte gebruikstoestemming vervangen door GPL-3.0-only; country NL toegevoegd aan hacs.json.
- Nog geen installeerbare productie-integratie of publieke release.

### English

- Subscription-independent security review: added CodeQL Python and GitHub Actions security-extended with a fail-closed SARIF gate to Baseline CI; commit-specific review required, separate Codex Security Review when available without extra cost. Existing audits and release gates unchanged; native CodeQL/SARIF validation on dee4ae7 passed, distribution audits remain blocked.

- PR #75 review remediation: launcher preparation after the startup audit uses only a pre-populated private uv build cache in offline mode. The audit remains fatal; corrected duplicate document dates and missing NL/EN alpha links. New CI evidence required.

- Updated Core, pytest-homeassistant and HACS metadata to 2026.12.3. A separate workflow generates uv.lock for review. CI verifies the native meteorjson binding. The orjson and Pillow audits block clearance.
- The integration includes an original icon in two resolutions and declares the Energy category.

- Twine 7.0.0 in the separate release toolchain; verify exact installed tool versions against canonical direct pins and backend metadata, with regression tests. Retain the hash lock and publication gates; no runtime change or upload.

- Mandatory development rule: always target the latest officially stable Home Assistant Core release, checking the baseline before every development task and delivery, upgrading coupled dependencies under review, and retaining all quality and publication gates.

- The earlier 2026.12.1 candidate in PR #62 also used Python 3.14.10 with a minimum of 3.14.2.

- PyPI security review: live revocation ref, CI and name revalidation, numeric owner ID, hash-bound deployment approval, strict artifact allowlist and hash-locked build tooling. No publication or phase acceptance.

- Prepared PyPI publishing for the independent ned-api alpha: wheel/sdist metadata, README, license, isolated installation and a closed Trusted Publishing workflow. No upload, runtime change or phase acceptance.

- 9 December 2026: additional written NED contract confirmation (percentage, direct CO₂ formula and zero/null factor, UTC/DST, half-open intervals, hourly refresh without SLA, revisions and quota). Offline contract diagnostics and regression cases extended; five active sensors, request budget and phase gates unchanged. No new live probe or release.

- Added bilingual standalone Python package guides for local wheel installation, offline import check, bounded usage example and API limitations. No runtime change, live test or publication.

- Added an AI-generated dashboard concept with fictional values to both README versions; no new functionality or release claim.

- Updated the implementation roadmap with branch-specific CI evidence for PR #39/#46, five active alpha sensors and three reserved sensors, contract dependencies, native Core lifecycle, forecasts/history and Platinum/distribution gates. No new implementation, contract authorization or publication.

- Recorded written NED confirmation: emission in kg CO₂, emissionfactor in kg CO₂/kWh and ValidFrom/ValidTo always in UTC. SEM-002 partially resolved; remaining contract questions and phase gates stay open. Rechecked NED field definitions for capacity, volume and percentage; ratio interpretation supported, universal scale and SEM-001 remain unresolved. Also rechecked the API manual for date filters, UTC, collection values, authentication and revisions. Clarified dataset meaning, model provenance and revision limitations. Contract documentation, skills and bilingual user documentation synchronized; no runtime change or live API test.

- 4 December 2026: NED confirms (supplier reply supplied by the owner, 4 December 2026) emission in kg CO₂, emissionfactor in kg CO₂/kWh and validfrom/validto in UTC. The previously observed OpenAPI description in tonnes remains a documentation discrepancy; rounding, mix semantics and other contract questions remain open. [Baseline CI 45527511010](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45527511010/job/138914399504) on 93095c8: 205/205 offline tests, all 553 statements and 126 branches covered, five upstream warnings; all four workflows passed. Native wheel installation, hash preflight, negative manifest/wheel checks and two Core start/stop cycles with minimal localhost configuration and mandatory frontend passed; both environments audited without known vulnerabilities. No NED entry or live NED requests. Full default_config, browser, local owner testing and public installation remain unverified. New documentation revisions require their own CI.

- R39-09–12 and CodeRabbit: periodic polling only for active entity contexts (first refresh all five), half-open 30-minute freshness window, no recovery message without a fresh closed quarter; all active datasets lacking usable readings fail the update and trigger native setup retry. HTTP asctime-date is interpreted as UTC per RFC 9110 section 5.6.7. The launcher probe uses a temporary venv and minimal localhost HTTP configuration, no NED entry or key; full frontend and owner testing remain open.

- R39-01–08: status-first error handling, Retry-After, per-attempt limiter, partial dataset availability, receipt timestamp and closed-interval policy, single active coordinator, native lifecycle tests, controlled local launcher and Quality Scale matrix. Final CI required; no live NED probes or publication.

- Limited local alpha 0.1.0a1: real credential validation and five national power datasets, strict UTC quarter parser, shared process-local request budget, exact local wheel pin and regression tests. No new live tests or package publication; CO₂, forecast and renewable share remain reserved. New CI remains to be verified.

- Connect the Config Flow adapter to the actual authentication client behind the existing closed release guard; expanded offline regression tests. Gitleaks reports only rule ID and source location on failure; sensor identifiers retain identity without scan exclusions. Final CI unconfirmed.

- AUTH-001–005: record three manually reported observations, draft 401/403 mapping, NL/EN errors and synthetic regression tests; permission semantics remain open, no live connection or phase acceptance. Addressed previous Ruff/Pylint findings; CI unconfirmed.

- Offline development draft for the eight sensors, masked Config Flow, translations, and a bounded independent authentication client; synthetic tests added, CI and runtime validation unconfirmed. No live connection, phase acceptance or publication.

- Eight priority national sensors specified; the CO₂ forecast follows phase 4 and estimated renewable electricity share has an explicit formula with provisional CBS waste factor 0.53 and requires additional contract validation. No sensor implementation or change to the phase gates.

- Contract-independent asynchronous HTTPS transport with session injection, response size limit, timeouts and sanitized exceptions; 38 new synthetic tests. NED-specific processing remains blocked by BL-003.

- Partial phase 1 started by owner decision: independent package foundation, typed exception hierarchy and initial synthetic tests; BL-003 remains open. Wheel and quality validation on the production baseline is pending CI.

- Public documentation in both languages aligned with observed quarter-hour contracts, the unconfirmed emission unit and exclusion of upstream daily aggregates.

- Focused daily aggregation probe for TZ-002/TZ-003 with two fixed requests, interval duration and separate boundary offsets; both deviations confirmed live, root cause remains unresolved.

- National P0 datasets and pagination validated live for the tested queries; Dutch quarter-hour coverage for historical solar data confirmed, differing record timezone and two daily aggregation discrepancies documented. Further contract validation remains pending.

- Bilingual project site migrated to Jekyll with shared layouts, locked gems and guarded Pages deployment.

- Initial authenticated NED contract observations passed through the secured opt-in workflow; OpenAPI field type differences documented. Full contract validation remains open.

- Repository foundation, technical development guidelines and autonomous documentation and skill maintenance rules.
- Locked Python development environment, pre-commit, VS Code, baseline CI and dependency audits.
- Branch protection and guarded Dependabot auto-merge; real bot merge validation remains open.
- Dutch and English as required user languages, both README versions and automated documentation and translation checks.
- Marketplace as the intended distribution channel; GPL-3.0-only chosen to meet the OSI license requirement. GitHub detection confirmed; catalog admission remains pending.
- Synthetic runtime wheel validated through the native Home Assistant requirements manager; initial ADRs recorded. Full installation remains pending.
- Limited usage permission replaced by GPL-3.0-only; country NL added to hacs.json.
- No installable production integration or public release yet.
