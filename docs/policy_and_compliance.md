# KawatCamSur Information Technology Security Policy

**Document:** IT Security Policy  
**Project:** KawatCamSur  
**Version:** 1.0.0  
**Scope:** Application, database, user accounts, and personal information processed by KawatCamSur

## 1. Purpose and Scope

This policy establishes the minimum security requirements for protecting KawatCamSur's application, information, and users. It aims to protect the confidentiality, integrity, and availability of information and to support compliance with the Philippine Data Privacy Act of 2012 (Republic Act No. 10173).

This policy applies to all project members, administrators, developers, and other authorized individuals who access, manage, or process KawatCamSur information. It covers user access, authentication, data handling, security logging, monitoring, and incident response.

All individuals covered by this policy must protect information from unauthorized access, disclosure, alteration, loss, or destruction. Security controls must be applied consistently, and any suspected security incident must be reported promptly.

## 2. Access Control

KawatCamSur uses Role-Based Access Control (RBAC) to assign permissions according to the responsibilities of each account. Access must follow the principle of least privilege: users should receive only the permissions necessary to perform their intended activities.

The application defines the following roles:

| Role | Authorized Activities |
|---|---|
| User | Access personal dashboard and profile, view venues and sports events, find sports partners, create partner posts, and submit venue information. |
| Sports Organizer | Access dashboard, venues, own profile, and sports events; create and manage their own sports events. |
| Admin | Perform configured administrative and management operations, subject to assigned permissions. |
| Auditor | Access the dashboard and authorized audit-log viewing functions. |

Access requirements:

1. Each individual must use their own account. Account sharing is prohibited.
2. Permissions must be assigned according to the user's role and responsibilities.
3. Authorization must be checked by application logic, not solely by hiding interface elements.
4. Users may only modify records they own unless their assigned role explicitly allows otherwise.
5. Administrative privileges must be restricted to authorized individuals.
6. Changes to user roles and account status must be performed only by authorized administrators.
7. Sessions must be revoked when an account is deactivated or its role changes.
8. Access permissions must be reviewed when a user's responsibilities change or access is no longer required.

The current application implements database-backed role permissions and ownership checks in selected operations. All sensitive operations must be reviewed to ensure consistent server-side enforcement.

## 3. Password and Authentication

All users must authenticate using their assigned account credentials. Passwords must be kept confidential and must never be shared or stored in readable plaintext.

The following requirements apply:

1. Passwords must contain at least eight characters, consistent with the current application's registration and password-reset validation.
2. Passwords must be stored using an approved password-hashing mechanism. The application currently uses bcrypt with 12 rounds.
3. Login attempts must be monitored and limited to reduce password guessing. The current implementation temporarily locks an account after three failed attempts for 300 seconds.
4. Authentication failures must not reveal whether a username or email address exists.
5. Successful authentication must create a secure session token.
6. Session tokens must not be stored as readable tokens in the database. KawatCamSur currently stores their SHA-256 hashes.
7. Expired, revoked, or invalid sessions must be rejected.
8. Users must log out when finished using a shared or unattended device.
9. Passwords, session tokens, and other authentication secrets must never be included in application logs.

Project administrators must protect their credentials and restrict access to administrative accounts. Additional authentication safeguards, such as multi-factor authentication, should be considered before deployment in a higher-risk environment.

## 4. Data Classification and Handling

KawatCamSur information must be classified according to its sensitivity and the potential harm that could result from unauthorized disclosure, modification, or loss.

| Classification | Examples | Handling Requirements |
|---|---|---|
| Public | Approved public venue information, public sports listings, and published events. | May be displayed to users through authorized application features. Information must still be checked for accuracy and inappropriate disclosure. |
| Internal | Application configuration, non-public operational information, and internal project documentation. | Accessible only to authorized project members. Must not be distributed publicly without approval. |
| Confidential | User email addresses, profile information, private account details, and non-public audit-event details. | Access must be restricted to authorized users and application functions. Must not be disclosed without a valid purpose and appropriate authorization. |
| Restricted | Password hashes, session token hashes, encryption keys, authentication secrets, and sensitive personal information, if collected. | Must receive the highest level of protection. Access must be strictly limited, secrets must not be logged or shared, and appropriate cryptographic protections must be applied. |

### Data Handling Requirements

