
# KawatCamSur Data Flow Diagram

## Data Flow Diagram with Trust Boundaries

The following diagram illustrates the system's data flows, components, and trust boundaries.

![KawatCamSur Data Flow Diagram](Mermaid.png)
# STRIDE Analysis per Trust Boundary

This table identifies potential security threats under the STRIDE threat model for each trust boundary in the KawatCamSur system. The identified threats are based on the documented application architecture and security controls.

| Trust Boundary | Spoofing | Tampering | Repudiation | Information Disclosure | Denial of Service | Elevation of Privilege |
|---|---|---|---|---|---|---|
| **TB1: User ↔ Flet Interface** | An attacker may impersonate a legitimate user by using stolen login credentials. | A user may alter submitted form values or request data before submission. | A user may deny submitting a venue, recommendation, or partner post. | Sensitive information may be exposed through the interface to an unauthorized user. | Repeated login attempts may trigger account lockout and prevent legitimate access. | A user may attempt to access admin or auditor interface functions without authorization. |
| **TB2: Flet Interface ↔ Application Logic (Pages, ViewModels, Repositories)** | An attacker may manipulate application actions to impersonate another user's request. | User-controlled inputs may be modified before reaching application logic. | A user may deny performing an action if the application does not record sufficient evidence. | Application responses may expose personal or restricted data if access checks are incomplete. | Repeated or excessive application requests may consume available application resources. | An attacker may bypass interface restrictions by invoking application operations directly. |
| **TB3: Application Logic ↔ Authentication, RBAC, and Ownership Checks** | An attacker may attempt to use another user's identity or session. | An attacker may attempt to manipulate role assignments, permissions, or ownership identifiers. | A user may deny an action if authentication and authorization events are not adequately recorded. | Improper authorization checks may expose data belonging to other users or restricted roles. | Repeated failed logins may trigger the account's temporary lockout mechanism. | Weak or incomplete permission enforcement may allow a user to perform admin-only or other restricted actions. |
| **TB4: Application Logic ↔ SQLite Database** | An attacker may attempt to impersonate a trusted application component when accessing database operations. | Unauthorized database changes may alter user records, venue information, events, or audit records. | A user may deny database-related actions if audit records are incomplete or altered. | Direct or unauthorized database access may expose password hashes, session token hashes, personal information, and audit details. | Excessive database operations or resource exhaustion may make application data unavailable. | An attacker may exploit insufficient database-operation authorization to modify records beyond their permitted access. |
| **TB5: Application ↔ Encryption Key and Environment Configuration** | An attacker may impersonate a trusted application environment or provide an unauthorized encryption key. | An attacker may modify environment configuration or replace the encryption key. | Changes to encryption configuration may be difficult to attribute without configuration-change records. | Exposure of the encryption key may allow unauthorized decryption of protected application data, including encrypted profile information. | A missing or invalid encryption key may cause application operations requiring encryption to fail. | An attacker with access to configuration or key-management resources may gain access to protected data or privileged application capabilities. |
| **TB6: Administrative and Approval Operations** | An attacker may impersonate an administrator or auditor to access restricted functions. | An unauthorized user may attempt to alter venue approval decisions, event records, or administrative data. | An administrator or reviewer may deny approving, rejecting, or modifying a record if audit evidence is insufficient. | Administrative operations may expose user information or audit details to roles without appropriate permission. | Repeated administrative operations or account lockouts may disrupt management activities. | A user or organizer may attempt to gain administrative privileges or perform actions reserved for another role. |

## Notes

- The application uses bcrypt password hashing, hashed session tokens, database-backed role permissions, and ownership checks in selected operations.
- Audit records use per-record HMAC signatures. These help detect changes to signed fields but do not provide protection against deletion or reordering of records.
- The encryption key is loaded through `DATA_ENCRYPTION_KEY`. Missing or invalid configuration causes encryption operations to fail.
- These controls reduce particular risks but do not establish that all STRIDE threats are fully mitigated. Authorization coverage, audit completeness, key management, and approval safeguards require further testing.



# KawatCamSur Security Risk Register

## 1. Risk Assessment Method

Risks are evaluated using a 1–5 scale for likelihood and impact. The overall risk score is calculated by multiplying the likelihood score by the impact score.

**Risk Score = Likelihood × Impact**

