# Logical database
Business owns branches, counters, roles, fiscal years and invoice series. Products have SKUs, units, variants and effective-dated prices and tax classifications. Sale lines snapshot descriptions, unit scale, quantities, discounts and tax components. Store monetary results in minor units with a currency code. Use fixed-scale quantities and explicit rounding boundaries.

Unique constraints cover issuer/year/series/number and business/terminal/request key. Stock movements reference a document line, location and optional batch. Compute balance from movements and reconcile cached balances. Journal entries have at least two lines and balanced debits and credits per currency. Corrections link original postings. Audit records include actor, approval, action, reason and timestamps. Migrations carry a schema version and require a verified pre-update snapshot.

## P03 schema

Schema version 2 adds one business_setup row with a unique request UUID, JSON profile and creation timestamp. The record contains the first branch and counter until later modules introduce their own tables. An audit_event row records the local setup action. Both writes share one transaction. The version 1 migration creates an encrypted, integrity-checked snapshot before changing the schema. A failed migration leaves the earlier schema usable. Migration backups retain the customer's existing database key. Full backup lifecycle remains P08.

## P04 identity schema

Schema version 3 adds user_account, auth_session and approval_event. Usernames are unique without case sensitivity. Roles are constrained to owner, manager, cashier and accountant. Passwords use per-user random salts and scrypt with N=2^17, r=8 and p=1. Session cookie values are random and only their SHA-256 digests are stored. CSRF tokens are stored inside the encrypted database and returned only to the authenticated local browser. Sessions have a 12-hour expiry and an optional revocation timestamp. Granting an account writes the account, approval record and audit event in one transaction; a failed approval write rolls back the account. A version 2 migration first creates an encrypted, integrity-checked pre-v3 copy. Password and database-key recovery remain separate future work.

## P05 catalogue schema

Schema version 4 adds catalog_product and catalog_variant. Product and variant SKUs are unique without case sensitivity; nonempty barcodes are unique without case sensitivity across all variants. Units are constrained to each, kg, g, l, ml, m and cm. MRP, purchase and selling prices are nonnegative integer minor units. Tax class is a stored label; legal applicability and tax arithmetic belong to P06. CSV import validates every row and applies all create/update operations and its audit event in one transaction. An existing variant cannot move to another product or change its unit. The version 3 migration first creates an encrypted, integrity-checked pre-v4 copy.

Product images are decoded, resized and re-encoded as PNG or JPEG before encrypted storage. Uploads are limited to 2 MiB, decoded dimensions to 12 million pixels, and the processed file to 1 MiB. CSV does not include images. Generated barcodes are installation-local `POS` identifiers, not GS1 trade identifiers or printable label qualification. Product image parsing follows the [OWASP file upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html); external GS1 use requires the appropriate [GS1 barcode assignment](https://www.gs1us.org/upcs-barcodes-prefixes/barcode-types).
