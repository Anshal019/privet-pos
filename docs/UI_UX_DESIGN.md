# Cashier and owner workflows
Open billing with search focused. Scanning adds one unit and returns focus to input. Keyboard users can change quantity, remove an item, inspect taxes and tender without a pointer. Announce cart changes and errors to assistive technology. Keep totals and payment status visible on narrow screens.

Owner navigation groups catalogue, inventory, customers, suppliers, purchases, accounting and reports. Settings contains users, devices and backup center. Show last verified restore point and destination. Distinguish empty data, permission denial, lost host, lost internet and failed payment. Preserve draft input on errors. Confirm irreversible postings and show linked correction actions on completed receipts. Only expose implemented workflows.

## P02 implementation

React and TypeScript compile to local assets bundled inside the Python wheel. The host redirects its root to /ui/. The overview shows the real host connection and labels future business modules as in development. The design-system page provides a clearly identified practice basket and feedback previews. Practice data lives in component memory, survives connection loss and is cleared by page reload. It never creates a sale or changes inventory.

The visual system uses dark green navigation, light neutral surfaces, a 14-pixel panel radius and system fonts. Color, border and radius tokens live in frontend/src/styles.css. Primary actions, secondary actions, invalid fields and disabled controls share consistent styles. Buttons meet a 44-pixel minimum height. Layouts adapt at 1000 and 600 pixels and were checked down to 320 pixels.

Use native labels and controls. Tab follows document order. Enter submits item entry and returns focus to search. A failed entry displays a persistent alert linked to the inputs. Status announcements use polite live regions. Confirmation starts on the cancel action, keeps Tab within the dialog, closes on Escape and restores focus. A skip link reaches the main landmark. Review patterns against the [W3C dialog guidance](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) and [alert guidance](https://www.w3.org/WAI/ARIA/apg/patterns/alert/).

Host status comes from /health with a four-second timeout and periodic checks. Browser network status is presented separately. Input remains editable when the host cannot be reached. An already loaded UI can display its offline state. A fully disconnected browser cannot load a new page from an unavailable host.

## Verification

Eight browser tests cover keyboard entry, validation, modal focus, connection failure/recovery, browser offline events, accessibility-tree names and six feedback states at 320, 768, 1024 and 1440 pixels. Axe reported no violations in the tested states. Desktop and narrow screenshots were inspected. Automated tree and live-region verification passed. Spoken output with Narrator or NVDA remains unverified, so the screen-reader acceptance task stays open.

## P03 onboarding

The overview presents a business setup form until installation is complete. Fields include business identity, address, first branch and counter, currency, fiscal year and GST registration. A review step displays every value before confirmation. After saving, the page displays the persisted profile and moves focus to the confirmation heading. The form keeps entered values when the host cannot be reached. The client reuses a UUID after an uncertain response so a retry retrieves the original result. Duplicate setup shows the existing profile. Chrome onboarding and accessibility checks passed. Spoken screen-reader behavior awaits the user's Windows check.
