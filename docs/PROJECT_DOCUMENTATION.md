# E-Wallet Management System — Project Documentation

## 1. Project Overview
The E-Wallet Management System is a web-based prototype that allows registered users to maintain a digital wallet balance, add demo funds, transfer money to other registered users, withdraw funds, and inspect transaction records. An administrator can monitor users and wallet activity. All payment activity is simulated and does not communicate with real financial institutions.

## 2. Problem Statement
Cash-based and fragmented payment records make it difficult for users to track small transfers and wallet activity in one place. The project demonstrates how a centralized digital wallet interface can provide basic account management, transaction tracking and administrative monitoring with clear validation and balance controls.

## 3. Objectives
- Provide secure account registration and login.
- Display a clear wallet balance and transaction summary.
- Demonstrate simulated top-ups, transfers and withdrawals.
- Prevent transfers and withdrawals that exceed available funds.
- Maintain searchable transaction history and downloadable receipts.
- Provide administrative visibility over users and transactions.
- Apply database design, validation and software testing principles.

## 4. Functional Requirements
| ID | Requirement |
|---|---|
| FR-01 | The system shall allow a visitor to register with name, email and password. |
| FR-02 | The system shall authenticate registered users. |
| FR-03 | The system shall display the logged-in user's wallet balance. |
| FR-04 | The user shall be able to add simulated funds within the allowed amount range. |
| FR-05 | The user shall be able to send funds to another active registered user. |
| FR-06 | The system shall reject transfers when the sender has insufficient funds. |
| FR-07 | The user shall be able to withdraw funds with a balance check. |
| FR-08 | The system shall store transaction IDs, amounts, types, status and timestamps. |
| FR-09 | The user shall search and filter their transaction history. |
| FR-10 | The user shall update profile name and change password. |
| FR-11 | The user shall download a PDF receipt for a transaction. |
| FR-12 | The admin shall view users, statistics and all transactions. |
| FR-13 | The admin shall activate or deactivate user accounts. |

## 5. Non-Functional Requirements
- **Usability:** Consistent navigation, clear status labels and understandable forms.
- **Performance:** Common dashboard and transaction queries should respond quickly for demo-scale data.
- **Security:** Password hashing, parameterized SQL and authenticated routes.
- **Reliability:** Balance changes and transaction records are committed together.
- **Maintainability:** Flask routes, templates, styles and documentation are separated.
- **Portability:** Runs on systems with Python and SQLite support.
- **Responsiveness:** Layout adapts to desktop and mobile screen sizes.

## 6. Use Case Diagram
Actors: Visitor, Registered User and Administrator.
- Visitor: Register, Login.
- Registered User: View dashboard, Add money, Send money, Withdraw, Search transactions, Download receipt, Edit profile, Change password, Logout.
- Administrator: Login, View dashboard statistics, View users, Activate/deactivate user, Monitor transactions, Logout.

See `use-case-diagram.mmd`.

## 7. Data Flow Diagrams
- **Level 0:** User/Admin exchange login, wallet and management requests with the E-Wallet System; the system reads/writes the Users and Transactions data stores.
- **Level 1:** Authentication, wallet operations, transaction management and administration are separated into processes.
See `dfd-level-0.mmd` and `dfd-level-1.mmd`.

## 8. ER Diagram
The database contains two principal entities:
- **Users:** user identity, email, password hash, role, balance, account status and creation timestamp.
- **Transactions:** unique transaction ID, owner, optional counterparty, type, amount, status, description and timestamp.
A user can own many transactions. A user can also be the counterparty of many transactions. See `er-diagram.mmd`.

## 9. Database Schema
### Users
| Column | Type | Key / Constraint | Description |
|---|---|---|---|
| id | INTEGER | PK, AUTOINCREMENT | Unique user identifier |
| name | TEXT | NOT NULL | Display name |
| email | TEXT | UNIQUE, NOT NULL | Login email |
| password_hash | TEXT | NOT NULL | Werkzeug salted password hash |
| role | TEXT | NOT NULL | `user` or `admin` |
| balance | REAL | NOT NULL, default 0, CHECK >= 0 | Prototype wallet balance |
| status | TEXT | NOT NULL | `active` or `inactive` |
| created_at | TEXT | NOT NULL | Account creation time |

### Transactions
| Column | Type | Key / Constraint | Description |
|---|---|---|---|
| id | INTEGER | PK, AUTOINCREMENT | Internal row identifier |
| txn_id | TEXT | UNIQUE, NOT NULL | Public transaction reference |
| user_id | INTEGER | FK → Users.id | Account whose history contains the row |
| counterparty_id | INTEGER | FK → Users.id, nullable | Other user for transfers |
| txn_type | TEXT | NOT NULL | Add Money, Send, Received or Withdraw |
| amount | REAL | NOT NULL, CHECK > 0 | Transaction amount |
| status | TEXT | NOT NULL | Success / Failed |
| description | TEXT | Optional | User-friendly purpose |
| created_at | TEXT | NOT NULL | Transaction timestamp |

## 10. Implementation Details
- **Frontend:** HTML5, CSS3 and vanilla JavaScript with Jinja templates.
- **Backend:** Python Flask routes and Werkzeug password utilities.
- **Database:** SQLite with foreign keys enabled.
- **Receipt:** ReportLab generates a PDF receipt on demand.
- **Payment:** Simulated wallet balance updates only; no external payment integration.

## 11. Software Testing — Test Cases
| Test ID | Test Scenario / Input | Expected Result |
|---|---|---|
| TC-01 | Login with `user@demo.com` / `user123` | User dashboard opens |
| TC-02 | Login with incorrect password | Error message; session not created |
| TC-03 | Register with a new valid email | Account is created and dashboard opens |
| TC-04 | Register using an existing email | Duplicate account is rejected |
| TC-05 | Add ₹500 to wallet | Balance increases by ₹500 and a record is stored |
| TC-06 | Send ₹200 to `aarav@demo.com` with sufficient funds | Sender decreases and recipient increases by ₹200 |
| TC-07 | Send an amount greater than wallet balance | Transfer is rejected; balances remain unchanged |
| TC-08 | Send money to unknown or inactive email | Transfer is rejected |
| TC-09 | Withdraw ₹100 with sufficient balance | Balance decreases and withdrawal record is stored |
| TC-10 | Search transaction using transaction ID | Matching transaction is displayed |
| TC-11 | Download receipt for a transaction | A PDF receipt is downloaded |
| TC-12 | Admin deactivates a user | User status changes and inactive user cannot log in |

## 12. Future Scope
- Integrate a regulated payment gateway in a production-compliant environment.
- Add OTP or multi-factor authentication.
- Add QR-code payments and contact-based transfers.
- Add email/SMS notifications and downloadable monthly statements.
- Add spending categories, budgets and richer analytics.
- Add role-based audit logs, fraud monitoring and dispute workflows.
- Deploy using HTTPS, a production WSGI server and managed database infrastructure.

## 13. Conclusion
The prototype demonstrates the core workflow of a digital wallet: authentication, balance management, peer-to-peer transfer, withdrawal and transaction tracking. It also illustrates the role of database relationships, input validation, access control and test cases in a small full-stack application.
