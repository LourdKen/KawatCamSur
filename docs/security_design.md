# KawatCamSur Security Design

## 1. Scenario and Organization

KawatCamSur is intended to help students and casual athletes in Camarines Sur discover sports partners, locate community venues, and find sports activities. User-generated venue information may improve discoverability, but the system does not certify venue safety, operating hours, or availability.

## 2. Security Track Declaration

KawatCamSur follows the **CS 319 Secure Access Control System Prototype** security track, particularly the RBAC Gate Check in the supplied CS 319 project guide. The intended requirements cover password storage and policy, login lockout, secure sessions, database-backed roles and permissions, server-side authorization, administrator safeguards, audit logging, and role-permission tests.

This declaration identifies the security requirements being followed. It does not mean that every requirement is fully implemented or that every operation is protected by a centralized authorization check.

## 3. Security Requirements

### 3.1 Confidentiality

- Passwords are stored as hashes using bcrypt in `database.py`, not as plaintext.
- Session tokens are stored as SHA-256 hashes.
- `app/crypto.py` provides application-level encryption for user profile data; the verified encrypted field is `users.bio`.
- Role checks and record-ownership checks protect selected operations, but authorization is not centralized across every operation.

### 3.2 Integrity

- Audit events receive per-record HMAC signatures in `database.py`.
- Tests check whether changes to signed event fields are detected.
- The signatures are not chained. Therefore, the mechanism does not cover deletion or reordering of audit records.

### 3.3 Availability

- Login lockout limits repeated failed login attempts. It also temporarily prevents the affected account from logging in.
- The application uses local SQLite storage.
- Backup and restore documentation is currently a placeholder. High availability and tested recovery should therefore not be claimed.

### 3.4 Relevant OWASP Risk Categories

The following OWASP risk categories are relevant to KawatCamSur and should be assessed:

| Risk category | Relevance to KawatCamSur |
|---|---|
| Broken Access Control | Authorization checks exist on selected paths, but are not centralized across every operation. |
| Cryptographic Failures | Password hashes, session-token hashes, and encrypted profile data must be handled according to their distinct security purposes. Key storage and protection require attention. |
| Injection | Database operations must use safe query handling and validate user-supplied values. Do not assume that all injection risks are eliminated. |
| Identification and Authentication Failures | Password policy, failed-login lockout, session validation, and session revocation are implemented controls, but must be tested and maintained. |

These are risk areas, not claims that the application is free from the listed vulnerabilities.

## 4. Data Classification

The database field inventory is defined in `data/schema.sql`. The following labels are used for this design:

- **Restricted:** authentication secrets, security tokens, and security-sensitive audit information.
- **Confidential:** personal information and user-linked activity that should not be exposed without a valid purpose.
- **Internal:** operational records used by the application.
- **Public:** information intended for general discovery.

| Data / fields | Classification | Handling considerations |
|---|---|---|
| `users.password_hash` | Restricted | Store only password hashes; never display or log the value. |
| `user_sessions.token_hash` | Restricted | Store only the token hash; validate expiry, revocation, and account status. |
| `users.email`, `users.full_name`, `users.username` | Confidential | Limit access to functions that need account identity. |
| `users.bio`, `users.municipality` | Confidential | The `bio` field is encrypted by the application; protect profile access. |
| `users.role` and role-permission assignments | Restricted | Changes affect authorization and must be limited and audited. |
| `users.failed_login_attempts`, `users.locked_until` | Restricted | Use only for authentication and account protection. |
| `sports_preferences.skill_level` | Confidential | Linked to an individual user profile. |
| Partner posts and responses | Confidential | Apply requester and participant ownership rules. |
| Venue recommendations and comments | Confidential | Associate records with their submitting user and enforce ownership. |
| Venue names, types, addresses, and coordinates | Public or Internal, depending on the venue and publication status | Review whether an address or coordinate could expose a sensitive location. User-submitted information does not certify safety or availability. |
| Sports and published event information | Public | Display published information while preserving organizer ownership for management actions. |
| `audit_events.details`, `integrity_hash` | Restricted | Limit access to authorized audit functions; protect integrity data from unauthorized changes. |
| Password-reset request tokens and review data | Restricted | Store token hashes where applicable and restrict review actions. |

The classification is a security-design classification, not a classification already stored in the database schema. Venue addresses and coordinates should be reviewed based on their actual use before being treated as public.

## 5. System Architecture and Database Model

KawatCamSur is a Python application with a Flet interface and an SQLite database. Flet renders pages and routes user actions to Python callbacks in files such as `main.py`. Most application flows pass through a page, ViewModel, and repository before Python database functions read or update SQLite.

The database schema in `data/schema.sql` defines users, sports, sports preferences, sports events, venues, venue-sport links, venue recommendations, partner posts, partner responses, sessions, audit events, venue edits, password-reset requests, and role-permission data.

