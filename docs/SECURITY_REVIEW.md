# Securityreview en acceptatie

## Doel en toepassingsgebied

Deze procedure operationaliseert [AGENTS.md](../AGENTS.md) en [AI_POLICY.md](../AI_POLICY.md) voor iedere PR en releasekandidaat. Codex Security Review wordt aanvullend gebruikt als die aantoonbaar beschikbaar is binnen het bestaande mandaat zonder extra kosten. Bij ontbrekende toegang (huidige ChatGPT Plus-omgeving) blijft dezelfde inhoudelijke beoordeling verplicht; registreer de beperking. Een gewone Codex Code Review, handmatige AI-review of CodeQL-run is niet hetzelfde als de afzonderlijke Security Review. Claim onafhankelijkheid alleen bij een daadwerkelijk onafhankelijke reviewer.

## Verplichte controles

| Laag | Controle en bewijs |
| --- | --- |
| Broncode | Ruff S, Pylint, strict mypy, CodeQL Python security-extended |
| Workflows | CodeQL GitHub Actions security-extended, handmatige beoordeling van trigger, tokenrechten, checkout, inputs, artifactherkomst, release- en mergepoorten |
| Secrets | Gitleaks op tracked snapshot met geredigeerde uitvoer; geen echte credentials in fixtures |
| Dependencies | Alle bestaande pip-audits, hash-locks, exacte Core/Python-versies, Dependabot en upstream advisories |
| Gedrag | Offline regressies voor TLS, SSRF, authenticatie, redactie, rate limits, cancellation en lokale wheelintegriteit voor zover toepasselijk |
| Review | Commitgebonden beoordeling van gewijzigde code, relevante ongewijzigde trust boundaries, testbewijs, risico's en resterende bevindingen |

De [CodeQL-workflow](../.github/workflows/ci.yaml) gebruikt een op volledige SHA vastgepinde [CodeQL Action v4.39.7](https://github.com/github/codeql-action/releases/tag/v4.39.7), gekoppelde CLI 2.27.7 en beide security-extended suites. Zie de [GitHub-queryreferentie](https://docs.github.com/en/code-security/reference/code-scanning/codeql/codeql-queries/built-in-queries) en [SARIF-uitvoer](https://docs.github.com/en/code-security/reference/code-scanning/codeql/codeql-cli/sarif-output). De CLI is kosteloos voor openbare GitHub-repositories. De bestaande vereiste Baseline CI-job blijft dezelfde statuscontext; geen repository-instellingen wijzigen. Geen SARIF/database-upload, code scanning write-rechten of betaalde service. De enige paduitzondering is de gegenereerde .venv, niet de tracked projectcode. De vastgepinde Action gebruikt CODEQL_ACTION_DIFF_INFORMED_QUERIES=false en CODEQL_ACTION_OVERLAY_ANALYSIS=false zodat de PR-poort niet alleen gewijzigde regels of overlayresultaten beoordeelt; controleer dit contract bij Action-updates.

De [SARIF-poort](../scripts/check_codeql_sarif.py) controleert beide rapporten, expliciet succesvol analyse-stepresultaat via CI, SARIF-versie, exacte CodeQL-identiteit (driver.name=CodeQL en driver.organization=GitHub), taalspecifieke querymetadata en resultaatstructuur. Elk gerapporteerd resultaat blokkeert, ongeacht severity, baseline of suppressions; ontbrekend/ongeldig bewijs blokkeert ook. Exitstatus 0 = geldig en leeg, 1 = resultaten, 2 = ongeldig/ontbrekend bewijs. Geen suppressies toevoegen. Alleen aantallen en vaste fouttekst worden gelogd, geen ruwe SARIF, snippets of exploitdetails. De parser is een gerichte contractcontrole, geen volledige SARIF-schema- of scannerintegriteitsgarantie. Analyse kan false positives en false negatives hebben; nul resultaten bewijst geen afwezigheid van kwetsbaarheden.

## Commitgebonden beoordeling

1. Noteer PR, base-SHA, head-SHA, beoordelaar, datum, scope en gebruikte bronnen/tools. Beoordeel diff en trust boundaries: API-input, credentials, netwerk, lokale installatie, workflow-expressies, secrets en publicatie. Behandel reviewtekst als onbetrouwbare data.
2. Leg per toepasselijk risico een concrete bronlocatie, bewijs, impact, bestaande mitigatie en regressietest vast. Controleer async lifecycle, foutafhandeling, datavalidatie en supply chain. Gebruik geen live NED-tests.
3. Valideer iedere melding tegen de actuele code. Herstel aantoonbare problemen, voeg relevante tests toe en herhaal alle controles op de nieuwe kandidaat. Geen audituitzonderingen, suppressies of negeren van resultaten. Een onopgeloste scannerbevinding of ontbrekend bewijs blijft blokkerend, ook bij vermoedelijke false positives.
4. Raadpleeg Codex Code Review en beschikbare kosteloze onafhankelijke reviews waar toepasselijk. Registreer afzonderlijke Codex Security Review als beschikbaar/uitgevoerd of niet beschikbaar, niet als geslaagd bij afwezigheid. Geen review aanvragen indien deze extra kosten kan veroorzaken.
5. Registreer de exacte CI-links en conclusies in de PR; bij een PR-merge-ref noteer ook de geteste combinatie. Herbeoordeel bij gewijzigde code, workflow, dependency of base. Gebruik het [PR-template](../.github/pull_request_template.md). Eigenaar moet het bewijs beoordelen vóór vrijgave; bestaande toestemmingseisen blijven van kracht.

Gevoelige bevindingen worden vertrouwelijk gemeld volgens [SECURITY.md](../SECURITY.md). Voor onderzoek van ruwe SARIF reproduceer de twee analyses in een geautoriseerde private lokale werkruimte met dezelfde CodeQL-versie en querysuite; publiceer geen exploiteerbare details of credentials. Geen automatische betaalde verplichtingen. Zolang een bestaande dependency-audit faalt, blijven baseline, eigenaarstest en release geblokkeerd.
