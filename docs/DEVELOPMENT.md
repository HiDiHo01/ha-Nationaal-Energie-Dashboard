# Ontwikkeling

Lees eerst [AGENTS.md](../AGENTS.md), [AI_POLICY.md](../AI_POLICY.md) en het [integratieplan](INTEGRATION_PLAN.md). Gebruik de Python-versie van de vastgelegde stabiele Home Assistant Core-baseline.

## Skills en Home Assistant-referentie

Lees [home-assistant.md](../home-assistant.md) bij Home Assistant-werkzaamheden. Gebruik de relevante [repositoryskills](../.agents/skills/README.md) door hun SKILL.md te lezen; Codex-omgevingen die repositoryskills ondersteunen kunnen ze ook automatisch ontdekken. Onderhoud beide proactief volgens AGENTS.md §1.1. De initiële skillstructuur is documentatie; daadwerkelijke selectie en effectiviteit in implementatietaken moeten nog worden geverifieerd.

Automatische skillactivatie is standaard: native impliciete selectie waar ondersteund, anders zelfstandige selectie via de skill-index. Zie de [optionele activatie-evaluaties](../.agents/skills/ACTIVATION_EVALS.md). De runner is met een gesimuleerde CLI gecontroleerd, niet met een echte Codex-sessie. Metadata en directe selectie zijn geen native tracebewijs. Op 24 november 2026 heeft de eigenaar BL-012 en BL-013 ingetrokken: geen afzonderlijke Codex CLI-omgeving en geen verplichte native evaluaties of bijbehorende fase- of releasepoort. Gebruik directe skillselectie, metadatavalidatie en reguliere kwaliteitscontroles; behoud de runner en scenario's voor eventueel vrijwillig gebruik na nieuwe expliciete toestemming. Alle overige acceptatiecriteria blijven gelden.

## Compatibiliteitsbaseline