Foreign keys connect user records to preferences, posts, responses, recommendations, events, sessions, and audit records. Venues and sports are linked through `venue_sports`. Role assignments are stored on `users.role`, with permissions mapped through `role_permissions`.

## 6. Role and Permission Matrix

The application defines four roles. The matrix below summarizes the configured capabilities described for the project.

| Capability | User | Admin | Auditor | Sports Organizer |
|---|:---:|:---:|:---:|:---:|
| Dashboard | Yes | Yes | Yes | Yes |
| View venues | Yes | Yes | No* | Yes |
| View sports events | Yes | Yes | No* | Yes |
| View own profile | Yes | Yes | No* | Yes |
| Find partners | Yes | No* | No* | No* |
| Create partner posts | Yes | No* | No* | No* |
| Submit venues | Yes | No* | No* | No* |
| View audit logs | No | No | Yes | No |
| Create sports events | No | No* | No* | Yes |
| Manage own sports events | No | No* | No* | Yes |
| Other configured permissions | No | Yes, except `view_audit_logs` | No | No |

`No*` means the capability is not included in the role's stated permission set; it is not a claim that every possible route has been tested for denial. The Admin role has all configured permissions except `view_audit_logs`. The Auditor role has dashboard and audit-log access. The Sports Organizer role has dashboard, venues, own profile, sports events, and create/manage-own-event permissions.

## 7. Ownership Rules and Separation of Duties

Ownership checks are implemented for selected operations:

- **User profiles and sports preferences:** Records are associated with a user ID. `save_user_profile()` and `set_sport_preference()` compare the acting user with the record's user ID.
- **Venue recommendations:** `add_recommendation()` requires the acting user to match the submitted user ID. A user may have one recommendation per venue; another submission updates that recommendation.
- **Partner posts and join requests:** The requester owns a partner post. Each join request is associated with its joining user. The post owner, rather than an administrator, accepts or declines requests.
- **Sports events:** The organizer owns the event. Organizers can manage their own events, while administrators can manage all events. Events are created as published, so there is no separate event-review step.
- **Venues and edits:** `added_by` records the venue submitter, but `add_venue()` inserts new venues with status `approved`; new venues are therefore not held for administrator approval. An edit proposed for an approved venue is recorded as pending, and an administrator can approve or reject it. The reviewed code does not show a check requiring the reviewer to differ from the submitter.

Relevant implementation and test references include `database.py`, `test_profile_ownership.py`, `test_partner_post_security.py`, and `test_sports_events_security.py`.

## 8. Access Control Model

KawatCamSur primarily uses **Role-Based Access Control (RBAC)**, with record-ownership checks for actions such as editing one's own profile or managing one's own events. The database defines four roles and maps them to permissions; `app/rbac.py` reads those assignments at runtime.

RBAC fits the project because users, administrators, auditors, and sports organizers require different capabilities. Enforcement is present on selected paths, but it is not centralized across every operation. Therefore, the role-permission design should not be interpreted as proof that all application operations are consistently protected.

## 9. Authentication and Session Management

KawatCamSur accepts a username or email at login. Credentials pass from the page through the ViewModel and repository to `database.authenticate_user()`. The function checks that the account is active and verifies the stored password hash. Unknown accounts and incorrect passwords receive a generic failure message.

Three failed attempts trigger a 300-second lockout. A successful login resets the failed-attempt counter, while inactive accounts are denied access. Passwords must be at least eight characters at registration and reset.

The `_hash_password()` function feeds a domain-prefixed SHA-256 digest to bcrypt with a generated salt and 12 rounds. After a successful login, legacy PBKDF2 hashes are upgraded to bcrypt.

After successful authentication, `main.py` creates a random session token and stores only its SHA-256 hash in the database. Session validation checks expiry, revocation, and account status. Logout, account deactivation, and role changes revoke sessions. The `last_activity_at` field is updated, but an inactivity-based timeout is not enforced.

## 10. Encryption and Key Management

`app/crypto.py` uses Fernet symmetric encryption for application data. The verified encrypted profile field is `users.bio`. The encryption key is loaded from the `DATA_ENCRYPTION_KEY` environment variable through the project's `.env` configuration. The application raises a `RuntimeError` if the key is missing or invalid. Existing plaintext values remain readable for legacy compatibility.

The key should be kept out of source control and protected through the deployment environment. The provided `.env.example` does not document `DATA_ENCRYPTION_KEY`, and the reviewed encryption implementation does not establish a key-rotation procedure. These are documentation and key-management limitations that should be addressed; do not claim key rotation or centralized secret management is implemented.

Password hashes and session-token hashes are not encrypted profile fields: they are separate one-way hash mechanisms. Fernet encryption is used for the profile data described above.

---

**Implementation note:** This document distinguishes intended security requirements from controls described as implemented. Authorization is not centralized across all operations; audit signatures are not chained; backup and restore are not verified; and inactivity-based session timeout and key rotation are not implemented as described above.