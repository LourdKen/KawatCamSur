Combined project: CCCS 106 + CS 319 (IAS Track B1)

# KawatCamSur: A Web-Based Multi-Sport Partner Discovery and User-Generated Venue Recommendation System

KawatCamSur is a multi-sport partner discovery and venue recommendation app for casual players, athletes, and sports organizers in Camarines Sur, built with Flet and SQLite. With this app, users can connect with other players, find nearby available venues more easily on a map, recommend new venues, and organize and follow casual games in the province.

**One-sentence description:** "Our system lets users, sports organizers, auditors, and administrators find their sports partners, manage venues and sports events, and review accounts and audit logs, each only as their role permits, on user profiles, partner posts, venue records, and event records, while stopping unauthorized access and any changes to other people’s data, and every important action can be traced to a person."

## Git Repository and Release Tag Link
https://github.com/LourdKen/KawatCamSur.git
https://github.com/LourdKen/KawatCamSur/releases/tag/v1.0.0

## Demo video

App Dev demo and code walkthrough: https://www.youtube.com/watch?si=inWldwdYYG_VrkTc&fbclid=IwY2xjawWLKppleHRuA2FlbQIxMABwZG9mBWJyaWQRMVJIMEdMQWl5N09lTkg5WFZzcnRjBmFwcF9pZBAyMjIwMzkxNzg4MjAwODkyAAEfEg16vIit50kQ0JlrwHx4FeIN4Sk7Vj5VuKIW87VQ2xE25nrG5n9Xgf9_rIk_aem_g8WqStr8r3KPihVZ7AAN7A&v=oiMzzgNd06Y&feature=youtu.be

IAS demo and code walkthrough: https://youtu.be/T7ps7r9nmVE?si=HYqoTw4ER7wr8iIp

SE1 Video Presentation: https://youtube.com/watch?v=ogEpNd3fBFU&si=GiT6RCGNNZOca9ru

## Screenshots

| Phone (360 px) | Desktop (1280 px) |
|---|---|
| ![Phone view](assets/screenshots/phone.png) | ![Desktop view](assets/screenshots/desktop.png) |

## Features

**Integration option chosen: API** (OpenStreetMap, for the venue map and address search)

- Sign up, log in, and manage your profile
- Admin-assisted password recovery
- Partner finder with partner posts and connection requests
- Sports venues list and OpenStreetMap map
- Address search for venues, with a local cache **(API integration)**
- Venue recommendations with review
- Sports events
- Admin and auditor pages
- About page


## Track

**IAS Track B1.** KawatCamSur is our CCCS 106 application. We implemented the missing RBAC requirements in the same app for CS 319, so both courses use one codebase.

## Problem and organization

**Who it protects and why it matters:** To be honest, KawatCamSur was first made to be a solution for CSPCean students who are unfamiliar with the venues here in Nabua and who don't have local friends/connections to invite them for casual games. After that, we have decided to make it for everyone (casual players and athletes) who wants to play sports in Camarines Sur. Finding a casual game, available court, and people to play with remains a very difficult task for many of them. Because of this, we have developed a platform that can help them find venues, partners, and sports events. However, the platform will also hold their personal information, that is why it is very important to control who can see and change it.

**SDG:** The SDG that our project supports is the SDG 16 (Peace, Justice, and Strong Institutions) because it uses role-based access and audit records in order to control the access to personal data and to trace important actions to a person.

## Roles and what each may do

| Capability | User | Sports Organizer | Auditor | Admin |
|---|:-:|:-:|:-:|:-:|
| View dashboard | ✓ | ✓ | ✓ | ✓ |
| View venues | ✓ | ✓ | | ✓ |
| Manage own profile | ✓ | ✓ | | ✓ |
| Find partners | ✓ | | | ✓ |
| Create partner posts | ✓ | | | ✓ |
| Submit venues | ✓ | | | ✓ |
| Review venues | | | | ✓ |
| Manage users | | | | ✓ |
| View audit logs | | | ✓ | ✓ |
| View sports events | ✓ | ✓ | | ✓ |
| Create sports events | | ✓ | | ✓ |
| Manage own sports events | | ✓ | | ✓ |

## Download and install

- Release page: v1.0.0
- System requirements: Windows 10 or 11, 64-bit
- Install steps: extract the zip and open the `.exe` file.

To check a download on Windows, run this and compare the result with `SHA256SUMS.txt`:

```powershell
Get-FileHash .\KawatCamSur-1.0.0-windows.zip -Algorithm SHA256
```
# KawatCamSur Installation and Setup Guide

This guide explains how to download, configure, install, run, test, and build KawatCamSur. Follow the steps in order and use the commands appropriate for your operating system.

## Prerequisites

Before starting, install the following:

- Python 3.12
- Git
- Visual Studio Code (recommended)
- Internet connection

Additional requirements for mobile builds:

- Android: JDK and Android SDK.
- iOS: macOS, Xcode 15 or later, and CocoaPods 1.16 or later.

---

## Step 1. Download the Project

Open PowerShell on Windows or Terminal on macOS/Linux.

Clone the repository:

```bash
git clone https://github.com/LourdKen/KawatCamSur.git
```

Navigate to the project directory:

```bash
cd KawatCamSur
```

## Step 2. Check Your Python Version

**Windows (PowerShell):**

```powershell
py --version
```

**macOS/Linux (Terminal):**

```bash
python3 --version
```

Make sure Python 3.12 is available.

## Step 3. Create a Virtual Environment

A virtual environment keeps the project's dependencies separate from other Python projects.

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
```

**macOS/Linux (Terminal):**

```bash
python3 -m venv .venv
```

## Step 4. Activate the Virtual Environment

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

Then activate the environment again:

```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux (Terminal):**

```bash
source .venv/bin/activate
```

After activation, `(.venv)` should appear at the beginning of your terminal prompt.

## Step 5. Install the Project Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Wait until the installation is completed before proceeding.

## Step 6. Create the Environment Configuration File

The project uses environment variables to store application settings and secret keys.

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**macOS/Linux (Terminal):**

```bash
cp .env.example .env
```

Open the `.env` file in Visual Studio Code.

## Step 7. Generate the HMAC Secret Key

KawatCamSur uses an HMAC secret key for audit-log integrity protection. Generate a secure random key using Python.

Run the following command:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated 64-character hexadecimal value.

Open your `.env` file and add the following environment variable:

```env
AUDIT_HMAC_KEY=paste_your_generated_key_here
```

Replace the placeholder with the generated key.

**Important security reminders:**

- Generate the key only once for the environment.
- Do not generate a new key every time the application starts.
- Do not share your actual HMAC key.
- Never upload your actual `.env` file to GitHub.
- Make sure `.env` is included in `.gitignore`.
- Keep a secure backup of the key because it may be needed to verify previously generated audit records.

## Step 8. Verify the Environment Configuration

Check that your `.env` file exists and that the required variables from `.env.example` have been configured.

Do not leave required secret values as placeholders.

The `.env.example` file should contain example values only. The actual secret key belongs in your local `.env` file.

## Step 9. Initialize the Database

KawatCamSur uses SQLite to store application data.

Follow the database initialization method implemented in the project. If the application initializes its database automatically during startup, no separate initialization command is necessary.

Do not manually create another database file unless the project instructions require it.

If a demo-data seeding script is available and implemented, run it using:

```bash
python data/seed_demo.py
```

This command creates or refreshes the fictional demo accounts. Review the demo credentials below before sharing the project with others.

## Step 10. Run KawatCamSur

Make sure that the virtual environment is activated and that the required environment variables are configured.

Start the application:

```bash
flet run
```

Alternatively, if the project is configured to use its root entry point directly:

```bash
python main.py
```

The KawatCamSur application should now launch.

## Step 11. Run the Automated Tests

To execute the project's automated tests, run:

```bash
pytest
```

Wait for the test results and review any failed tests.

If the project includes Ruff, run:

```bash
ruff check .
```

## Step 12. Run the Security Checks

Run Bandit

**Security reminder:** Only authorized team members should perform administrative account changes. Do not use real personal information when creating demonstration accounts.

### 10. Deactivate the Virtual Environment

When finished, deactivate the virtual environment:

```bash
deactivate
```

---

**Note:** The database is created automatically by the application. Run `python data/seed_demo.py` from the project root to create or refresh the fictional demo accounts.
## Demo accounts

All demo users are fictional. They can be created or refreshed with `python data/seed_demo.py`.

| Role | Username | Email | Password |
|---|---|---|---|
| Regular user | `demo_user` | `demo.user@kawatcamsur.test` | `KawatDemo!User2026` |
| Sports organizer | `demo_organizer` | `demo.organizer@kawatcamsur.test` | `KawatDemo!Sports2026` |
| Auditor | `demo_auditor` | `demo.auditor@kawatcamsur.test` | `KawatDemo!Audit2026` |
| Administrator | `demo_admin` | `demo.admin@kawatcamsur.test` | `KawatDemo!Admin2026` |

Sign in with a demo username or email address.

## Build the package

Platform: Windows

```powershell
flet build windows
```

## Architecture

```mermaid
flowchart TD
    MAIN["main.py: application shell and navigation"]
    MAIN --> PAGES["Pages: app/pages"]
    PAGES --> VM["ViewModels: app/viewmodels"]
    VM --> R["Repositories: app/repositories"]
    R --> DB["Database functions: database.py"]
    PAGES --> AUTH["Authentication and RBAC: app/auth.py, app/rbac.py"]
    AUTH --> DB
    VM -->|"Permission and some direct-access cases"| DB
    PAGES --> API["Nominatim geocoding: app/geocoding.py"]
    DB --> SQL[("SQLite: kawatcamsur.db")]
    API --> DB
    API --> NOM["OpenStreetMap Nominatim API"]
```

| Path | Contents |
|---|---|
| `main.py` | Application entry point, shell, and navigation |
| `app/pages/` | Views (screens) |
| `app/viewmodels/` | Screen state and commands |
| `app/repositories/` | Data access for each feature |
| `app/services/` | Recommendation logic |
| `app/geocoding.py` | Nominatim client and cache |
| `database.py` | Database setup, queries, validation, sessions, and authorization |
| `data/schema.sql` | Table definitions |
| `tests/` | Automated tests |