| Score | Risk Level |
|---|---|
| 1–4 | Low |
| 5–9 | Moderate |
| 10–16 | High |
| 17–25 | Critical |

Likelihood represents the estimated possibility of a threat occurring, while impact represents the potential damage to the confidentiality, integrity, or availability of the system and its data.

The controls column distinguishes between existing controls and recommended improvements. Tests marked **Existing** refer to documented test coverage or implemented behavior. Tests marked **Proposed** are additional verification activities and should not be considered completed until executed.

## 2. Risk Register

| Risk ID | Identified Risk | Likelihood (1–5) | Impact (1–5) | Score | Treatment | Control | Verification Test |
|---|---|---:|---:|---:|---|---|---|
| R-01 | **Unauthorized Access:** A user may access restricted functions or records because authorization checks are not centralized across every application operation. | 4 | 5 | 20 | Mitigate | Existing: Database-backed RBAC permissions and ownership checks in selected operations. Recommended: Enforce server-side authorization consistently across all sensitive operations. | **Proposed:** Attempt to access every restricted operation using an unauthorized account. Verify that each request is rejected. |
| R-02 | **Privilege Escalation:** A regular user or organizer may attempt to perform administrative actions by manipulating role assignments or bypassing permission checks. | 3 | 5 | 15 | Mitigate | Existing: Role-permission mappings are stored in the database and checked through the RBAC implementation. Session revocation occurs after role changes. | **Proposed:** Attempt admin-only operations using User, Sports Organizer, and Auditor accounts. Verify that only authorized roles succeed. |
| R-03 | **Account Compromise:** An attacker may gain access to an account through weak passwords, stolen credentials, or repeated password-guessing attempts. | 3 | 5 | 15 | Mitigate | Existing: Passwords are stored using bcrypt with 12 rounds. Registration and password reset enforce a minimum of eight characters. Three failed login attempts trigger a 300-second lockout. | **Proposed:** Test password length enforcement, incorrect login attempts, lockout activation, and successful login after the lockout period. Verify that passwords are never stored as plaintext. |
| R-04 | **Session Hijacking or Reuse:** A stolen or exposed session token may be used to impersonate an authenticated user. | 3 | 5 | 15 | Mitigate | Existing: Session tokens are randomly generated and stored as SHA-256 hashes. Session validation checks expiry, revocation, and account status. Logout, deactivation, and role changes revoke sessions. | **Proposed:** Test expired, revoked, invalid, and previously used session tokens. Verify that all invalid sessions are rejected. |
| R-05 | **Sensitive Data Exposure:** Personal information, password hashes, session token hashes, or audit details may be exposed through unauthorized database access or incomplete access checks. | 3 | 5 | 15 | Mitigate | Existing: Passwords and session tokens are hashed. The `users.bio` field is encrypted using Fernet. Recommended: Review data access permissions and minimize exposure of sensitive fields in application responses and logs. | **Proposed:** Attempt to retrieve another user's private information and inspect database contents. Verify that unauthorized access is denied and encrypted profile data is not stored as readable plaintext. |
| R-06 | **Encryption Key Exposure or Loss:** Unauthorized access to `DATA_ENCRYPTION_KEY` may expose encrypted profile information, while a missing or invalid key may prevent encryption operations from functioning. | 3 | 5 | 15 | Mitigate | Existing: The encryption key is loaded from environment configuration. Missing or invalid keys cause a RuntimeError. Recommended: Document secure key storage, backup, access restrictions, and key rotation procedures. | **Proposed:** Run encryption and decryption tests using a valid key, missing key, and invalid key. Verify that invalid configurations fail safely and valid configurations preserve data confidentiality. |
| R-07 | **Audit Record Tampering:** An attacker with database access may modify or manipulate audit records, reducing the reliability of security investigations. | 3 | 4 | 12 | Mitigate | Existing: Audit records use per-record HMAC signatures to detect modifications to signed fields. Recommended: Introduce chained signatures or protected external audit storage to detect deletion and reordering. | **Existing:** Verify that modifications to signed audit fields are detected. **Proposed:** Delete and reorder audit records, then verify that the enhanced audit integrity mechanism detects these changes. |
| R-08 | **Unauthorized Venue Approval:** A submitted venue may become visible before an administrator reviews it, because new venue records are currently inserted with an approved status. | 4 | 4 | 16 | Mitigate | Existing: Edits to approved venues can be submitted as pending changes for administrative review. Recommended: Place newly submitted venues in a pending state until an authorized reviewer approves them. | **Proposed:** Submit a new venue using a regular user account. Verify that it remains pending and is not publicly available until approved by an authorized administrator. |
| R-09 | **Approval Conflict or Self-Review:** A user who submitted a venue may also participate in reviewing its proposed changes if reviewer independence is not enforced. | 3 | 4 | 12 | Mitigate | Existing: Venue submissions record the submitting user's ID. Recommended: Require the reviewer to be different from the original submitter and record the reviewer's identity. | **Proposed:** Attempt to approve or reject a venue change using the same account that submitted it. Verify that the operation is rejected. |
| R-10 | **Denial of Service Through Account Lockout:** Repeated failed login attempts may cause temporary account lockouts, allowing an attacker to disrupt legitimate users' access. | 3 | 3 | 9 | Mitigate | Existing: The authentication system temporarily locks an account after three failed attempts for 300 seconds. Recommended: Add monitoring and safeguards against repeated lockout abuse. | **Proposed:** Trigger repeated failed login attempts against a test account. Verify the lockout duration and confirm that legitimate access is restored after the lockout expires. |
| R-11 | **Database Availability and Data Loss:** A local SQLite database failure, corruption, or accidental deletion may make application data unavailable or permanently lost. | 3 | 5 | 15 | Mitigate | Existing: Application data is stored in SQLite. Recommended: Establish a documented backup schedule, secure backup storage, and a tested restoration procedure. | **Proposed:** Create a database backup, restore it in a test environment, and verify that expected users, venues, events, and other records remain accessible. |
| R-12 | **SQL Injection or Unsafe Database Input:** Improper handling of user-controlled input may allow an attacker to manipulate database queries or access unauthorized records. | 3 | 5 | 15 | Mitigate | Recommended: Use parameterized SQL queries, validate inputs, and avoid constructing SQL statements through unsafe string concatenation. | **Proposed:** Submit SQL injection test strings through relevant input fields and verify that they are treated as ordinary input and cannot alter database query behavior. |

