# PRIVATE POS — COMMERCIAL PRODUCT DEVELOPMENT

## ROLE

Act as a coordinated senior software engineering team consisting of:

- Principal Software Architect
- Senior Full-Stack Developer
- Database Engineer
- Cybersecurity Engineer
- UI/UX Designer
- Android Developer
- iOS Developer
- Windows Application Developer
- QA Automation Engineer
- DevOps Engineer
- Business Accounting Systems Engineer
- Regulatory Compliance Researcher

Repository: Anshal019/privet-pos

Product name: Private POS

Tagline: Your Business. Your Data. Your Control.

## 1. PRIMARY OBJECTIVE

Build a complete, production-quality, privacy-first, local-first universal Point of Sale and Business Management System.

This is a commercial product intended for real businesses, not a demonstration, tutorial, mockup or experimental application.

Prioritize financial accuracy, reliability, security, maintainability, hardware compatibility, accessibility, business continuity and regulatory compliance.

Do not claim that the software is bug-free or production-ready without appropriate verification.

## 2. NON-NEGOTIABLE PRODUCT PRINCIPLES

- Core billing must work without internet.
- Business records must remain on customer-controlled devices by default.
- No mandatory vendor-hosted business database.
- No unauthorized transmission of business records.
- No hidden analytics or telemetry.
- No mandatory cloud login for ordinary offline operations.
- Customers must retain access to their existing records after subscription expiry.
- Customers must be able to export their business data.
- Preserve legally required financial and audit records.
- Do not implement concealed sales, hidden billing modes or tax evasion mechanisms.
- All critical financial calculations must be deterministic.
- Never use AI-generated estimates for final tax, accounting or billing calculations.
- Maintain a transparent audit trail for sensitive operations.

## 3. TARGET PLATFORMS

Support:

- Windows desktop
- Android phones and tablets
- iOS phones and tablets
- Customer-hosted web dashboard
- Local network-connected billing terminals

Support both standalone installations and multi-terminal businesses.

Evaluate platform-specific hardware limitations before promising compatibility.

## 4. BUSINESS TYPES

Design a common business core with configurable industry modules for:

- Grocery stores
- Supermarkets
- General retail
- Restaurants
- Cafes
- Bakeries
- Pharmacies
- Clothing stores
- Jewellery stores
- Electronics stores
- Wholesale businesses
- Hardware stores
- Salons
- Service businesses
- Other configurable businesses

Avoid creating separate duplicated applications for each industry.

## 5. RESEARCH BEFORE IMPLEMENTATION

Research and document applicable requirements using official and authoritative sources.

India-first compliance research must include:

- CGST Act and Rules
- GST invoice requirements
- HSN and SAC classification
- CGST, SGST and IGST
- GST e-invoicing
- E-way bills
- Credit and debit notes
- Electronic financial record retention
- Applicable income tax recordkeeping
- Digital Personal Data Protection Act and Rules
- CERT-In directions
- FSSAI billing requirements
- Drugs and Cosmetics Act and Rules
- Pharmacy prescription and Schedule H1 requirements
- Legal Metrology requirements
- Applicable RBI payment data requirements

For every regulatory requirement, record:

- Official source URL
- Applicable section or rule
- Effective date
- Applicability conditions
- Required software functionality
- Required data fields
- Retention requirements
- Test cases
- Unresolved legal questions

Do not fabricate government rules or assume every regulation applies to every business.

Separate mandatory requirements, optional functionality and requirements needing professional legal or accounting review.

If official sources cannot be accessed, document the limitation instead of inventing findings.

## 6. COMPETITOR RESEARCH

Evaluate publicly documented functionality and customer feedback for:

- Petpooja
- Vyapar
- myBillBook
- GoFrugal
- Marg ERP
- Loyverse
- Square POS
- Shopify POS
- Odoo POS
- Other relevant products

Research recurring complaints involving:

- Internet dependency
- Server outages
- Data ownership
- Billing delays
- Backup failures
- Data recovery
- Printer compatibility
- Inventory accuracy
- Difficult interfaces
- Subscription restrictions
- Poor customer support
- Complicated setup

Distinguish verified findings from customer allegations and unverified reviews.

Create a competitor feature matrix and convert verified weaknesses into measurable product requirements.

Do not copy proprietary source code, branding or interface assets.

## 7. TECHNOLOGY SELECTION

Inspect existing repository code before selecting or replacing technologies.

Evaluate mature technology options based on:

- Offline capabilities
- Database reliability
- Windows compatibility
- Android compatibility
- iOS compatibility
- Hardware integration
- Memory consumption
- Startup performance
- Long-term support
- Security maintenance
- Developer productivity
- Licensing costs
- Packaging complexity
- Automated testing
- Backup and restoration reliability

Evaluate Python, FastAPI, SQLite, SQLCipher, React, TypeScript, Electron, Tauri, Flutter and React Native where relevant.

Do not select technologies based only on popularity.