- Collect only personal information necessary for the application's stated purposes.
- Inform users about what information is collected, why it is collected, and how it is used.
- Use personal information only for legitimate and declared purposes.
- Restrict access to personal information according to assigned roles and ownership.
- Protect sensitive information against unauthorized disclosure, alteration, and destruction.
- Use encryption or other suitable safeguards when storing or transmitting information that requires protection.
- Do not place passwords, session tokens, encryption keys, or unnecessary personal information in logs.
- Retain personal information only for as long as necessary for its declared purpose or applicable legal requirements.
- Securely dispose of information when retention is no longer necessary, subject to applicable preservation requirements.

The current application encrypts the `users.bio` field using Fernet and loads its encryption key through the `DATA_ENCRYPTION_KEY` environment variable. Passwords and session tokens are hashed, not encrypted as ordinary application fields. The encryption key must be kept separate from source code and protected against unauthorized access.

Backups, when implemented, must be protected with access restrictions and appropriate encryption. Restoration procedures should be tested periodically.

## 5. Logging and Monitoring

KawatCamSur must maintain security records sufficient to support accountability, troubleshooting, and incident investigation.

Security logs should record relevant events, including:

- Successful and failed login attempts.
- Account lockouts and session-related security events.
- Account activation and deactivation.
- Role and permission changes.
- Important administrative actions.
- Creation, modification, and approval of relevant application records.
- Suspected unauthorized access and other security incidents.

Logs must follow these requirements:

1. Record the event type, date and time, relevant account or actor identifier, and outcome where available.
2. Restrict access to logs to authorized personnel.
3. Protect logs against unauthorized modification and disclosure.
4. Avoid recording passwords, session tokens, encryption keys, and unnecessary personal information.
5. Review security events when suspicious activity or unusual application behavior is detected.
6. Preserve relevant logs during an investigation.

KawatCamSur currently uses audit records with per-record HMAC signatures to help detect modifications to signed fields. These signatures do not independently detect record deletion or reordering. Additional integrity protection and regular review are recommended.

## 6. Incident Response

All project members and authorized users must report suspected security incidents immediately. Examples include unauthorized account access, exposed credentials, suspicious database changes, lost devices containing project data, malware, and accidental disclosure of personal information.

The response process must prioritize containment, preservation of evidence, recovery, and protection of affected individuals.

### 6.1 Responsibilities

| Responsible Person | Role and Responsibility |
|---|---|
| **Lourd Kenneth Hugo** | **Project Lead** – Coordinates incident response, oversees security decisions, and ensures corrective actions are completed. |
| **Marc Christan Carolino** | **System Administrator** – Handles account restrictions, session revocation, system containment, database protection, and technical recovery. |
| **Laurence Echipare** | **PIC / Privacy Contact** – Coordinates personal data breach assessment, privacy compliance, NPC notification, and communication with affected data subjects, subject to the institution's formal designation and authority. |
| Person discovering the incident | Immediately reports suspected incidents and provides relevant details and evidence. |

The organization or institution that determines the purposes and means of processing must identify the responsible Personal Information Controller (PIC) and Data Protection Officer (DPO) or designated privacy contact. The project role of PIC / Privacy Contact does not, by itself, establish formal legal designation as the PIC or DPO.

### 6.2 Breach Response Procedure and Notification Timeline

| Time | Required Action | Who Must Be Informed |
|---|---|---|
| Immediately upon discovery | Report the suspected incident. Record the discovery time, what happened, systems involved, and any known affected information. | Lourd Kenneth Hugo (Project Lead) and Marc Christan Carolino (System Administrator). |
| As soon as possible | Contain the incident. Examples include disabling compromised accounts, revoking sessions, restricting affected database access, and isolating affected devices or systems. Preserve relevant logs and evidence. | Project Lead, System Administrator, and Laurence Echipare (PIC / Privacy Contact). |
| Within the initial assessment period | Determine whether personal information was involved, what information may have been accessed or disclosed, the number of affected individuals, and the potential harm. Record findings and uncertainties. | Laurence Echipare and the responsible institutional PIC or authorized representative. |
| Without delay; no later than the applicable 72-hour deadline for a notifiable breach | If the breach meets the mandatory notification criteria, the PIC must notify the NPC and affected data subjects within 72 hours upon knowledge of, or reasonable belief that, the notifiable personal data breach occurred. Use available information if the investigation is still ongoing. | National Privacy Commission and affected data subjects. |
| Within five days after notification, subject to applicable NPC requirements | Submit the required full breach report or additional information through the applicable NPC reporting process, unless an extension is granted. | National Privacy Commission. |
| After containment and recovery | Restore affected services and data safely, verify system integrity, document corrective actions, and review whether additional safeguards are required. | Project Lead, System Administrator, PIC / Privacy Contact, and relevant institutional management. |

