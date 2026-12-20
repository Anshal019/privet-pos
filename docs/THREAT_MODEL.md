# Threat model
| Threat | Control | Verification |
|---|---|---|
| Stolen terminal | Encrypted store and screen lock | Restore requires authorized key |
| Cashier changing a receipt | Append-only corrections and role checks | Cashier cannot edit a posted document |
| Lost response during checkout | Atomic result and request key | Replay yields one invoice |
| Unauthorized LAN client | Host confirmation and revocable device identity | Revoked device cannot post |
| Malformed backup | Bounded extraction and staging | Reject invalid package while live store remains readable |
| Compromised update | Signed manifest and pre-update backup | Reject unsigned release |
| Sensitive diagnostics | Minimal local logs and explicit export | Check exported bundle for secrets and personal data |