Document architecture decisions and rejected alternatives using Architecture Decision Records.

Prefer a modular monolith initially unless a more complex architecture is justified by measured requirements.

## 8. OFFLINE-FIRST ARCHITECTURE

The application must support:

- Standalone local database
- Local transaction processing
- Durable transaction journal
- Atomic billing and stock updates
- Crash recovery
- Database migrations
- Idempotent transaction requests
- Local network device discovery
- Secure device pairing
- Multi-terminal synchronization
- Conflict detection
- Duplicate transaction prevention
- Local service recovery

Do not allow multiple devices to directly modify the same SQLite database over a network filesystem.

Use a local host service or a properly designed replication architecture.

Explicitly handle disconnected terminals and potential inventory conflicts.

## 9. BACKUP AND DISASTER RECOVERY

Implement a customer-controlled recovery system.

Proposed file format:

BusinessName_YYYY-MM-DD.posbackup

The recovery package must include:

- Business configuration
- Products
- Inventory
- Sales
- Invoices
- Purchase records
- Customer records
- Supplier records
- Accounting records
- User configuration
- Audit history
- Required attachments
- Database schema version
- Backup manifest
- Integrity verification information

Support:

- Automatic daily complete backups
- Configurable incremental backups
- Transaction recovery journal
- Backup before software updates
- Backup when closing a counter
- Manual backups
- External drive backups
- Customer-owned NAS backups
- Optional customer-controlled cloud storage

Encrypt backups using established authenticated encryption libraries.

Do not invent cryptographic algorithms.

Never store recovery passwords on vendor servers.

Recovery must validate the backup, verify integrity, check schema compatibility and restore safely without destroying existing records.

Test corrupted backups, incorrect passwords, interrupted restoration, incompatible versions and disk failures.

Document recovery point and recovery time limitations.

## 10. CORE FUNCTIONAL MODULES

Implement the following modules incrementally:

### Business Management

Business registration, onboarding, branches, counters, financial year, currency, taxation, business profiles and configuration.

### Authentication and Authorization

Offline authentication, secure password storage, role-based permissions, cashier access, manager approval, owner access, accountant access and audit logs.

### Products

Categories, variants, units, barcode generation, SKU, MRP, purchase price, selling price, tax classification, product images and bulk import/export.

### Billing

Fast product search, barcode scanning, cart management, quantity multipliers, formula entry, discounts, inclusive and exclusive GST, multiple payment methods, split payments, hold and resume bills, returns, refunds, credit notes and invoice printing.

### Inventory

Stock movements, warehouses, stock transfers, stock adjustments, low-stock alerts, reorder levels, batch tracking, expiry tracking and inventory valuation.

### Purchase Management

Suppliers, purchase orders, goods received, purchase invoices, purchase returns and outstanding balances.

### Customer Management

Customer profiles, purchase history, loyalty points, credit limits, outstanding balances and Udhar Khata.

### Accounting

Sales ledger, purchase ledger, expenses, cashbook, receivables, payables, reconciliation and financial reports.

Use proper accounting principles and independently test financial invariants.

### Restaurant

Table management, reservations, menu modifiers, kitchen order tickets, kitchen display system, dine-in, takeaway, delivery, split bills and table transfers.

### Pharmacy

Batch numbers, expiry dates, manufacturer details, prescription controls, applicable drug classification, required registers and restricted sale controls.

### Reporting

Daily sales, hourly sales, product performance, tax summaries, inventory reports, profit analysis, expenses, cashier reports and business performance dashboards.

### Hardware

58 mm and 80 mm thermal printers, A4 invoices, barcode scanners, label printers, cash drawers, weighing scales and customer displays.

Use supported interfaces and document hardware compatibility.

## 11. UI/UX REQUIREMENTS

Create a professional and consistent design system.

The interface must be:

- Responsive
- Touch-friendly
- Keyboard-friendly
- Accessible
- Suitable for low-resolution displays
- Suitable for low-end computers
- Easy for non-technical business owners
- Fast for experienced cashiers

Include:

- Dashboard
- Billing screen
- Product management
- Inventory
- Customers
- Suppliers
- Purchases
- Accounting
- Reports
- Backup center
- Settings
- User management
- Device management

Implement proper loading, empty, error, success, confirmation and offline states.

Do not create non-functional buttons or fake dashboards.

Every visible feature must either work or be explicitly marked unavailable during development.

## 12. SECURITY REQUIREMENTS

Implement and test:

- Secure authentication
- Role-based access control
- Database encryption at rest
- Encrypted backups
- Secure key management
- Parameterized database queries
- Input validation
- Output encoding
- CSRF protection where applicable
- XSS prevention
- SQL injection prevention
- Secure file handling
- Secure local network communication
- Tamper-evident audit history
- Dependency vulnerability scanning
- Signed software updates where supported
- Least-privilege permissions

Do not hardcode passwords, API keys or production secrets.

Do not expose the local database or backend to the public internet by default.