## 3. Risk Prioritization

The following risks require the most attention based on their calculated scores:

| Priority | Risk ID | Risk | Score | Risk Level |
|---:|---|---|---:|---|
| 1 | R-01 | Unauthorized Access | 20 | Critical |
| 2 | R-08 | Unauthorized Venue Approval | 16 | High |
| 3 | R-02 | Privilege Escalation | 15 | High |
| 4 | R-03 | Account Compromise | 15 | High |
| 5 | R-04 | Session Hijacking or Reuse | 15 | High |
| 6 | R-05 | Sensitive Data Exposure | 15 | High |
| 7 | R-06 | Encryption Key Exposure or Loss | 15 | High |
| 8 | R-11 | Database Availability and Data Loss | 15 | High |
| 9 | R-12 | SQL Injection or Unsafe Database Input | 15 | High |
| 10 | R-07 | Audit Record Tampering | 12 | High |
| 11 | R-09 | Approval Conflict or Self-Review | 12 | High |
| 12 | R-10 | Denial of Service Through Account Lockout | 9 | Moderate |

## 4. Implementation and Testing Notes

The risk register reflects the reviewed KawatCamSur implementation and identifies areas requiring additional safeguards.

Existing controls include bcrypt password hashing, hashed session tokens, account lockout, database-backed RBAC, selected record ownership checks, Fernet encryption for the user biography field, and HMAC signatures for audit records.

Some risks remain partially addressed. Authorization enforcement is not centralized across all operations, new venue submissions are initially approved, reviewer independence is not enforced, audit signatures are not chained, and a documented backup and restoration procedure is still needed.

The proposed verification tests must be executed before their corresponding controls can be considered validated. Test results should be recorded with the test date, tester, expected result, actual result, and pass/fail status.

## 5. Conclusion

The risk assessment identifies unauthorized access, privilege escalation, account compromise, and sensitive data exposure as significant security concerns for KawatCamSur. Although the application already implements several security mechanisms, additional authorization checks, approval safeguards, audit integrity improvements, encryption key management, and database recovery procedures are recommended.

The risk register should be updated whenever the application's architecture, security controls, or identified threats change.