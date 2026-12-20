# Competitor evidence and product decisions
Vendor documentation describes supported behavior. No product was installed or independently benchmarked for this review.

| Product and evidence | Documented scope | Private POS acceptance target |
|---|---|---|
| [Petpooja](https://www.capterra.in/software/172163/petpooja-restaurant-management-platform) | Restaurant billing, inventory and online orders. Individual reviewers describe printer mapping and differing support experiences | Recover from an unavailable kitchen printer without losing or double-sending an order |
| [Vyapar](https://vyaparapp.in/use-cases/offline-billing) | Offline invoices with subsequent sync | Post and reprint a cash receipt with WAN disconnected |
| [myBillBook](https://mybillbook.in/) | Barcode POS, multiple tenders, stock updates and counter sync | Reconcile two counters to one movement history |
| [GoFrugal](https://community.gofrugal.com/portal/en/kb/gofrugalretaileasy/configurations/gst-calculations/articles/offline-billing-9-4-2023) | Configured clients can bill during server loss and upload later | Distinguish host loss from WAN loss and prevent overselling on reconnect |
| [Marg ERP](https://margcompusoft.com/m/batch-and-expiry-tracking-in-pharma-software/) | Batch and expiry tracking for pharmacies | Trace a returned item to its original batch |
| [Loyverse](https://help.loyverse.com/help/offline-work-of-pos) | Offline sales and shifts, refunds unavailable offline | With host reachable and WAN off, post an authorized cash refund exactly once |
| [Square US](https://squareup.com/help/us/en/article/7777-process-card-payments-with-offline-mode) | Offline processing depends on device and tender | Withhold a settled status until the processor confirms |
| [Shopify POS](https://help.shopify.com/en/manual/sell-in-person/shopify-pos/selling-offline/offline-features) | Login requires internet to import products | Cold-start a configured standalone counter and sign in offline |
| [Odoo POS](https://www.odoo.com/documentation/saas-19.3/applications/sales/point_of_sale.html) | Browser POS tolerates temporary outages | Complete keyboard-only checkout on a locally served client |

The Petpooja review sample includes a support-delay allegation and positive integration feedback. Neither establishes frequency. Outage rates, billing delays, ownership disputes, backup failures, difficult setup, inventory inaccuracies and subscription lockout remain unverified across vendors. Test these risks directly: restore to a clean device, time first sale and catalog search, reconcile movements after contention, and export all business records after entitlement expiry. Record product edition, country and version before making comparative claims.
