# Deployment plan
Install the service and local UI under a least-privilege OS account. Place encrypted data on local storage with owner-controlled backups. Bind loopback initially. LAN setup explicitly enrolls terminals and selects an interface. Keep customer-hosted dashboard access scoped to roles. Establish signed packages, repeatable builds, dependency inventory and rollback before distributing installers. Mobile signing and store distribution require separate device validation.

## P01 executable

Build using uv build. Install the wheel with its locked dependencies on Python 3.12. Launch private-pos --database business.db and retain the customer-supplied hexadecimal key. The service binds 127.0.0.1:8765 and validates the database before readiness. Stop with Ctrl+C. Restart with the same path and key. Preserve database journal files after an unexpected stop. Keep the containing directory customer-controlled. Automated OS credential provisioning remains pending.
