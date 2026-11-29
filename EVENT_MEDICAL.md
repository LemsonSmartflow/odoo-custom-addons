# Event Medical Services — dedicated demo branch

This branch exists only for the emergency / event medical services demonstration.

## Contents

```
kem_event_medical/     the only addon on this branch
EVENT_MEDICAL.md       this file
```

No car rental addons, no local compose file. A fresh Odoo.sh database built from
this branch therefore contains only the Event Medical application and its
fictional demonstration data.

## What the addon does

One Odoo addon: `kem_event_medical`. It provides:

- **Event Bookings** — the 10-stage event workflow, crew, vehicles, quotation link
- **Operational Jobs** — the deployment status workflow
- **Documents** — document register
- **Dashboard** — live figures from bookings, jobs, fleet, stock and accounting
- **Website Leads** — public enquiry form at `/event-medical/enquire`, CRM
  opportunities and draft bookings, plus the qualification queue
- **Connected Applications** — links to CRM, Sales, Employees, Fleet, Inventory,
  Maintenance, Invoicing, Planning, Documents and Sign

## Dependencies

Standard: CRM, Sales, Contacts, Employees, Fleet, Inventory, Maintenance,
Project, Accounting, Expenses, Website, Website CRM.

Enterprise: Planning, Documents, Sign.

Optional: Field Service (jobs create Field Service tasks only when that app is
installed).

## Demonstration data

- `demo/company.xml` renames the main company to *Kalahari Emergency & Event
  Medical Services (Pty) Ltd*.
- `demo/demo_data.xml` creates fictional customers, opportunities, service
  products, quotations, crew, vehicles, bookings, jobs and documents.

Both load **only when the database is created with demo data enabled**, which is
the default for Odoo.sh development builds.

Odoo.sh cannot be configured to skip demo data on a development branch, so
this branch includes a `post_init_hook` that removes Odoo's own demo records
(demo employees, partners, products, leads, etc.) after our demo data loads.
It keeps our records, the company and its partner, and the admin/root users.
The hook is a no-op when demo data is not loaded.

## Odoo.sh

Push to this branch, then on Odoo.sh use **+** under *Development* and select
this branch (or **Rebuild** an existing build of it). Odoo.sh creates a fresh
database with demo data automatically.