Volg [AGENTS.md §4.1](../AGENTS.md#41-home-assistant-versiebeleid): ontwikkel altijd voor de nieuwste officieel stabiele Core-release, inclusief patchnummer. Controleer vóór iedere ontwikkeltaak en vóór oplevering de officiële stablefeed en release-tag. Bij afwijking: eerst de gekoppelde Core/Python/testplugin-baseline, lock, HACS-metadata en documentatie gecontroleerd bijwerken en valideren; bij ontbrekend bewijs afhankelijke werkzaamheden blokkeren. Geen automatische publicatie, merge of wijziging van historische releases.

Kandidaat-minimumversie 2026.12.3, met [openstaande beveiligingsmeldingen](#securityblokkade-core-2026123--22-december-2026). Deze versie is vastgepind in de ontwikkel- en testomgeving. De Python-doelversie volgt de major.minor-versie die de nieuwste stabiele Home Assistant Core-release gebruikt. Controleer bij het vaststellen van de Core-baseline de officiële release-tag: pyproject.toml (requires-python en toolversies) en .python-version (exacte ontwikkelversie). Neem de officiële minimale Python-versie over en pin de ontwikkelomgeving op de bijbehorende exacte Python-versie. Gebruik dezelfde major.minor-versie voor Ruff, Pylint, mypy en CI. Herbeoordeel deze waarden bij aanvang van iedere ontwikkeltaak en bij iedere wijziging van de stabiele Core-versie; pas oudere gepubliceerde releases niet met terugwerkende kracht aan. Kies nooit zelfstandig een nieuwere Python-generatie dan de vastgelegde Core-baseline.

Baseline 24 november 2026: Home Assistant Core 2026.11.3, Python 3.14, upstream requires-python >=3.14.2 en ontwikkelversie 3.14.10. Bronnen: [Core pyproject.toml](https://github.com/home-assistant/core/blob/2026.11.3/pyproject.toml) en [Core .python-version](https://github.com/home-assistant/core/blob/2026.11.3/.python-version).

De repository bevat een .python-version met de exacte ontwikkelpin. Verifieer compatibiliteit van runtime en testdependencies voordat de tooling als gereed wordt gemarkeerd.

## Centrale tooling

[pyproject.toml](../pyproject.toml) bevat de projectmetadata, dev-dependencygroep en configuratie voor Ruff, Pylint, strict mypy, pytest en coverage. De root is een ontwikkelworkspace, geen distributiepackage. Versie 0.0.0 is uitsluitend de metadata van de nog niet uitgebrachte workspace. De [API-library](../packages/ned-api/pyproject.toml) heeft onafhankelijke buildmetadata. De [synthetische runtime-wheelproef](../scripts/check_runtime_distribution.sh) is geslaagd in [Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45482964831/job/138760699296) op Core 2026.11.3/Python 3.14.10. Draai de proef op de exacte baseline met `bash scripts/check_runtime_distribution.sh`; de tijdelijke wheelhouse wordt zonder publicatie via de native installer gebruikt. Zie [ADR-003](ARCHITECTURE.md#adr-003--zelfstandige-wheel-via-native-requirements). Dit is geen volledige integratie-installatie.

De officiële [pytest-homeassistant 2026.12.3](https://pypi.org/project/pytest-homeassistant/2026.12.3/) vereist dezelfde Core-versie. Gebruik Python 3.14.10 en uv 0.13.9 met de gecommitteerde [uv.lock](../uv.lock). Installeer geen aanvullende pytest-homeassistant-custom-component.

Voer de controles uit vanuit de gelockte ontwikkelomgeving.

```bash
ruff format --check .
ruff check .
pylint custom_components/nationaal_energie_dashboard
pylint packages/ned-api/src/ned_api
mypy
pytest --cov --cov-branch --cov-report=term-missing
pip-audit
```

De coverage-drempel bedraagt 95% voor de gecombineerde lijn- en branchdekking; de afzonderlijke branch- en modulecoverage-doelen uit het integratieplan worden aanvullend in CI bewaakt. Live contracttests zijn standaard uitgesloten. Gebruik uitsluitend voor een geautoriseerde live test `pytest -m live_api` met veilig geïnjecteerde credentials.

De integratietests staan onder tests/integration en de zelfstandige clienttests onder tests/api. De pre-commit-hooks controleren ook de onderhoudsscripts en hun unittests.

De volledige validatie omvat daarnaast de native wheel- en procesproeven, de drie afzonderlijke audits, Hassfest, Marketplace-validatie en packagevoorbereiding.

## Pre-commit en VS Code

Installeer Git, uv volgens de vastgelegde toolpin en Bash (op Windows: Git Bash of WSL). Gebruik vanuit de repository-root:

```bash
uv sync --locked
uv run --locked pre-commit install --install-hooks
uv run --locked pre-commit validate-config
uv run --locked pre-commit run --all-files
```

De eerste hookinstallatie vereist internettoegang voor de vastgepinde externe hookrepositories en hun Python-/Go-builddependencies. De root-tools komen uit uv.lock; externe hooks hebben eigen geïsoleerde omgevingen en SHA-pins. De hooks controleren JSON, YAML, TOML inclusief uv.lock, mergeconflicten, hoofdletterconflicten, regeleinden, private keys, credentialbestandsnamen, secrets in de Git-index en de lockfile. Gitleaks redigeert alle gevonden secrets en scant niet de lokale werkboom, .venv of ongevolgde bestanden. Geen volledige historiescan of garantie op afwezigheid van secrets. Los findings op; voeg geen generieke uitzonderingen toe. Ruff, Pylint en strict mypy gebruiken pyproject.toml en de gelockte tools; ze draaien zodra passende Python-broncode bestaat. Baseline CI voert dezelfde hooks uit en bewaakt daarnaast de bestaande offline tests, coverage en dependency-audit. De pre-commit-checks veranderen bestanden niet automatisch.

Open de repository-root in VS Code, installeer de aanbevolen extensies via het Extensions-paneel en selecteer de interpreter in .venv indien een eerder gekozen interpreter blijft staan. [Workspace-instellingen](../.vscode/settings.json) gebruiken de virtuele omgeving, Ruff-formattering en pytest. [Taken](../.vscode/tasks.json) bieden synchronisatie, hookinstallatie, controles, offline tests en audit via uv. Extensies kunnen eigen gebundelde tools gebruiken wanneer de omgeving ontbreekt; de gelockte CLI en CI zijn daarom leidend. De taken voor inhoudelijke tests zijn pas toepasbaar zodra tests bestaan. De instellingen zijn als JSON gecontroleerd; de grafische VS Code-omgeving is hier niet beschikbaar. [Baseline CI-run 45462898030](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45462898030) bevestigt dat pre-commit validate-config en pre-commit run --all-files met pre-commit 4.7.0 en de exacte baseline slagen: negen hooks geslaagd, zes zonder toepasselijke bestanden overgeslagen. De volledige broncodegebonden lint-, type- en testvalidatie blijft open.

## Autonoom documentatie- en taalbeheer

Volg AGENTS.md: actualiseer geraakte documentatie in dezelfde PR, inclusief [Nederlandse README](../README.md), [English README](../README.en.md), [changelog](../CHANGELOG.md), backlog, plan en relevante technische referenties. Voor nieuwe gebruikershandleidingen gebruik je gelijknamige bestanden onder docs/user/nl en docs/user/en. Beide talen moeten inhoudelijk gelijkwaardig zijn. [LICENSE](../LICENSE) blijft de canonieke licentietekst; USAGE_TERMS.md is uitsluitend een toelichting.

De [validator](../scripts/check_project_docs.py) controleert gevolgde Markdown-bestandslinks (inline en referentiedefinities, buiten eenvoudige codeblokken), documentparen en, zodra een manifest of vertaalbestand bestaat, complete niet-lege NL/EN-vertalingen met gelijke keys en placeholders. Hij verwerpt dubbele JSON-keys en niet-opgeloste Core-vertaalreferenties. Dit is een offline structurele controle, geen volledige Markdown-parser, anchorcontrole, externe linkcheck of vertaalreview. Controleer die onderdelen bij relevante wijzigingen aanvullend. Maak geen lege vertaalbestanden om CI te laten slagen.

Voer lokaal uit:

```bash
uv run --locked python scripts/check_project_docs.py
uv run --locked python -m unittest discover -s scripts -t .
uv run --locked pylint scripts
uv run --locked mypy scripts
```

Deze controles draaien ook via pre-commit in Baseline CI. De maintenance-tests zijn onafhankelijk van Home Assistant en veranderen de bestaande integratiecoveragepoort niet. Native taalgedrag en daadwerkelijke vertalingen worden in de implementatiefasen getest. De elf regressietests zijn lokaal geslaagd op Python 3.13.5 en in de eerste Baseline CI-run op de exacte baseline, waarin documentatiecontrole en strict mypy ook slagen. Ruff/Pylint vonden drie herstelbare punten; de herhaalde kwaliteitscontrole blijft open.

## Forward Compatibility Testing

- De Home Assistant/Python-baseline blijft leidend voor productiecode, linting, strict typing, volledige integratietests en de verplichte coveragepoorten.
- Onderhoud de afzonderlijke workflow python-next-smoke.yaml voor de eerstvolgende Python-major.minor-generatie (momenteel 3.15, productie 3.14). Deze experimentele job is niet releaseblokkerend (continue-on-error: true); failures blijven zichtbaar in de jobdetails. Bij een Core/Python-upgrade schuift de experimentele versie mee. Introduceer geen next-only syntax in productiecode.
- Draai op push, pull request en workflow_dispatch met alleen contents: read, zonder API-secrets of installatie van Home Assistant/het root-dev-dependencygroup.
- Controleer de volgende-versierelatie met .python-version, compileer aanwezige Python-bronnen, installeer de zelfstandige ned_api-library vanuit packages/ned-api, voer pip check en een import uit en draai offline tests/api zonder de root-coveragepoort.
- Voeg in fase 1 een zelfstandige test-extra toe aan packages/ned-api/pyproject.toml (pytest, pytest-asyncio en alle vereiste API-testdependencies, geen Home Assistant). API-tests en fixtures zijn onafhankelijk van Home Assistant; plaats noodzakelijke conftest-fixtures onder tests/api. Sluit live_api-tests uit.
- Zolang broncode of tests ontbreken, rapporteert de workflow expliciet welke controles niet zijn uitgevoerd. Een groene experimentele job is geen bewijs van volledige runtimecompatibiliteit of Platinum.

De workflow is opgeslagen in [python-next-smoke.yaml](../.github/workflows/python-next-smoke.yaml). YAML-structuur en Bash-syntaxis zijn lokaal gecontroleerd; de no-source-paden, succesvolle en mislukte syntaxcompilatie en afwijzing van een verkeerde versiebaseline zijn met synthetische bestanden en Python 3.13.5 getest. Dit is geen uitvoering op Python 3.15. De GitHub Actions-run is geslaagd; de librarytests blijven open tot de API-library bestaat.

## GitHub Actions

- Baseline CI (ci.yaml) installeert de exacte .python-version, controleert de Core- en toolversies, gebruikt uv 0.13.9 en valideert dependencies. De gecommitteerde uv.lock is verplicht; CI voert uv lock --check en uv sync --locked uit zonder regeneratie. Voeg de zelfstandige API-library met testdependencies toe aan de gelockte ontwikkelomgeving zodra deze beschikbaar is.
- Baseline CI bewaakt Ruff, Pylint, strict mypy, offline pytest, de gecombineerde coveragepoort, de afzonderlijke totale branchcoverage en de huidige modulecategorieën. Pas de coveragecontrole aan wanneer forecastberekeningen of andere kritieke modules andere bestandsnamen krijgen. Dependency-audit draait met pip-audit; kwetsbaarheden mogen niet stilzwijgend worden onderdrukt.
- Hassfest draait automatisch zodra het manifest aanwezig is; vóór dat moment wordt de ontbrekende validatie expliciet gemeld. Handmatige Hassfest-validatie vereist een manifest. Marketplace-validatie (hacs.yaml) draait handmatig en na een geautoriseerde gepubliceerde release, zonder genegeerde HACS-checks of PR-commentaar. Een echte succesvolle validatie is vereist vóór catalogusaanmelding.
- Baseline-watch controleert dagelijks de officiële Core-stablefeed en meldt afwijkingen zonder automatisch de versiegrens te wijzigen. Een afwijking vereist een gecontroleerde baseline-upgrade volgens AGENTS.md §4.1–4.2 vóór verdere afhankelijke ontwikkeling, inclusief het upstream Python-contract. Dependabot controleert dagelijks GitHub Actions en de uv-dependencyboom (directe en indirecte dependencies, inclusief ontwikkeltools). Groepeer minor/patch-updates; beoordeel major-updates afzonderlijk. Home Assistant en pytest-homeassistant blijven gekoppeld aan de vastgelegde Core/Python-baseline en worden gezamenlijk bijgewerkt volgens §4.1–4.2. De ignore-regels gelden ook voor Dependabot-securityupdates van deze twee packages; bewaak hun kwetsbaarheden via pip-audit en upstream-beveiligingsmeldingen en behandel noodzakelijke fixes met voorrang. Houd de uv-installatieversie en andere toolpins buiten de ondersteunde manifesten actief bij; de externe pre-commit-hooks worden dagelijks door Dependabot gecontroleerd; voeg de zelfstandige API-library toe zodra haar manifest bestaat. Controleer iedere dependency-PR op herkomst, changelog, compatibiliteit, lockfile, security en toepasselijke CI. De workflow dependabot-automerge.yaml verwerkt uitsluitend geverifieerde Dependabot-minor/patchupdates voor main: geen checkout of uitvoering van PR-code, metadata en bestandscontrole met leesrechten, afzonderlijke mergejob met minimale schrijfrechten, geslaagde verplichte checks en squash-merge op de gecontroleerde head-SHA zonder bypass. Core/pytest-homeassistant, major/onbekende updates, maintainerwijzigingen, andere bestanden en de mergeworkflow zelf vereisen afzonderlijke beoordeling. Gewone workflowwijzigingen mogen alleen bestaande action-SHA's vervangen. GitHub blijft de ruleset afdwingen. De workflow gebruikt geen PAT en wacht begrensd op CI; bij failure, timeout of gewijzigde SHA wordt niet gemerged. Een GITHUB_TOKEN-merge kan opvolgende push-workflows onderdrukken; verifieer dit bij de eerste echte botmerge. Bewaar BL-017 als in uitvoering totdat echte end-to-end-validatie beschikbaar is.
- Gebruik standaard contents: read, vastgepinde action-SHA's, geen persistente checkoutcredentials en geen secrets in gewone CI. Upstream Hassfest/HACS-actions gebruiken zelf containerimages met veranderlijke tags; de action-SHA alleen maakt hun uitvoering niet volledig reproduceerbaar.
- De experimentele Python-next-job blijft afzonderlijk en niet-blokkerend. Geen automatische releases, packagepublicaties of live contractrequests. De [opt-in contractworkflow](../.github/workflows/api-contract.yaml) is voorbereid voor twee vaste dagaggregatieverzoeken in scope daily (standaard), zes tijdzoneverzoeken in scope timezone of maximaal 18 read-only requests in scope full; volg de beveiligde environment-instructies in [API_REFERENCE.md](API_REFERENCE.md). Offline unittest-tests van de probe draaien in pre-commit, zonder echte credentials of netwerk. De eigenaar heeft de beveiligde environment ingesteld en de eerste handmatige uitvoering geautoriseerd; [live-run 45469371205](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45469371205) is geslaagd. Verdere live-observaties blijven expliciet opt-in. Voeg releasevalidatie toe wanneer distributiemethode en buildvereisten beschikbaar zijn.

De vier nieuwe workflowbestanden en Dependabot-configuratie zijn lokaal als YAML geparseerd. Bash-syntaxis, ingebedde Python-syntaxis, SHA-lengtes, ontbrekende-code/lockfile-paden, Hassfest-readiness, coveragegrenzen en versieveroudering zijn met synthetische fixtures gecontroleerd op Python 3.13.5. De exacte baseline en gecommitteerde lockfile zijn op GitHub gevalideerd in [Baseline CI-run 45460571331](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45460571331). De actieve [main-ruleset](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/rules/28008175) vereist Baseline CI en hassfest vóór merge; werk via pull requests. De broncodegebonden controles zijn nog niet uitgevoerd. De eerdere [Python-next-run](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45447217991) is geslaagd; zonder API-library zijn import- en API-tests niet uitgevoerd.

## GitHub Pages

De openbare site gebruikt Jekyll 4.4.1 met Ruby 4.0.10 en Bundler 4.0.20. Gebruik site/.ruby-version, Gemfile en de gecommitteerde Gemfile.lock als bron voor de versies. De lockfile is afkomstig van [lock-resolutierun 45471790543](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45471790543) met 69 gem-checksums. Houd beide talen inhoudelijk gelijkwaardig; Markdown-pagina's onder site/nl en site/en gebruiken gedeelde layouts, includes en navigatiedata. De root is Nederlands; en.html blijft een compatibiliteitspagina.

```bash
cd site
bundle install
bundle exec jekyll serve --baseurl ""
bundle exec bundler-audit check --update
```

Installeer de vastgelegde Ruby- en Bundler-versies vooraf. CI gebruikt BUNDLE_FROZEN, controleert de lockfile, audit gems en bouwt alleen site/ met safe mode en strict front matter. De uitvoerallowlist en alle interne links worden vóór artifact-upload gecontroleerd. Externe links en browserweergave vereisen afzonderlijke controle. [Main-build en deploy](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45484299323) op 451152345dab6c498d5e958f62a868a7c5a463cf zijn geslaagd, inclusief gelockte gems, audit en exacte uitvoercontrole; [Onafhankelijke HTTPS-verificatie](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45490615804/job/138788056395) op main b6b45ba is geslaagd voor alle zeven routes op 24 november 2026. De afzonderlijke verify-public-site-job is actief voor zeven vaste publieke HTTPS-routes na een geslaagde deploy: HTTP 200 en text/html of text/css, TLS-validatie, geen redirects, begrensde retries, time-outs en responsegrootte. Geen checkout, secrets of tokenrechten. Een mislukte verificatie meldt de workflow als mislukt; zij wijzigt de reeds gepubliceerde site niet. Dit is geen hashvergelijking, browsertest of controle van externe links. De [Pages-workflow](../.github/workflows/pages.yaml) is de enige publicatieroute; de standaard root-Jekyll-workflow is vervangen. Deploy uitsluitend main naar github-pages met minimale rechten, geen NED-secret. Settings → Pages → Source: GitHub Actions; beperk de environment tot main. Dependabot controleert Bundler dagelijks; merge gem-updates pas na review en geslaagde Pages-build en verplichte CI. Geen automatische release of cataloguspublicatie.

## Dependabot offline regressies

Voer vanuit de repositoryroot `bash scripts/test_dependabot_automerge.sh` uit (Bash, awk, jq en standaard Unix-tools vereist). De baseline-CI voert hetzelfde script uit. De test gebruikt de twee inline runblokken van de daadwerkelijke [auto-mergeworkflow](../.github/workflows/dependabot-automerge.yaml), een tijdelijke map, een gesimuleerde gh en sleep, echte jq-filters en een lege overgenomen omgeving met beperkte PATH. Positieve en negatieve fixtures controleren classificatie, lockfile, actionpins, revision match, required checks en time-out zonder echte merge. Dit is geen test van GitHub-expressions, metadata-action, toegangsrechten of echte botmerge. Bij wijziging van de workflowstructuur moet de test doelgericht worden bijgewerkt.

## Beperkte fase 1

Zie [integratieplan §21.2](INTEGRATION_PLAN.md#212-fase-1--api-client) voor de expliciete vrijgave. De zelfstandige packagebasis gebruikt de eerder beproefde uv_build 0.13.9, voorlopige distributienaam ned-api, versie 0.0.0 en Python >=3.14.2. De transportlaag declareert aiohttp >=3.14.5,<4 en yarl >=1.25.1,<2; beide zitten in de bestaande root uv.lock. De onafhankelijke wheelcontrole installeert de vereiste runtime-dependencies in een schone venv met constraints uit de gelockte baseline (indexopvraag toegestaan) en vergelijkt de geïnstalleerde aiohttp-/yarl-versies. Geen Home Assistant in die venv. De test-extra gebruikt pytest en pytest-asyncio, zonder Home Assistant. Root uv.lock blijft ongewijzigd omdat de root dependencygroep deze testtools al bevat; geen workspace- of lockfilewijziging. Baseline CI bouwt en installeert de echte wheel in een afzonderlijke omgeving; Python-next test de zelfstandige extra volgens de bestaande workflow. Dependabot volgt het zelfstandige PEP 621-manifest via pip; wijzigingen buiten de bestaande auto-mergeallowlist worden handmatig beoordeeld. De pakketnaam is niet gereserveerd of gepubliceerd.

### Strict mypy tijdens gefaseerde implementatie

Gebruik `uv run --locked mypy` vanuit de repository-root. De centrale configuratie ontdekt Python-bronnen recursief vanuit de root en respecteert .gitignore voor lokale build- en ontwikkelartefacten. Dit omvat de bestaande zelfstandige library, tests en maintenancecode, en toekomstige integratiemodules zonder lege placeholdermappen expliciet als afzonderlijk doel op te geven. [Eerste PR #32-baseline](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45496510328/job/138808349344): strict mypy exitcode 2 omdat de integratiemap nog geen .py/.pyi bevat. Strict-modus en alle bestaande kwaliteitsdrempels blijven ongewijzigd. De [Python-next-job](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45496510400/job/138808349728) bevestigt installatie en negen geslaagde API-tests op Python 3.15; de baseline-pytest en wheelcontrole waren nog niet bereikt. [Herhaalde Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45497802933/job/138812806119) op herstelcommit [b5b58f2](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/commit/b5b58f25cb99c4d5af9cfc793770c4c74c38f7ce) slaagde op Core 2026.11.3/Python 3.14.10, mypy 2.4.1: strict mypy, negen API-tests (pytest 9.0.3), 100% coverage van 11 statements zonder aanwezige branches, zelfstandige typed wheelbouw en geïsoleerde installatie, 23 synthetische Dependabot-scenario's, synthetische native HA-runtimeproef en dependency-audit zonder bekende kwetsbaarheden. Vijf upstream DeprecationWarnings (Home Assistant web.Application-overerving en backoff asyncio.iscoroutinefunction); geen waarschuwingen onderdrukt. Geen bewijs van volledige integratie of toekomstige branchcoverage.

### Generieke transportlaag

NedTransport leent een vertrouwde certificaatvaliderende aiohttp-sessie en voert GET uit tegen één gevalideerde HTTPS-origin. Standaard ClientTimeout(total=15.0) en maximaal 2 MiB verzamelde responsebytes; dit zijn configureerbare interne ontwerpwaarden, geen NED-limieten. Absolute paden zonder URL-componenten, geen redirects, ssl=True, geen automatische decompressie; vraag identity-encoding aan en wijs andere Content-Encoding af. Geef status en bytes terug als immutable TransportResponse (body niet in repr), zonder statusmapping, JSON-parsing, credentials of applicatieretries. Cancellation blijft intact; transportfouten krijgen geschoonde exceptions zonder ruwe exceptionketen. De caller blijft eigenaar van de sessie en levert uitsluitend niet-gevoelige queryparameters. De wire- en TLS-werking, compressiecompatibiliteit en API-contract zijn niet live getest.

Lokale synthetische tests op Python 3.13.5/aiohttp 3.13.3/yarl 1.24.2: 47 geslaagd (9 bestaande, 38 nieuwe), 71 statements en 18 branches volledig gedekt (100%), compileall geslaagd. SHA's van de geteste bron- en testbestanden gecontroleerd tegen Git-tree. De exacte productie-baseline 3.14.10/aiohttp 3.14.5/yarl 1.25.1, gelockte Ruff/Pylint/mypy en wheelvalidatie wachten op CI. Bronnen: [aiohttp clientreferentie](https://docs.aiohttp.org/en/stable/client_reference.html), [yarl API](https://yarl.aio-libs.org/en/stable/api/), [uv constraints](https://docs.astral.sh/uv/concepts/resolution/).

### Lokale wire- en TLS-regressietests

[PR #33-baseline](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45499428326/job/138818444788) slaagt op Python 3.14.10: 47 API-tests, 70 statements en 18 branches volledig gedekt, Ruff/Pylint/strict mypy en geïsoleerde wheelinstallatie met gelockte aiohttp/yarl-versies geslaagd. PR #33 gemerged op main 2886a03c033c2ae66a5af368ec5947811e7ce216. Het verschil met 71 lokale statements komt uit de verschillende meetomgevingen; geen gemiste statements in beide rapporten.

Zeven aanvullende synthetische loopback-HTTPS-tests draaien tegen een echte aiohttp-server op 127.0.0.1 met een dynamische poort en tijdelijke zelfondertekende testcertificaten. Vertrouwde TLS en query-encoding, afwijzing van een onvertrouwd certificaat, niet-gevolgde redirect, exacte bytegrens en overschrijding, afwijzing van gzip, echte timeout en cancellation met sessiehergebruik. Sleutelbestanden worden tijdens de test gegenereerd, met beperkte rechten geschreven en na het inladen verwijderd; geen sleutel in Git of logs. Geen NED-aanvragen, externe hosts of productiecredentials. De standalone test-extra declareert cryptography >=50.0.2,<51, de versie 50.0.2 zit reeds in de rootlock; geen runtime-dependency of lockfilewijziging. Lokaal Python 3.13.5, aiohttp 3.13.3, yarl 1.24.2, cryptography 46.0.4: 54 tests geslaagd, 71 statements/18 branches volledig gedekt, compileall geslaagd. De oorspronkelijke lokale uitvoering gebruikte niet de gelockte productie-baseline; zie het hieronder vastgelegde CI-herstelbewijs. Dit is lokaal wire/TLS-bewijs voor deze testconfiguratie, geen bewijs van NED-contractgedrag of productiecertificaten.

### PR #34: gerichte loopback-socketfixture

PR #34: [eerste Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45500292620/job/138821456033) meldt 47 geslaagde tests en 14 setup-/teardownfouten bij zeven loopback-HTTPS-tests (HASocketBlockedError / the test opens sockets). [Standalone Python-next](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45500292646/job/138821456569) meldt 54 geslaagde tests. De [vastgepinde HA-plugin](https://github.com/home-assistant/core/blob/2026.11.3/packages/pytest-homeassistant/pytest_homeassistant/plugins.py) blokkeert socketcreatie per test en gebruikt zelf socket_enabled voor lokale HTTP-fixtures. De [pytest-socket 0.8.1-bron](https://github.com/miketheman/pytest-socket/blob/0.8.1/src/pytest_socket/__init__.py) bevestigt dat socket_enabled creatie herstelt, en socket_allow_hosts de connectiehost restrictief instelt. Laat alleen de local_https-fixture expliciet afhangen van socket_enabled en stel direct daarna de allowlist ["127.0.0.1"] in; geen globale uitschakeling van socketbeveiliging. De standalone test-extra declareert pytest-socket==0.8.1, reeds aanwezig in root uv.lock. TLS, zeven scenario's, assertions, productiecode en kwaliteitsdrempels ongewijzigd. [Herhaalde Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45501051151/job/138824117653) op [herstelcommit d283ad3](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/commit/d283ad3bba6b73b65dea8e42de3bf2a45c706c6d) slaagt op Core 2026.11.3/Python 3.14.10: alle 54 tests, inclusief de zeven echte lokale HTTPS-tests, 70 statements en 18 branches volledig gedekt (100%), Ruff-format, Ruff-lint, Pylint API, strict mypy, documentatievalidatie, geïsoleerde wheelinstallatie, 23 synthetische Dependabot-scenario's en dependency-audit zonder bekende kwetsbaarheden. Vijf upstream waarschuwingen blijven zichtbaar. [Herhaalde zelfstandige Python-next](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45501051016/job/138824116332) slaagt eveneens met 54 tests. Geen bewijs van live NED-contract of van algemene netwerkisolatie buiten de geteste fixture.

### Werkelijke API-wheel via native requirements

PR #34 is gemerged op main 481c9c33957e8343a77475ec5e3a305c29e06258; [laatste PR-baseline](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45501519525/job/138825768695) en [Python-next](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45501519667/job/138825769213) zijn geslaagd. De bestaande native runtimeproef bouwt naast de synthetische wheel ook de werkelijke ned-api-wheel, met de versie uit het package-manifest. Beide worden via async_process_requirements in dezelfde tijdelijke gelockte Core-venv geïnstalleerd vanuit de tijdelijke wheelhouse. Alleen de bouw- en baseline-installatiestap mogen dependencies ophalen; de native requirements-installatie blijft UV_NO_INDEX=1, UV_OFFLINE=1 en UV_NO_CACHE=1. Geen checkout-import, PYTHONPATH, productiecredentials of publicatie. Controleer afwezigheid vooraf, exacte versie, geïsoleerde import, GPL-metadata/licentiebestand, py.typed, exceptionexports, constructie van NedTransport met een geleende aiohttp-sessie zonder request, alle bestaande distributieversies ongewijzigd, uitsluitend beide verwachte nieuwe distributies en uv pip check. Behoud de bestaande zelfstandige wheelcontrole zonder Home Assistant en synthetische proef. Bash-syntaxis, beide ingesloten Python-blokken en TOML lokaal gecontroleerd op Python 3.13.5; [PR #35 Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/45502356362/job/138828614103) op 26db739 slaagt op Core 2026.11.3/Python 3.14.10: native installatie van beide wheels, geïsoleerde typed import, sessie-injectie, behoud van alle bestaande distributieversies en uv pip check (165 packages). Werkelijke wheel ned_api-0.0.0-py3-none-any.whl, SHA256 ebf07c57fe9d9e2a427fa660b9dbebcae11d73013c77c0ff5e321b55cff9303c voor deze build. 54 API-tests geslaagd, 70 statements en 18 branches volledig gedekt, dependency-audit zonder bekende kwetsbaarheden. PR #35 gemerged op main 6f0abe9a42b6a800a2d3d32d94ba913d120e59c2. Geen volledige integratieload, HACS-installatie, upgrade, verwijdering of publieke PyPI-resolutie aangetoond.

## Baselineonderhoud 9 december 2026

Core 2026.12.1 was op 9 december volgens de [stablefeed](https://version.home-assistant.io/stable.json) de nieuwste stabiele release. [upstream Core-metadata](https://github.com/home-assistant/core/blob/2026.12.1/pyproject.toml) en [.python-version](https://github.com/home-assistant/core/blob/2026.12.1/.python-version) behouden Python >=3.14.2 en 3.14.10. Core en pytest-homeassistant worden samen gepind; uv 0.13.9 blijft ongewijzigd. Reguliere lock-, test-, coverage-, security- en runtimepoorten blijven verplicht. Historische CI op 2026.11.3 is geen bewijs voor 2026.12.1. Geen wijziging van actieve sensoren, fasepoorten of publicatiemandaat.

### Dependencyreview Core 2026.12.1 — PR #62

Op 9 december 2026 zijn de lockdiff en de upstream [Core-requirements](https://github.com/home-assistant/core/blob/2026.12.1/pyproject.toml) en [testplugin-requirements](https://github.com/home-assistant/core/blob/2026.12.1/packages/pytest-homeassistant/pyproject.toml) vergeleken. Alle wijzigingen in de lock volgen de exacte upstream-pins:

| Package | Oud | Nieuw | Reden |
| --- | --- | --- | --- |
| ciso8601 | 2.3.3 | 2.4.1 | Core-pin |
| cronsim | 2.7 | 2.8 | Core-pin |
| hass-nabucasa | 2.8.1 | 2.9.1 | Core-pin |
| python-slugify | 9.1.3 | 9.2.0 | Core-pin |
| SQLAlchemy | 2.0.54 | 2.1.9 | Core-pin |
| uv | 0.13.6 | 0.13.8 | Core-packagepin, afzonderlijke CI-tool blijft 0.13.9 |
| zeroconf | 0.152.0 | 0.154.0 | Core-pin |
| pytest | 9.0.3 | 9.2.0 | Testplugin-pin binnen root-range |
| pytest-asyncio | 1.4.0 | 1.5.0 | Testplugin-pin |
| syrupy | 6.1.1 | 7.0.2 | Testplugin-pin |
| greenlet | 3.5.6 | Vervalt | SQLAlchemy 2.1 maakt asyncio-extra optioneel |

[SQLAlchemy 2.1-migratie](https://docs.sqlalchemy.org/en/21/changelog/migration_21.html) bevestigt dat greenlet niet meer standaard wordt geïnstalleerd; geen extra dependency toevoegen zonder aantoonbare noodzaak. De [pytest-changelog](https://docs.pytest.org/en/stable/changelog.html) en [pytest-asyncio-changelog](https://pytest-asyncio.readthedocs.io/en/stable/reference/changelog.html) zijn geraadpleegd; expliciete function-scope en bestaande async-tests blijven behouden. De afzonderlijke Syrupy v7-releasepagina was niet toegankelijk; upstream exacte testplugin-pin en werkelijk uitgevoerde tests zijn gecontroleerd, niet alle individuele upstream changelogs of artifactattestaties. De volledige 178-package-lock gebruikt uitsluitend PyPI en de bestaande lokale virtuele workspace; de gegenereerde lock van 620451 bytes heeft SHA256 5c662f37c998729d2ba6835e2c727b5c7b522c695cc214c64ff79c87d52f069d. [Baseline CI op 9ae32bb](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/48377736626/job/148566965202) bevestigt geïnstalleerde versies, pip check, 206 tests, 100% statement/branchcoverage, drie audits zonder bekende kwetsbaarheden, native synthetische en werkelijke wheelproeven en twee minimale localhost-Core-start/stopcycli zonder NED-entry. De audit is geen volledige supply-chain- of kwetsbaarheidsvrijgarantie; recorder/volledige default_config, browser, lokale eigenaarstest en HassWP-productie zijn niet getest. De inmiddels gewijzigde main-lock bevat regex 2026.12.6 in plaats van 2026.12.2; behoud die wijziging bij een toekomstige gecontroleerde branchesynchronisatie. Geen merge in deze opdracht; nieuwe CI op een gecombineerde revisie blijft vereist.

## Securityblokkade Core 2026.12.3 — 22 december 2026

Op 22 december was alleen de diagnose beschikbaar. De implementatie en het bewijs van 24 december staan hieronder. De officiële [stablefeed](https://version.home-assistant.io/stable.json) en [release](https://github.com/home-assistant/core/releases/tag/2026.12.3) wijzen 2026.12.3 aan. De [Core-metadata](https://github.com/home-assistant/core/blob/2026.12.3/pyproject.toml) en [.python-version](https://github.com/home-assistant/core/blob/2026.12.3/.python-version) bevestigen Python >=3.14.2 en 3.14.10. De bijpassende [pytest-homeassistant 2026.12.3](https://pypi.org/project/pytest-homeassistant/2026.12.3/) is beschikbaar. De main-revisie 2c61e668e450311cc018f254939e8a8c96b12206 pint nog Core en testplugin 2026.12.1.

De [officiële securitymelding](https://www.home-assistant.io/blog/2026/12/11/critical-security-update-in-home-assistant-2026-12-2) beschrijft de overstap op meteorjson. Core 2026.12.3 vereist echter nog steeds orjson==3.13.0, meteorjson==3.13.0 en meteorjson-orjson==0.1.0; de redirect vervangt de import, niet de distributiemetadata. De fork wordt volgens upstream onderhouden tot 31 mei 2027.

| Revisie of PR | Bewijs | Resultaat |
| --- | --- | --- |
| #69 | [Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/50424397216/job/155582276698) | Runtime- en ontwikkelaudit falen |
| #70 | [Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/50423517253/job/155579350428) | Runtime- en ontwikkelaudit falen |
| #73 | [Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/50751769705/job/156610108969) | Runtime- en ontwikkelaudit falen |
| #74 | [Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/50754699013/job/156619422217) | Ontwikkelaudit en afzonderlijke Pylint-fout; runtimeproef overgeslagen |
| b8253b848885a83b9e66ddef70854d898144ef85 (Core 2026.12.2, bestaande herstelbranch) | [Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/50453466397/job/155676675844) | Importredirect, offline tests, 553/553 statements, 126/126 branches, wheelproeven en twee minimale localhost-start/stopcycli geslaagd; beide audits falen; hash-gelockte release-toolchainaudit geslaagd |

Alle vier Dependabot-PR's en de bestaande herstelbranch rapporteren PYSEC-2026-4403, PYSEC-2026-4404, PYSEC-2026-4405 en PYSEC-2026-4406 voor orjson 3.13.0. Het historische redirectbewijs op 2026.12.2 is geen runtimebewijs voor 2026.12.3 en heft geen distributieaudit op.

### Kandidaat en lockreview op 24 december 2026

De officiële stablefeed en release bevestigen opnieuw Core 2026.12.3. PR #75 verhoogt Core, pytest-homeassistant en het HACS-minimum van 2026.12.1 naar 2026.12.3. De [upstream wijzigingen](https://github.com/home-assistant/core/compare/2026.12.1...2026.12.3) vereisen geen migratie van de gebruikte config flows, coordinators, HTTP-sessies of sensoren. De zelfstandige ned-api-library, manifestpin 0.1.0a1, Python-versies en bestaande lint- en testtooling blijven gelijk.

[Core lock candidate](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/51500956100/job/159159154520) draaide op a805f7ac7d979d39a10b7decc671d2731bf64e8d met Python 3.14.10 en uv 0.13.9. De eenmalige start was beperkt tot de PR-branch, workflowwijziging en verwachte vorige SHA. De [blijvende workflow](../.github/workflows/core-lock.yaml) gebruikt alleen handmatige dispatch op een featurebranch met verwachte SHA en stable-versie, zodra beschikbaar op de standaardbranch. De runner kreeg alleen leesrechten. Lockcontrole, gelockte installatie en `uv pip check` slaagden. Reguliere CI regenereert geen lock.

| Controle | Uitkomst |
| --- | --- |
| Artifact 17733092876 | Alleen uv.lock, ZIP-SHA256 `422630fe32c6e2b29190f328605f3c4afbe62e1c61edfa59aa1894f6467a713c` |
| uv.lock | 628752 bytes, SHA256 `25fb553fdbb4e45b3aecfc2361fa79506c3c7d047a32ad967bf67e36a91211b1` |
| Pakketten | 178 naar 180. Alleen Core en testplugin bijgewerkt, meteorjson 3.13.0 en meteorjson-orjson 0.1.0 toegevoegd. regex 2026.12.6 behouden. |
| Herkomst | Alleen PyPI en de virtuele lokale workspace. URL, omvang, SHA256 en beschikbaarheid van alle 29 bestanden van de vier gewijzigde externe pakketten vergeleken met PyPI. |

### Beveiliging en vrijgave

De [Core-constraints](https://github.com/home-assistant/core/blob/2026.12.3/homeassistant/package_constraints.txt) vereisen zowel orjson 3.13.0 als Pillow 13.0.0. De [oorspronkelijke PR-run](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/51014540885/job/157498888344) rapporteerde naast de vier orjson-ID's ook [CVE-2026-137940](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9). Het Pillow-advies noemt 13.1.0 als gecorrigeerde versie. Die voldoet niet aan de exacte Core-pin. Ook een werkende redirect verwijdert de getroffen orjson-distributie niet.

De [JSON-proef](../scripts/check_core_json.py) importeert eerst orjson in een geïsoleerd Python-proces. De proef controleert de Core-pins, de locatie van de native extensie, beide modulenamen, loads en dumps en een JSON-rondgang via de Core-decoder. CI test de ontwikkel-, wheel- en startomgeving. De [lokale launcher](../scripts/run_local_alpha.sh) herhaalt de controle bij voorbereiding en start. Bij een afwijkende binding stopt de proef vóór de start van Core. Een mislukte distributieaudit blijft fataal na de afzonderlijke localhostdiagnose. De hash-gelockte releasehulpmiddelen worden ook bij een eerdere auditfout gecontroleerd.

### Validatie van de kandidaat

[Baseline CI op a15187c](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/51502172538/job/159163160214) controleerde 164 geïnstalleerde ontwikkelpakketten. Pre-commit, Ruff, Pylint, strict mypy, 206 offline tests, 553/553 statements, 126/126 branches, 23 synthetische Dependabot-scenario's, de zelfstandige en native wheelproeven, de JSON-binding en twee minimale localhost-start/stopcycli zonder NED-entry slaagden. Vijf deprecatiemeldingen van Core en backoff blijven zichtbaar.

De ontwikkel- en startomgevingsaudit rapporteerden ieder negen regels met vijf unieke meldingen. De vier PYSEC-ID's bij orjson kwamen ieder tweemaal voor en de Pillow-CVE eenmaal. Beide stappen eindigden met exitcode 1. De afzonderlijke audit van de hash-gelockte releasehulpmiddelen slaagde. De [packagevalidatie](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/51502172497) omvatte 54 synthetische scenario's, wheel, sdist en een geïsoleerde installatie zonder upload. [Python-next](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/51502172540) slaagde met 154 zelfstandige tests.

De [eerste Marketplace-controle](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/51502207730/job/159163290734) miste het pictogram en waarschuwde over de categorie. Met het [eigen pictogram](images/BRANDING.md) en de [categorie energy](https://contributors.home-assistant.io/core/integrations/categories/#energy) slaagden [alle tien HACS-controles op 398aac3](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/51502995604/job/159165879661). Naar aanleiding van de [Hassfest-waarschuwing](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/51502958526/job/159165750813) staat de toelichting bij de SVG buiten de brand-map. Controleer iedere nieuwe revisie opnieuw.

Acceptatie blijft geblokkeerd totdat een ondersteunde stable met een consistente dependencyboom de volledige ontwikkel-, runtime- en toolchainaudits doorstaat. Herhaal de lockreview, alle kwaliteits- en runtimeproeven op de exacte nieuwe revisie en controleer de [actuele PR-resultaten](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/pull/75/checks). Geen override, auditfilter, alpha-vrijgave of publicatie.
