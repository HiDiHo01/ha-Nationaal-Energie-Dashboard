# PyPI-publicatievoorbereiding — ned-api

Status 9 december 2026: voorbereiding onder ADR-003, geen publieke release, geen wijziging van de bestaande fasepoorten. De afzonderlijke featurebranch startte op main a962692; PR #55 is inmiddels gemerged op main 7e5b94d en via de bestaande featurebranch-synchronisatie opgenomen. Geen merge naar main tijdens de beveiligingsreview. Het huidige package is de beperkte lokale alpha 0.1.0a1, geen algemene NED-client of vrijgegeven productie-integratie.

## Kandidaat en naam

- Distributie: ned-api (genormaliseerde PyPI-naam); import: ned_api. Exacte manifestpin ned-api==0.1.0a1. Python >=3.14.2, ontwikkelbaseline 3.14.10; Core 2026.11.3. Geen Home Assistant-runtime-afhankelijkheid in het package.
- Runtime-dependencies: aiohttp >=3.14.5,<4 en yarl >=1.25.1,<2. Geen dependency- of versie-upgrade in dit werkpakket. De rootlock blijft leidend voor ontwikkel-CI.
- SPDX GPL-3.0-only en byte-identieke package-LICENSE; [USAGE_TERMS.md](../USAGE_TERMS.md) blijft van toepassing. Geen aanspraak op rechten van NED, derden of officiële affiliatie.
- Openbare naamcontrole: [project](https://pypi.org/project/ned-api/) en [JSON](https://pypi.org/pypi/ned-api/json). De directe controle in de ontwikkelomgeving was niet bereikbaar (DNS). De workflow doet uitsluitend een read-only JSON-GET, zonder credentials. HTTP 404 betekent geen openbaar project op dat moment, niet een gegarandeerd vrije of gereserveerde naam. HTTP 200 vereist onderzoek naar bestaande eigenaar en versie; een overeenkomstige repository-URL bewijst geen eigendom. Onbekende status, conflicterend project of bestaande versie blokkeert publicatie. Geen automatische naamswijziging.
- Vóór publicatie verifieert de eigenaar vanuit het eigen PyPI-account de naam/rol, eventuele reserveringsbeperkingen en bestaande versies. Bij een conflict: stop en bepaal een nieuw ontwerpbesluit met de eigenaar; wijzig manifest/importnaam niet stilzwijgend.

### Eigenaarsbewijs — 9 december 2026

De eigenaar meldt vanuit PyPI: **Success — Registered a new pending publisher to create the project 'ned-api'.** Dit is door de eigenaar aangeleverd registratiebewijs, geen onafhankelijk geauthenticeerde accountinspectie. De exacte geregistreerde owner/repository/workflow/environment-combinatie moet de eigenaar nog bevestigen tegenover de onderstaande configuratie. Een pending publisher creëert of reserveert volgens de [officiële PyPI-documentatie](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) geen projectnaam vóór het eerste gebruik. Een geslaagde registratie bewijst dus geen exclusief naamrecht, werkende OIDC-uitwisseling of geslaagde upload. Geen publicatietoestemming verleend; alle bestaande fasepoorten blijven open.

## Build en verificatie zonder publicatie

[Package release preparation](../.github/workflows/pypi-publish.yaml) voert op push en PR uitsluitend buildvalidatie, synthetische poorttests en de openbare naamcontrole uit. Handmatige dispatch heeft standaard publish=false. De [buildvalidator](../scripts/check_package_release.sh) bouwt met de gepinde uv_build-backend de sdist en daaruit de wheel, verifieert beide metadata, README in UTF-8, GPL-licentiebestand, getypeerde bronbestanden, Python- en dependencygrenzen en manifestpin. De release-toolchain (Twine 6.2.0, uv_build 0.13.13 en alle transitieve dependencies) staat afzonderlijk met SHA256-hashes in [requirements.txt](../tools/pypi-validation/requirements.txt), gegenereerd voor de gelockte Linux/Python-baseline. Installeer uitsluitend wheels met require-hashes/no-deps, controleer dependencyconsistentie, bouw offline vanuit git archive met de gecontroleerde backend en voer uitsluitend Twine check --strict uit. De bestaande baseline auditeert ook dit lockbestand. Geen automatische lockregeneratie in normale CI; handmatige review voor wijzigingen aan de publicatieworkflow en de release-toolchain. De afzonderlijke runtime-venv gebruikt constraints uit de bestaande lock en installeert de lokale wheel zonder index of dependency-resolutie. Controleer geïnstalleerde packagebytes, geïsoleerde import, afwezigheid van Home Assistant, pip check en SHA256 van beide distributies.

De gewone [Baseline CI](../.github/workflows/ci.yaml) blijft verplicht, inclusief offline regressies, coverage, native HA-requirements, minimale Core-procesproef en audits. Experimentele Python-next blijft afzonderlijk; HACS, volledige installatie, upgrade/verwijdering, functionele eigenaarstest en overige fasecriteria blijven ongewijzigd. Een succesvolle build is geen contractacceptatie of vrijgave.

## Toekomstige, afzonderlijk te autoriseren publicatie

Niet uitvoeren tijdens de voorbereiding. De eigenaar moet eerst alle toepasselijke BL-003/014/015/016- en fasepoorten aantoonbaar afronden en expliciete toestemming geven voor één concrete releaseversie en volledige main-SHA. De workflow valideert de laatste pogingen van exacte main-CI (Baseline CI, Hassfest en Package release preparation, exclusief de huidige dispatch); de eigenaar controleert ook alle overige toepasselijke acceptatievoorwaarden. De bestaande lokale-alpha-uitzondering verleent geen publicatiemandaat.

De onderstaande configuratie is voorbereid, niet toegepast. De eigenaar kan de beveiligingsinstellingen afzonderlijk laten beoordelen en instellen zonder publicatievrijgave. De daadwerkelijke autorisatieref, publicatiedispatch en deployment-goedkeuring mogen pas na afzonderlijke toestemming, afronding van alle toepasselijke fasepoorten en gecontroleerde integratie van de workflow op main worden uitgevoerd:

1. Configureer zelf een GitHub Environment met naam pypi, uitsluitend required reviewer HiDiHo01, alleen geselecteerde branch main (geen tagregels). Schakel beheerders-bypass uit. De eigenaar-dispatch en eigenaar-review zijn beide vereist; bij een eenpersoonsrepository moet self-review mogelijk zijn. Configureer geen PyPI API-token of NED-secret. Geen rechten of instellingen zijn in deze voorbereiding gewijzigd.
2. Controleer de door de eigenaar op 9 december 2026 gemelde pending publisher in de [Trusted Publisher-instellingen](https://pypi.org/manage/account/publishing/): project ned-api, GitHub owner HiDiHo01, repository ha-Nationaal-Energie-Dashboard, workflow pypi-publish.yaml, environment pypi. Controleer naam en rol in het account; geen automatische registratie. De eerste succesvolle upload creëert bij een pending publisher het project.
3. Leg de expliciet goedgekeurde exacte main-SHA vast in de lightweight Git-ref refs/tags/ned-api-pypi-approved (geen geannoteerde tag en geen GitHub-release). Dit vervangt de gesnapshotte repositoryvariabele; de workflow leest de ref actueel met contents: read, zonder extra GitHub-PAT. Alleen de eigenaar mag de marker beheren; borg dit vooraf met toepasselijke toegangs-/tagregels. Een nieuwe SHA vereist nieuwe autorisatie. De marker is geen zelfstandig eigendoms- of acceptatiebewijs: eigenaar-dispatch en geregistreerde eigenaar-review blijven verplicht. Geen tag of ruleset aangemaakt tijdens de voorbereiding.
4. Start als eigenaar de workflow op main met publish=true, expected_sha gelijk aan de goedgekeurde 40-teken-SHA en expected_version gelijk aan de beoordeelde packageversie. De build en authorize-jobs hebben geen OIDC-recht; een ontbrekende of ingetrokken ref, naamconflict, gewijzigde main, verkeerde actor, ontbrekende goedkeuring, onvoldoende environmentconfiguratie of falende verplichte CI blokkeert publicatie. De [synthetische poorttests](../scripts/test_pypi_gate.sh) oefenen de echte Bash-voorwaarden met een gemockte gh, zonder netwerk of tokens.
5. Bekijk de buildresultaten en beide hashes. Keur de beschermde pypi-job expliciet goed met commentaar Authorize ned-api VERSION FULL_SHA MANIFEST_SHA256 (vervang de drie placeholders exact; de manifesthash staat in de buildsummary). De job downloadt uitsluitend de twee distributies uit dezelfde workflowrun, verifieert de exacte bestandsallowlist en manifesthash, controleert geregistreerde eigenaar-ID en commentaar, herhaalt de actuele naam- en CI/environment/ref-controles en voert onmiddellijk daarna de op commit-SHA gepinde PyPA-publishaction met attestations uit. Alleen deze job heeft id-token: write. Geen checkout, rebuild, permanent uploadtoken, TestPyPI-route, skip-existing of automatische release. Bij een retry is een nieuwe dispatch en nieuwe goedkeuring vereist.
6. Verwijder de autorisatieref na gebruik. Bij intrekking: verwijder de marker en annuleer wachtende en lopende runs; een reeds gestarte externe upload is niet atomair te herroepen. Er blijft een korte race tussen de laatste controle en de externe upload; intrekking vereist daarom ook annulering. Bij gedeeltelijke upload of bestaande versie niet overschrijven: onderzoek en vraag zo nodig toestemming voor een nieuwe versie. Na echte publicatie verifieert de eigenaar PyPI-provenance, hashes, installatie uit de publieke index in schone testomgeving en native requirements; geen nieuwe live NED-verzoeken zonder aparte toestemming.

Bronnen, geraadpleegd 9 december 2026: [PyPI Trusted Publishing](https://docs.pypi.org/trusted-publishers/using-a-publisher/), [beveiligingsmodel](https://docs.pypi.org/trusted-publishers/security-model/), [GitHub environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [GitHub review history](https://docs.github.com/en/rest/actions/workflow-runs#get-the-review-history-for-a-workflow-run), [PyPA publishaction](https://github.com/pypa/gh-action-pypi-publish), [uv build](https://docs.astral.sh/uv/concepts/projects/build/).

## Openstaande acceptatie

- [x] Technische CI en beveiligingsreview op 5f20232: [Baseline CI](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/48357017606/job/148492924404), [packagevalidatie](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/actions/runs/48357017401/job/148492923111), Hassfest, Python-next en Pages-build geslaagd; zes oorspronkelijke reviewthreads opgelost. Dit bewijs is revisiegebonden.
- [ ] CI op de nieuwe documentatierevisie en menselijke reviewgoedkeuring.
- [x] Pending Trusted Publisher geregistreerd volgens eigenaarsmelding van 9 december 2026.
- [ ] Exacte publisherconfiguratie, naam/rol en eventuele naamconflicten vóór eerste gebruik geverifieerd; geen reservering of eigendom bewezen.
- [ ] Alle bestaande release- en fasepoorten afgerond; lokale runtime/eigenaarstest en resterend contractbewijs.
- [ ] GitHub Environment en owner-only tag-ruleset door eigenaar ingesteld en afzonderlijk gecontroleerd.
- [ ] Expliciete SHA-autorisatie uitsluitend voor een afzonderlijk toegestane release.
- [ ] Afzonderlijk geautoriseerde werkelijke publicatie, provenance en publieke installatieverificatie.

Synthetische tests en buildchecks bewijzen geen native environment-goedkeuring, OIDC-uitwisseling of PyPI-publicatie. Deze onderdelen blijven open en worden niet in deze opdracht uitgevoerd.

## Beveiligingsreview PR #56 — 9 december 2026

- Actuele GitHub REST-documentatie voor [environment](https://docs.github.com/en/rest/deployments/environments#get-an-environment) en [branchbeleid](https://docs.github.com/en/rest/deployments/branch-policies#list-deployment-branch-policies) vereist Actions: read voor beide GET-routes, niet Administration. De gedocumenteerde reviewerstructuur bevat id en login; gebruik het stabiele numerieke account-ID en test ook zonder login. Geen extra schrijfrechten.
- GitHub [repositoryvariabelen](https://docs.github.com/en/actions/reference/workflows-and-actions/variables) worden bij queueing gelezen; de [variabele-GET](https://docs.github.com/en/rest/actions/variables#get-a-repository-variable) vereist aparte Variables: read-rechten, die niet als workflow-tokenpermission beschikbaar zijn. Gebruik daarom een live lightweight ref als intrekkingsmarker, zonder extra PAT. Controleer dezelfde inline poort voor en na deployment-goedkeuring. Beperk CI tot exacte main-SHA, meest recente pogingsstart (run_started_at, niet created_at); ontbrekende/pending/afgeknotte resultaten blokkeren, de eigen dispatch telt niet als eerdere CI. De eigenaar controleert daarnaast alle overige fasecriteria.
- Expliciete owner-review bindt SHA, versie en manifesthash; downloads blijven data-only, zonder checkout of uitvoering van buildcode in de OIDC-job. De artifactvalidator weigert extra entries, symlinks, verkeerde hashes en ontbrekende/duplicaat-manifestregels. De read-only naamcontrole wordt herhaald direct vóór de laatste poort.
- Synthetische tests oefenen werkelijke inline run-blokken, niet een tweede poortimplementatie. Geen echte environment-goedkeuring, OIDC-tokenuitwisseling of upload uitgevoerd. De twee omgeving-GET's waren niet toegankelijk via de huidige connector; de feitelijke environmentconfiguratie blijft een afzonderlijke eigenaarstaak.

De hash-gelockte buildproef op 50499f6 bevestigde dat uv_build 0.13.13 naast de genormaliseerde pyproject.toml ook pyproject.toml.orig in de sdist opneemt. Dit ene backendbestand is expliciet toegestaan, uitsluitend met byte-identieke oorspronkelijke getrackte metadata. Alle andere onverwachte archiefbestanden en symlinks blijven geweigerd.

## Voorbereide GitHub-beveiligingsconfiguratie — eigenaarsactie

Read-only inventarisatie op 9 december 2026: de repository is publiek en eigendom van persoonlijk account HiDiHo01 (type User). De rulesetlijst toont uitsluitend de actieve branch-ruleset Protect main - NED quality gates. De exacte autorisatieref geeft HTTP 404. Environmentdetails zijn niet toegankelijk via de gebruikte connector; de werkelijke configuratie is niet vastgesteld. Geen instellingen of refs gewijzigd.

### Environment pypi

Open [Settings → Environments](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/settings/environments). Voorbereide waarden (niet toegepast):

| Instelling | Vereiste waarde |
| --- | --- |
| Environment name | pypi |
| Required reviewers | Aan; uitsluitend HiDiHo01 |
| Prevent self-review | Uit: dezelfde eigenaar moet kunnen dispatchen en afzonderlijk goedkeuren |
| Allow administrators to bypass configured protection rules | Uit |
| Deployment branches and tags | Selected branches and tags |
| Branch rule | Exact main, type Branch |
| Tag rules | Geen |
| Environment secrets / variables | Geen vereist; voeg geen PyPI-token of NED-key toe |

Gebruik niet Protected branches only: de huidige workflow vereist custom_branch_policies=true, protected_branches=false en exact één branchregel main. De workflow controleert het numerieke eigenaar-ID, prevent_self_review=false en de exacte branchpolicy; het uitschakelen van admin-bypass moet de eigenaar bovendien in de UI bevestigen. Een naam alleen is geen bescherming. Behoud de bestaande main-regels en controleer de werkelijke instelling vóór een geautoriseerde release. Dezelfde eigenaar die dispatcht en reviewt levert twee afzonderlijke handelingen, geen onafhankelijke vierogencontrole.

### Owner-only autorisatieref

Open [Settings → Rules → Rulesets](https://github.com/HiDiHo01/ha-Nationaal-Energie-Dashboard/settings/rules) en kies New tag ruleset. Maak bij afzonderlijk toegestane configuratie een nieuwe, uitsluitend op de autorisatietag gerichte ruleset. Laat Protect main - NED quality gates ongewijzigd.

| Instelling | Vereiste waarde |
| --- | --- |
| Ruleset name | Protect ned-api PyPI authorization ref |
| Target | Tag |
| Enforcement status | Active |
| Target tags | Include by pattern: ned-api-pypi-approved (exact, geen wildcard); REST-ref refs/tags/ned-api-pypi-approved |
| Exclusions | Geen |
| Bypass list | Uitsluitend Repository admin, Always allow; verifieer dat uitsluitend de eigenaar die rol heeft |
| Restrict creations | Aan |
| Restrict updates | Aan |
| Restrict deletions | Aan |
| Overige bypass actors | Geen collaborator-/write-/maintain-rollen, GitHub Apps, Dependabot of deploy keys |

De drie restricties blokkeren create/update/delete door niet-bypassactors. De admin-bypass is noodzakelijk voor de eigenaar om de marker later te kunnen aanmaken en intrekken; het is geen uitzondering op main- of deploymentbeveiliging. GitHub kent voor persoonlijke repositories een eigenaar en collaborators; controleer dat geen andere administratieve actor of gedeelde eigenaarcredential toegang heeft. Bij overdracht of gewijzigde rechten opnieuw beoordelen. Dit is geen cryptografisch bewijs wie een ref heeft geschreven. De workflow vereist ook eigenaar-ID, owner-dispatch, de vastgelegde exacte deployment-review en actuele main-SHA. Maak de autorisatietag nu niet aan, verplaats geen ref en voer geen negatieve live-tagpush uit. De tag blijft afwezig totdat alle acceptatievoorwaarden aantoonbaar zijn afgerond en de eigenaar een concrete release afzonderlijk autoriseert.

### Read-only verificatie na eigenaarsconfiguratie

Controleer via de instellingen en, indien de eigenaar al veilig aangemeld is bij gh, de volgende uitsluitend lezende opdrachten vanuit een lokale terminal. Deel alleen geredigeerde relevante beleidsvelden; geen tokens, headers, secrets, volledige accountresponses of logs.

```bash
repo=HiDiHo01/ha-Nationaal-Energie-Dashboard

gh api "repos/$repo/environments/pypi" --jq '{name, protection_rules, deployment_branch_policy}'
gh api "repos/$repo/environments/pypi/deployment-branch-policies" --jq '{total_count, branch_policies: [.branch_policies[] | {name, type}]}'
gh api "repos/$repo/rulesets" --jq '[.[] | {id, name, target, enforcement}]'
# Read the matching ruleset details using its actual numeric ID:
# gh api "repos/$repo/rulesets/RULESET_ID"
gh api "repos/$repo/git/ref/tags/ned-api-pypi-approved" --jq '{ref, object: {type: .object.type, sha: .object.sha}}'
```

De laatste GET hoort nu 404 te geven. Een 403, connectorbeperking of ontbrekend veld is geen bewijs van een veilige configuratie. Controleer de specifieke rulesetdetails op exacte include-ref, lege excludes, drie restricties en uitsluitend de bedoelde admin-bypass. Bevestig de publishercombinatie in het eigen PyPI-account; deel geen accountgegevens die niet nodig zijn. Geen workflow_dispatch met publish=true, OIDC-proef, echte tagmutatie of upload als verificatie van deze voorbereiding. De eerder gedocumenteerde korte race tussen controle en upload blijft bestaan; intrekking vereist ook annulering van wachtende/lopende runs.

Broncontrole 9 december 2026: [environments beheren](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [rulesets aanmaken](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository), [rulesetrestricties](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets), [persoonlijke repositoryrechten](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/permission-levels-for-a-personal-account-repository), [pending publishers](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/).