The architecture is **Page → ViewModel → Repository → Database**, with `app/auth.py` and `app/rbac.py` providing session and permission helpers. Some modules, such as `main.py`, `app/geocoding.py`, and the recommendation service, call database functions directly for application orchestration or feature-specific operations. The Android and web targets share the same application code but use separate local SQLite database files.

## Data and privacy

The app keeps account, profile, sports preference, venue, event, partner, session, audit, and address-search cache records in a local SQLite file, `kawatcamsur.db`. It is stored in the folder given by `FLET_APP_STORAGE_DATA`, or in the current working folder if that is not set. Address searches are sent to Nominatim. When run from source, the audit key is read from `.env`.

Only synthetic data is used in the repository, tests, screenshots, and demos.

## Definition of Done and workflow

Our Definition of Done is when the project meets the agreed requirements, relevant tests pass, and documentation is updated when needed.

Branch naming: feature/venue-search, fix/login-error, docs/setup-guide, or test/session-expiry

Pull request review rules: we first open a pull request from our work branch to main to avoid commiting directly to main. Then, we describe what changed and include relevant test results. Then we ask for approval from at least one teammate who didn’t write the change. Then we merges only after approval and checks are complete.

## Team

| Member | Role | Features owned |
|---|---|---|
| Lourd Kenneth Hugo | Project Leader; Frontend and Application Developer | Initial setup, UI/theme, responsive pages, dashboard, venue recommendation UI, REST API, and Android APK work |
| Marc Christan Carolino | Backend and Database Developer | Database schema and authentication, profile and venue persistence, RBAC, validation, and security hardening |
| Laurence Echipare | System and Security Developer / QA | Administration, session management, RBAC and security tests, MVVM integration, venue handling, and repository tests |

## Credits, license, and AI use disclosure

| Package | License |
| :--- | :--- |
| Flet 0.86.5 | Apache-2.0 (PyPI) |
| flet-map 0.86.5 | Apache-2.0 (PyPI) |
| bcrypt 5.0.0 | Apache-2.0 (PyPI) |
| httpx 0.28.1 | BSD-3-Clause (PyPI) |
| python-dotenv | BSD-3-Clause (PyPI) |

- Map and address data: © OpenStreetMap contributors
- Images and icons: https://www.adventureinyou.com/philippines/wakeboarding-in-camsur-watersports-complex/
- License: v1.0.0
- AI use: Draft text, Formatting the code, debugging, error fix suggestions, reviewing the code. Team members reviewed and tested suggestions before deciding whether to use them; the team remains responsible for the final work.

## Known limitations

- Data is stored locally in SQLite, so it is not shared between devices.
- Passwords require at least 8 characters
- Backup and restore are documented as a procedure placeholder, but no automated or manual restore test has been completed and recorded.
- Cached geocoding results are stored, but the cache does not yet display a "last updated" timestamp as required for the API offline-cache rubric.
- The 500-record approved-venue performance threshold (95% of requests within two seconds) has not been measured or tested.
- Password recovery needs an administrator.
- Map tiles and address search need an internet connection. Address results already searched are cached.
- The Android APK and web app each use their own local SQLite database, so records are not synchronized across devices or deployments.


## Sources and acknowledgments

| Source | What we took from it |
|---|---|
| Flet documentation (flet.dev/docs) | How to build the app’s interface and use Flet controls. |
| OpenStreetMap Nominatim usage policy and API documentation | Search request format, usage limits, and attribution requirements. |
| Python `sqlite3` and `httpx` documentation | Database operations and making HTTP requests. |
| bcrypt documentation | Password hashing and verification. |
| OWASP guidance on authentication and access control | Recommendations that informed authentication and access-control decisions. |
| Course lessons and instructor consultation | Flet and RBAC implementations. |


| Books, Videos, or Websites | What We Took From It |
|---|---|
| **Flet Documentation** | We learned how to build the application's user interface, create interactive components, manage page navigation, and handle user interactions using Python. |
| **Python Documentation** | We used it as a reference for Python syntax, functions, modules, exception handling, and other programming concepts needed in developing the system. |
| **SQLite Documentation** | We learned how to create and manage database tables, execute SQL queries, establish relationships, and store and retrieve application data. |
| **Fernet Documentation** | We learned how to encrypt and decrypt sensitive information, which helped us implement encryption for user profile bios. |
| **bcrypt Documentation** | We learned how to securely hash passwords before storing them in the database, rather than saving passwords as plain text. |
| **pytest Documentation** | We learned how to create and execute automated tests to check whether the system's functions behave as expected. |
| **OWASP Cheat Sheet Series** | We gained knowledge about common application security risks and practices, particularly input validation, authentication, access control, and secure handling of user data. |
| **Git and GitHub Documentation** | We learned how to manage source code, track changes, collaborate with other developers, and maintain the project's development history. |
| **Software Engineering References** | We gained an understanding of software development practices, system design, testing, documentation, and project management. |