**Important notification rule:** The 72-hour notification requirement applies to personal data breaches that meet the Data Privacy Act and NPC notification criteria. In general, mandatory notification is required when sensitive personal information or information that could enable identity fraud is reasonably believed to have been acquired by an unauthorized person and the acquisition is likely to create a real risk of serious harm to an affected data subject.

The response team must escalate suspected personal data breaches immediately. It must not wait until the investigation is complete before informing the PIC or DPO. Notification may be based on available information and supplemented later. Any permitted delay, exemption, or postponement must follow NPC requirements and must not be decided informally by the technical team.

Notifications to affected data subjects must be made individually through secure communication methods and must explain the nature of the incident, the information possibly involved, steps taken, recommendations for reducing risk, and how to obtain further assistance.

### 6.3 Incident Documentation

Every security incident must be documented, even when it does not meet the mandatory personal data breach notification criteria. The incident record should include:

- Date and time discovered.
- Person who reported the incident.
- Description and classification of the incident.
- Systems and information potentially affected.
- Estimated number of affected data subjects, if applicable.
- Containment and recovery actions.
- Notification decisions and their justification.
- Evidence collected and corrective actions.
- Date the incident was closed.

## 7. Policy Compliance and Review

All individuals covered by this policy must comply with its requirements. Violations must be reported to the Project Lead or responsible administrator and addressed according to applicable institutional rules.

This policy must be reviewed when significant changes are made to KawatCamSur's architecture, data processing activities, roles, or security controls. It should also be reviewed after a significant security incident or when applicable privacy regulations change.

**Approval**

| Role | Name / Signature | Date |
|---|---|---|
| Project Lead | Lourd Kenneth Hugo | December 13 |
| System Administrator | Marc Christan Carolino | December 13 |
| PIC / Privacy Contact | Laurence Echipare | December 13 |

---

## Appendix A. Data Privacy Act Principles and Security Control Mapping

The following table maps KawatCamSur's controls and policy requirements to the Data Privacy Act principles of transparency, legitimate purpose, and proportionality, together with relevant security measures.

| Data Privacy Principle | Application to KawatCamSur | Related Security Measures |
|---|---|---|
| Transparency | Users must be informed about the personal information collected, its purpose, how it is processed, and relevant disclosures or retention practices. | Privacy notice, clear registration disclosures, user-facing explanations, and documented data handling procedures. |
| Legitimate Purpose | Personal information must be processed only for declared, lawful, and appropriate purposes, such as account management, sports partner discovery, and relevant application functions. | Purpose-based data collection, role-based access control, ownership checks, and restrictions on unauthorized use or disclosure. |
| Proportionality | The application must collect and retain only information that is adequate, relevant, and necessary for its intended functions. | Data minimization, data classification, limited access, retention and disposal procedures, and protection of sensitive fields. |
| Confidentiality and Security | Personal information must be protected against unauthorized access, disclosure, alteration, and destruction. | Bcrypt password hashing, hashed session tokens, Fernet encryption for the user biography field, restricted permissions, and protected audit records. |
| Integrity and Accountability | Important actions and changes must be traceable, and security controls must be reviewed and tested. | Audit logging, HMAC signatures for audit records, ownership validation, incident documentation, and security testing. |
| Availability | Application information should remain accessible to authorized users when needed. | Account recovery procedures, database backup requirements, restoration testing, and incident response procedures. |

**Implementation note:** Some measures in this policy are existing application controls, while others are requirements or recommended improvements. Their presence in this policy does not mean they have already been implemented or successfully tested.

## References

1. Republic Act No. 10173, *Data Privacy Act of 2012*.
2. National Privacy Commission, *Implementing Rules and Regulations of the Data Privacy Act of 2012*.
3. National Privacy Commission, *NPC Circular No. 2016-03: Personal Data Breach Management*.
4. National Privacy Commission, *Breach Reporting*.