---
name: ci-workflow-maintenance
description: "Design, repair and maintain GitHub Actions, lockfiles, dependency audits and forward compatibility workflows."
---

# Zelfstandig CI/CD-onderhoud

Lees eerst [AGENTS.md](../../../AGENTS.md), [AI_POLICY.md](../../../AI_POLICY.md), [home-assistant.md](../../../home-assistant.md) en de relevante delen van het [integratieplan](../../../docs/INTEGRATION_PLAN.md). Deze skill verleent geen extra rechten en vervangt geen actuele primaire bronnen.

## Werkwijze

Volg de verplichte [latest-stable-regel](../../../AGENTS.md#41-home-assistant-versiebeleid): controleer vóór iedere ontwikkeltaak en vóór oplevering de actuele Core-stablefeed en release-tag. Bij afwijking eerst de gekoppelde Core/testplugin/Python-baseline gecontroleerd upgraden, lock en documentatie synchroniseren en alle toepasselijke CI- en runtimepoorten verifiëren. Bij blokkades geen stilzwijgende terugval of onbewezen compatibiliteitsclaim.

1. Inspecteer bestaande workflows, pyproject.toml, .python-version, hacs.json en recente relevante GitHub Actions-logs. Onderscheid echte fouten van uitgestelde controles.
2. Kies de kleinste nuttige automatisering. Vermijd dubbele runs en dummy-success. Pin third-party actions op geverifieerde SHA's, minimale rechten, begrensde looptijd en geen secrets in gewone PR-CI.
3. Bewaak de productie-baseline en uv-lockfile. Houd de experimentele next-Python-job gescheiden en niet-blokkerend. Controleer upstream stable en Core-versiebeleid.
4. Valideer YAML, expressions en scripts met beschikbare tooling; test relevante succes- en foutpaden. Voer actionlint uit indien beschikbaar.
5. Controleer daadwerkelijke CI-jobstappen en artifacts. Review lockfile-kandidaten vóór commit. Verlaag geen kwaliteitsdrempels, wijzig geen repositoryrechten en publiceer niets zonder toestemming.
6. Actualiseer workflowdocumentatie en roadmap; rapporteer ontbrekende prerequisites, failures en openstaande uitvoeringen.

## Dependabot: test de bestaande beleidslogica

Gebruik [scripts/test_dependabot_automerge.sh](../../../scripts/test_dependabot_automerge.sh) en de baseline-CI voor synthetische classificatie- en mergescenario's. Test de daadwerkelijke inline Bash-stappen met echte jq-filters en een gemockte gh, niet een tweede beleidsimplementatie. Laat de subprocessomgeving geen credentials erven; gebruik een beperkte PATH, gesimuleerde sleep en een merge-spy. Controleer positieve en negatieve uitkomsten, exacte revisie en verplichte checks. De test bewijst geen native GitHub-expressions, metadata-action, bottrigger of server-side branchregels; houd echte end-to-end-validatie open.

## GitHub Pages: publicatie en bereikbaarheid afzonderlijk bewijzen

Een groene build, artifact-upload en deploy bewijzen niet zelfstandig publieke bereikbaarheid. Gebruik de [Pages-workflow](../../../.github/workflows/pages.yaml) met een afzonderlijke verify-public-site-job na een geslaagde deployment, zonder checkout, secrets of tokenrechten. Controleer vaste publieke HTTPS-routes, TLS, HTTP 200 en verwacht content-type; geen redirects, begrensde retries, time-outs en responsegrootte, geen responsebody in logs. Test foutpaden offline met gesimuleerde curl. Sluit initiële BL-018-validatie pas af na werkelijke publieke verificatie. [Bewezen main-run](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45490615804/job/138788056395), 24 november 2026: zeven routes HTTP 200 met verwacht content-type na geslaagde build en deploy; de lokale DNS-fout bleek geen bewijs van onbereikbaarheid. Geen claim van browserweergave of exacte inhoud op basis van status en MIME-type alleen.

## Gitleaks: veilige bronlocaties bij een falende scan (PR #39)

De [Baseline CI 45514266315](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45514266315/job/138869538851) op b520307 toont Ruff-format/lint, Pylint, strict mypy, documentatie en audit groen, maar Gitleaks drie treffers. De [gerichte diagnose 45514876918](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45514876918/job/138871614574) toont uitsluitend generic-api-key op const.py:41/42 (vaste CO2-sensoridentificaties) en sensor.py:85 (enumvergelijking); bronregels geïnspecteerd, geen credentials. De scanner rapporteert voortaan uitsluitend RuleID, File en StartLine, behoudt volledige redactie, tracked-snapshot-scope en oorspronkelijke foutstatus. Identifiers worden nu opgebouwd uit dezelfde dimensies en de enumvergelijking is expliciet; regressietest bewaakt alle acht bestaande IDs. Geen allowlist, uitzondering of lagere kwaliteitsdrempel. Herhaal de ongewijzigd strenge scan en controleer daarna alle overige verplichte stappen. Een rapport mag nooit Match, Secret, ruwe response of omliggende broninhoud afdrukken. Geen echte credentials in tests.

## Core-procesproef: verplichte startup-dependencies

[Baseline 45525779999](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45525779999/job/138908610118) op f57f2cd: 205 tests en 100% coverage; native wheelproef groen, maar normale Core 2026.11.3-start faalt zonder hass_frontend, numpy en andere standaarddependencies. [Core bootstrap](https://github.com/home-assistant/core/blob/2026.11.3/homeassistant/bootstrap.py) laadt DEFAULT_INTEGRATIONS (incl. frontend) ook zonder default_config; recovery is geen succes. Bereid de tijdelijke runtime-venv na de gelockte wheelproef voor met de vereisten uit de geïnstalleerde exacte Core-manifesten en hun dependency-/after-dependencyclosure, upstream package_constraints.txt en behoud van bestaande distributieversies. Audit de extra dependencies. Launch met no-index/offline/skip-pip, geen NED-entry; verifieer echte initialisatie, HTTP-respons, geen recovery/setupfouten en twee start/stopcycli. De herhaalde CI is het bewijs; minimale YAML is niet hetzelfde als een minimale dependencyset of volledige frontend-eigenaarstest.

De [herhaalde CI 45526697569](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45526697569/job/138911722241) toont dat combineren van de gelockte ontwikkel-venv met de upstream startup-constraints onoplosbaar is (cffi 2.1.1 versus 2.0.0). Behoud de oorspronkelijke gelockte wheelproef en maak daarna een tweede tijdelijke venv met exact Core/Python en upstream-constrainteerde startupvereisten. Audit die venv vanuit de gelockte audittool met --path; controleer pip check en de echte launcher. Geen lockfilewijziging om een afzonderlijke procesproef groen te maken. Nieuwe CI moet de oplossing bevestigen.

## Bewezen gescheiden startupomgeving

[Baseline CI 45527511010](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45527511010/job/138914399504) op 93095c8: 205/205 offline tests, 553 statements en 126 branches volledig gedekt, vijf upstream waarschuwingen; alle vier workflows geslaagd. Native wheelinstallatie, hashpreflight, negatieve manifest-/wheelproeven en twee Core-start/stopcycli met minimale localhost-configuratie en verplichte frontend geslaagd; beide omgevingen geaudit zonder bekende kwetsbaarheden. Geen NED-entry of live NED-verzoeken. Volledige default_config, browser, lokale eigenaarstest en publieke installatie blijven onbewezen. Nieuwe documentatierevisies vereisen eigen CI.

Behoud gescheiden venvs; de ontwikkellock is niet de upstream startup-lock. Geen versoepeling van constraints, audits of offline launcher.

## PyPI Trusted Publishing

Volg [de canonieke publicatieprocedure](../../../docs/PYPI_PUBLICATION.md): scheid build/autoriseer/upload, bind de toestemming aan exacte main-SHA en versie, verifieer de actuele verplichte main-CI, gebruik een beschermd owner-reviewed environment en controleer de geregistreerde approval vóór de OIDC-publishaction. Alleen de publicatiejob krijgt id-token: write; geen permanent token of automatische upload. Test de echte poort offline met synthetische API-antwoorden en houd naam/eigendom, native OIDC en publieke installatie onbewezen tot werkelijk geautoriseerd bewijs.

PyPI-review: repositoryvariabelen zijn gesnapshot bij queueing; hercontroleer een actuele SHA-intrekkingsref, laatste CI-pogingen op run_started_at, naamstatus en owner-ID/manifesthash na deployment-goedkeuring. Gebruik alleen de exacte artifactallowlist en een hash-gelockte release-toolchain; [procedure](../../../docs/PYPI_PUBLICATION.md). Geen Administration-rechten voor read-only environment-GET's. Test de werkelijke inline workflowblokken, niet een tweede implementatie.

Bij release-toolchainupdates (PR #57) zijn de directe pins in tools/pypi-validation/requirements.in canoniek; vergelijk geïnstalleerde versies exact en verifieer de backendpin in het package-pyproject. Behoud de volledige hash-lock, pip check, audits en Twine strict-check. Gebruik de regressietests in scripts/test_check_release_toolchain.py; beoordeel major-updates handmatig en verifieer upstream hashes/provenance en breaking changes. Geen hardgecodeerde tweede Twine-versie of automatische publicatie.

## Gecontroleerde lockkandidaat

Gebruik [Core lock candidate](../../../.github/workflows/core-lock.yaml) op een gecontroleerde featurebranch. Controleer stable, tag, Python en testplugin. Verifieer run-SHA, artifactdigest en SHA256 van de uitgepakte uv.lock. Vergelijk pakketwijzigingen, bronnen en hashes met de bestaande lock en PyPI. Neem pas daarna de ongewijzigde kandidaat samen met beide pins en hacs.json over. Reguliere CI controleert alleen de gecommitteerde lock.

## Importmitigatie en distributieaudit afzonderlijk bewijzen

De [diagnose van 22 december 2026](../../../docs/DEVELOPMENT.md#securityblokkade-core-2026123--22-december-2026) toont dat een upstream importredirect naar meteorjson op Core 2026.12.2 kan werken terwijl de verplichte orjson-distributie beide audits laat falen. Core 2026.12.3 behoudt deze pins en vereist ook Pillow 13.0.0. Test met [check_core_json.py](../../../scripts/check_core_json.py) in een vers proces met -I in de ontwikkel-, wheel- en startomgeving. Draai de hash-gelockte toolchainaudit als onafhankelijke stap, ook als de andere audits falen. Controleer op de exacte nieuwe baseline zowel de native importbinding als de volledige distributieaudits. Laat de acceptatiepoort gesloten zolang een audit faalt; geen uitsluiting, metadata-manipulatie of handmatige lockvervanging.

Bij een localhostdiagnose na auditweigering: vul de tijdelijke private buildcache vóór de audit, forceer UV_OFFLINE=1 voor de launcherprepare, behoud de lokale no-index/no-cache runtime-installatie en geef de originele auditstatus door. Ontbrekende cache-inhoud faalt zonder netwerkfallback. De audit moet de Core-startomgeving vóór installatie van de lokale projectwheel blijven toetsen. [Reviewherstel PR #75](../../../docs/DEVELOPMENT.md#reviewherstel-pr-75--28-december-2026); de [native hervalidatie op 729b9cc](../../../docs/DEVELOPMENT.md#native-hervalidatie-op-729b9cc--28-december-2026) bevestigt een geslaagde offline launcherprepare en twee localhost-start/stopcycli met behoud van auditexitcode 1. OS-netwerkisolatie en een native cold-cache-negatieproef blijven onbewezen.

## Abonnements-onafhankelijke securityreview

Volg de [securityreviewprocedure](../../../docs/SECURITY_REVIEW.md). Houd CodeQL Python/Actions in de bestaande vereiste baselinejob, pin de Action op geverifieerde SHA, gebruik de gekoppelde CLI en security-extended. Analyseer ook na auditfout, behoud de fatale status en vereis beide valide lege SARIF-rapporten. Geen raw uploads, suppressies, write-rechten of betaalde review. Valideer de parser via offline regressies en beide taalextracties in echte CI; geen geslaagde claim zonder bewijs.

Bij een SARIF-contractafwijking: controleer de exacte fout, gepinde Action-bron en native joblog vóór wijziging. Op b6d5fe5 bevestigt de daadwerkelijke CLI-merge dat de Action beide rapporten herkent als driver.name=CodeQL; de historische drivernaam uit de algemene CLI-documentatie faalt. Vereis de actuele exacte identiteit plus GitHub-publisher; behoud taalspecifieke metadata, nul resultaten en alle overige controles. Zie [native CI-bewijs](../../../docs/DEVELOPMENT.md#volledige-scan-en-sarif-identiteit--pr-76). Nieuwe CI blijft verplicht.

[Native acceptatie op dee4ae7](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/52194909580/job/161402988319) bevestigt exacte drivernaam en publisher voor beide rapporten, volledige taalextracties (32/32 Python, 10/10 Actions), geen diff-informed of overlayanalyse, nul resultaten en exit 0 van de poort. Beide bestaande distributieaudits falen nog met exit 1; claim daarom geen geslaagde Baseline CI of volledige releaseacceptatie. Bewijs volgt uit de runnerlog en gecontroleerde validator; ruwe SARIF niet geëxporteerd.