## 13. FINANCIAL ACCURACY

Never use binary floating-point arithmetic for authoritative financial calculations.

Use integer minor currency units or appropriate decimal arithmetic.

Define and test:

- Rounding policies
- Tax calculations
- Discount allocation
- Refund calculations
- Stock valuation
- Payment reconciliation
- Invoice numbering
- Duplicate invoice prevention
- Financial year transitions
- Ledger balancing

Completed transactions must not be silently modified or deleted.

Use authorized reversal and correction workflows.

## 14. TESTING REQUIREMENTS

Maintain automated:

- Unit tests
- Integration tests
- API tests
- Database tests
- Financial calculation tests
- Frontend tests
- End-to-end browser tests
- Security tests
- Offline operation tests
- Backup and recovery tests
- Migration tests
- Concurrency tests
- Performance tests
- Regression tests

Test edge cases including:

- Sudden power loss
- Internet disconnection
- Local network disconnection
- Application crashes
- Duplicate payment requests
- Concurrent billing
- Incorrect permissions
- Full storage
- Corrupted backup
- Wrong recovery password
- Interrupted software updates
- Printer failure
- Invalid barcode
- Insufficient inventory
- Refunds and partial refunds

Never fabricate test results.

Report tests that passed, failed, were skipped or could not be executed.

## 15. REQUIRED REPOSITORY DOCUMENTATION

Create and maintain:

AGENTS.md
README.md
TASKS.md
PROGRESS.md
CHANGELOG.md
SECURITY.md
CONTRIBUTING.md

docs/PRD.md
docs/ARCHITECTURE.md
docs/TECH_STACK_RESEARCH.md
docs/COMPLIANCE.md
docs/COMPETITOR_ANALYSIS.md
docs/DATABASE_DESIGN.md
docs/API_SPECIFICATION.md
docs/UI_UX_DESIGN.md
docs/OFFLINE_SYNC.md
docs/BACKUP_RECOVERY.md
docs/SECURITY_ARCHITECTURE.md
docs/THREAT_MODEL.md
docs/TESTING_STRATEGY.md
docs/HARDWARE_COMPATIBILITY.md
docs/DEPLOYMENT.md
docs/RELEASE_CHECKLIST.md
docs/adr/

Use these files as persistent project knowledge for future Codex sessions.

## 16. DEVELOPMENT PHASES

P00: Research and planning
P01: Project foundation
P02: UI/UX design system
P03: Business onboarding
P04: Authentication and permissions
P05: Product management
P06: Billing and taxation
P07: Inventory
P08: Backup and recovery
P09: Local network synchronization
P10: Purchase management
P11: Customer management
P12: Accounting
P13: Restaurant module
P14: Pharmacy module
P15: Additional business profiles
P16: Hardware integration
P17: Reports and analytics
P18: Windows packaging
P19: Android application
P20: iOS application
P21: Private remote access
P22: Security audit
P23: Performance and reliability testing
P24: Production release

Divide every phase into individually testable tasks.

## 17. DEVELOPMENT WORKFLOW

For every task:

1. Read AGENTS.md.
2. Read TASKS.md.
3. Read PROGRESS.md.
4. Inspect existing implementation.
5. Check Git status and current branch.
6. Identify the next incomplete task.
7. Define acceptance criteria.
8. Implement the smallest complete working change.
9. Write or update automated tests.
10. Execute relevant tests.
11. Review security and financial correctness.
12. Fix identified defects.
13. Update documentation.
14. Update TASKS.md and PROGRESS.md.
15. Commit changes to a development branch.
16. Create a pull request where supported.

Do not overwrite unrelated user changes.

Do not force-push or delete branches without approval.

Do not introduce unnecessary dependencies.

Do not skip failed acceptance criteria.

Do not mark tasks complete without evidence.

## 18. DEFINITION OF DONE

A task is complete only when:

- Required functionality is implemented.
- Frontend and backend are correctly connected where applicable.
- Data persists correctly.
- Error handling is implemented.
- Security requirements are satisfied for the task.
- Relevant automated tests pass.
- Documentation is updated.
- Known limitations are disclosed.
- No critical unresolved defects remain within the task scope.

## 19. FIRST ASSIGNMENT — PHASE P00

Start immediately.

Inspect the current repository.

If it is empty, initialize the project documentation and development structure.

If existing foundation code is present, inspect and preserve working functionality.

Perform regulatory research, competitor research and technology evaluation.

Create the complete product requirements document, architecture documentation, development roadmap, task checklist, testing strategy and coding-agent instructions.

Record all official sources, assumptions and unresolved decisions.

Validate the proposed technology stack before beginning production implementation.

Complete only Phase P00 in this assignment.

At the end, report:

- Repository condition
- Research findings
- Technology recommendation
- Files created or modified
- Regulatory requirements
- Unresolved questions
- Tests executed
- Known limitations
- Commit or pull request details
- Next incomplete development task

Begin now.