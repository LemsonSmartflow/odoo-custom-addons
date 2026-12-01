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
Project, Accounting, Expenses, Website, Website CRM, eCommerce.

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

A **hero event** (`demo/hero_data.xml`) is fully worked end to end: Won
opportunity, confirmed quotation, completed booking with crew and two
ambulances, completed job, signed agreement, service report and posted invoice.

## Lead sources and notifications

- Website form at `/event-medical/enquire` lists **published Odoo products**
  from the `Event Medical Services` product category, with their catalogue
  prices. These are real records in Sales → Products, published through
  Odoo eCommerce (`is_published`). The customer ticks the ones they need;
  submission creates a CRM **opportunity**, a **sale quotation** containing
  exactly those product records, a linked draft booking, a bell notification
  and a To Do activity for the assigned user. Adding or changing a service is
  done in Sales → Products — it then appears on the website automatically.
- `/event-medical/services` shows the same service catalogue as a public page.
- Emails to `event-medical@<catchall domain>` create opportunities tagged
  **Email Enquiry** via an Odoo `mail.alias`; an automated action notifies the
  assigned user. Both sources have their own menu under Event Medical.

## Vehicle duty status

Fleet vehicles use three operational states: **Available**, **On Duty** and
**Maintenance**. When an operational job is moved to Dispatched, En Route or
On Site, its allocated vehicles automatically switch to **On Duty**. Completing
or cancelling the job returns them to **Available**. The dashboard shows all
three counts.

## Branded PDF reports

Two QWeb PDF reports are available from the booking form and the Print menu:
**Booking Confirmation** and **Service Report**. Both use Odoo's external
layout, so the company logo and address appear automatically.

## Odoo.sh

Push to this branch, then on Odoo.sh use **+** under *Development* and select
this branch (or **Rebuild** an existing build of it). Odoo.sh creates a fresh
database with demo data automatically.
