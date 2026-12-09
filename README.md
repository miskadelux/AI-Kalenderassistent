# AI-kalenderassistent

En Flask-baserad kalenderassistent med MySQL som databas och Ollama för lokal AI-funktionalitet. Projektet utvecklas med fokus på en modulär API-struktur, validering, automatiserade tester och containerbaserad drift med Docker Compose.

## Teknikstack

- **Python 3.13**
- **Flask** – REST API
- **MySQL 8.4** – databas
- **PyMySQL** – databasanslutning
- **Ollama** – lokal AI-modell
- **Requests** – HTTP-kommunikation
- **python-dotenv** – hantering av miljövariabler
- **APScheduler** – schemalagda jobb
- **openpyxl** – hantering av Excel-filer
- **pytest** – automatiserade tester
- **Ruff** – kodkvalitet och linting
- **Docker & Docker Compose** – containerisering och tjänstehantering

## Projektstruktur

```text
AI-kalenderassistent/
│
├── app/
│   ├── routes/
│   │   ├── events.py
│   │   └── health.py
│   │
│   ├── __init__.py
│   ├── config.py
│   ├── db.py
│   ├── serializers.py
│   └── validators.py
│
├── database/
│   ├── 03-grant-test-access.sh
│   ├── init-test.sql
│   └── schema.sql
│
├── python/
│   └── tests/
│       ├── manual_ollama.py
│       ├── test_check_constraint.py
│       ├── test_connection.py
│       ├── test_connection_close.py
│       ├── test_database_types.py
│       ├── test_events.py
│       ├── test_flask_json.py
│       ├── test_rollback.py
│       ├── test_serializers.py
│       └── test_sql_injection.py
│
├── sprintar/
│   ├── sprint_0.md
│   └── sprint_1.md
│
├── .dockerignore
├── .gitignore
├── compose.yaml
├── Dockerfile
├── requirements.txt
├── run.py
└── README.md
```

## Installation – lokal utvecklingsmiljö

### 1. Klona projektet

```bash
git clone https://github.com/miskadelux/AI-Kalenderassistent.git
cd AI-kalenderassistent
```

### 2. Skapa virtuell miljö

```bash
python -m venv venv
```

Aktivera miljön i PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Installera beroenden

```bash
python -m pip install -r requirements.txt
```

## Databasinstallation

Projektet använder MySQL och två databaser:

- `ai_kalender` – utvecklingsdatabas.
- `ai_kalender_test` – testdatabas.

Skapa databaserna och konfigurera användarbehörigheter enligt SQL-skripten i `database/`.

Databasschemat finns i:

```text
database/schema.sql
```

Testdatabasen initieras med:

```text
database/init-test.sql
database/03-grant-test-access.sh
```

## Miljövariabler

Skapa en `.env`-fil i projektets rotkatalog.

Exempel för lokal utveckling:

```env
DB_HOST=localhost
DB_USER=din_användare
DB_PASSWORD=ditt_lösenord
DB_NAME=ai_kalender
DB_TEST_NAME=ai_kalender_test

OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=din_installerade_modell

FLASK_DEBUG=true
```

### Miljövariabler

| Variabel | Beskrivning | Obligatorisk |
|---|---|---|
| `DB_HOST` | MySQL-serverns adress | Ja |
| `DB_USER` | MySQL-användare | Ja |
| `DB_PASSWORD` | MySQL-lösenord | Ja |
| `DB_NAME` | Utvecklingsdatabas | Ja |
| `DB_TEST_NAME` | Testdatabas | Ja |
| `OLLAMA_HOST` | Ollamas adress | Nej |
| `OLLAMA_MODEL` | Modell som ska kontrolleras | Nej |
| `FLASK_DEBUG` | Aktiverar Flask debug-läge | Nej |

Ollama-variablerna är valfria vid uppstart. Om de saknas rapporteras Ollama som `unreachable` av hälsokontrollen.

**Viktigt:** `.env` innehåller känsliga uppgifter och ska aldrig publiceras i Git.

## Ollama – lokal AI-modell

Installera Ollama och starta tjänsten.

Hämta en modell:

```bash
ollama pull mistral
```

Kontrollera installerade modeller:

```bash
ollama list
```

Ett manuellt testskript finns i:

```text
python/tests/manual_ollama.py
```

Kör det med:

```bash
python python/tests/manual_ollama.py
```

## Docker

Projektet använder Docker Compose för att starta tre separata tjänster:

| Tjänst | Beskrivning | Container |
|---|---|---|
| `api` | Flask REST API | `ai-kalender-api` |
| `db` | MySQL 8.4 | `ai-kalender-db` |
| `ollama` | Lokal AI-tjänst | `ai-kalender-ollama` |

Tjänsterna kommunicerar via ett internt Docker-nätverk.

MySQL och Ollama använder persistenta Docker-volymer:

- `mysql_data`
- `ollama_data`

### Konfiguration

Docker Compose använder följande variabler från `.env`:

```env
DB_USER=din_användare
DB_PASSWORD=ditt_lösenord
MYSQL_ROOT_PASSWORD=ditt_root_lösenord
OLLAMA_MODEL=mistral:latest
```

Docker Compose konfigurerar själv interna adresser för MySQL och Ollama.

Ollama-tjänsten är konfigurerad med GPU-stöd. En kompatibel Docker-miljö med GPU-stöd krävs för den konfigurationen.

### Starta hela miljön

```bash
docker compose up --build -d
```

Kontrollera tjänsternas status:

```bash
docker compose ps
```

Visa loggar:

```bash
docker compose logs -f
```

Visa loggar för en enskild tjänst:

```bash
docker compose logs -f api
```

Stoppa tjänsterna:

```bash
docker compose down
```

API:t är tillgängligt på:

```text
http://localhost:5000
```

## API-dokumentation

API:t tillhandahåller funktioner för att hämta, filtrera och skapa kalenderhändelser.

### Grundläggande endpoints

| Metod | Endpoint | Beskrivning |
|---|---|---|
| `GET` | `/` | API-information |
| `GET` | `/health` | Hälsokontroll |
| `GET` | `/events` | Hämta kalenderhändelser |
| `GET` | `/events/<id>` | Hämta en specifik händelse |
| `POST` | `/events` | Skapa en kalenderhändelse |

### Hämta kalenderhändelser

```http
GET /events
```

Returnerar samtliga kalenderhändelser sorterade efter datum, starttid och ID.

Det går även att filtrera resultatet med datumparametrar:

```http
GET /events?start_date=2026-12-01&end_date=2026-12-31
```

Tillgängliga parametrar:

| Parameter | Beskrivning |
|---|---|
| `start_date` | Händelser från och med angivet datum |
| `end_date` | Händelser till och med angivet datum |

Datumformatet är `YYYY-MM-DD`.

### Hämta en specifik händelse

```http
GET /events/1
```

Returnerar händelsen med angivet ID. Om händelsen inte finns returneras HTTP `404`.

### Skapa en kalenderhändelse

```http
POST /events
Content-Type: application/json
```

Exempel på JSON-data:

```json
{
  "title": "Projektmöte",
  "description": "Planering av nästa sprint",
  "event_date": "2026-12-15",
  "start_time": "10:00",
  "end_time": "11:00"
}
```

Obligatoriska fält:

- `title`
- `event_date`
- `start_time`
- `end_time`

`description` är valfritt.

Validering omfattar bland annat:

- Titel får inte vara tom och får innehålla högst 255 tecken.
- Beskrivning får innehålla högst 5 000 tecken.
- Datum måste följa formatet `YYYY-MM-DD`.
- Tider måste följa formatet `HH:MM` eller `HH:MM:SS`.
- Tider måste följa 15-minutersintervall.
- Sluttiden måste vara senare än starttiden.
- Okända fält och klientstyrda systemfält avvisas.

Vid lyckad skapning returneras HTTP `201` tillsammans med den skapade händelsen och en `Location`-header.

## Health Check

Hälsokontrollen finns på:

```http
GET /health
```

Den kontrollerar:

- **MySQL:** anslutning genom SQL-frågan `SELECT 1`.
- **Ollama:** tillgänglighet via `/api/tags`.
- **Ollama-modell:** kontrollerar att den konfigurerade modellen finns installerad.

Ingen AI-generering utförs under hälsokontrollen.

### Testa hälsokontrollen

```powershell
curl.exe -i http://127.0.0.1:5000/health
```

### Exempel på lyckat svar

```json
{
  "status": "healthy",
  "components": {
    "mysql": {
      "status": "connected",
      "response_time_ms": 25.0
    },
    "ollama": {
      "status": "reachable",
      "response_time_ms": 20.0
    }
  }
}
```

### Övergripande statusar

| Status | Betydelse |
|---|---|
| `healthy` | MySQL och Ollama fungerar |
| `degraded` | Minst en komponent har problem |
| `unhealthy` | Ingen komponent fungerar |

### MySQL-statusar

- `connected`
- `authentication_failed`
- `database_access_denied`
- `database_not_found`
- `server_unavailable`
- `timeout`
- `connection_failed`

### Ollama-statusar

- `reachable`
- `unreachable`
- `model_missing`

### HTTP-statuskoder

| HTTP | Betydelse |
|---|---|
| `200` | Alla komponenter fungerar |
| `503` | En eller flera komponenter har problem |

## Testning

Projektet använder pytest för automatiserade tester.

Kör hela testsuiten:

```bash
python -m pytest -v
```

Tester finns i:

```text
python/tests/
```

Det manuella Ollama-testet heter `manual_ollama.py` och körs separat.

## Kodkvalitet

Projektet använder Ruff för linting och kodkontroll.

Kontrollera hela projektet:

```bash
python -m ruff check .
```

Försök korrigera automatiskt åtgärdbara problem:

```bash
python -m ruff check . --fix
```

## Utvecklingsinformation

Projektet utvecklas stegvis med separata Git-branches och GitHub Issues.

Nya funktioner ska implementeras och testas lokalt innan de mergas till huvudbranchen.

Sprintdokumentation finns i `sprintar/`.