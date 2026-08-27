# RestoMax — Role-Based Restaurant Management System

A full-stack restaurant platform: contactless QR ordering, a live six-state order
lifecycle, JWT auth with six roles, payments, reservations, inventory, and a
management analytics dashboard with exportable reports.

**Stack:** Django 5 + Django REST Framework + SimpleJWT (backend) · React 19 + Vite +
Tailwind v4 + Chart.js (frontend) · SQLite (dev) / PostgreSQL-ready · Docker.

---

## Quick start (without Docker)

### 1. Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py shell < seed.py                      # demo data + accounts
python manage.py runserver                            # http://localhost:8000
```

### 2. Frontend (new terminal)
```bash
cd frontend
npm install
cp .env.example .env
npm run dev                                           # http://localhost:5173
```

Open **http://localhost:5173**.

## Quick start (with Docker)
```bash
docker compose up --build
# client → http://localhost:5173   api → http://localhost:8000
```

---

## Two logins

**Customers** log in with **phone + OTP** (no password). **Staff** log in with
**email + password**.

### Staff accounts — password `Passw0rd!`  (login at `/staff/login`)

| Role     | Email                   | Lands on            |
|----------|-------------------------|---------------------|
| Admin    | admin@restomax.dev      | Management dashboard|
| Manager  | manager@restomax.dev    | Management dashboard|
| Chef     | chef@restomax.dev       | Kitchen display     |
| Waiter   | waiter@restomax.dev     | Floor & billing     |
| Cashier  | cashier@restomax.dev    | Floor & billing     |

### Customers — phone + OTP (login at `/login`)

Any phone number works. In **console mode** (default) the OTP is printed to the
backend terminal *and* shown on screen in dev, so you can test without real SMS.

---

## OTP / SMS setup

Default is `OTP_PROVIDER=console` — no keys needed, code shows in the server console.
To send real SMS, copy `backend/.env.example` to `backend/.env` and set:

- **Twilio:** `OTP_PROVIDER=twilio` + `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`,
  `TWILIO_FROM_NUMBER`. Then `pip install twilio`.
- **MSG91:** `OTP_PROVIDER=msg91` + `MSG91_AUTH_KEY`, `MSG91_TEMPLATE_ID`.
  Then `pip install requests`.

---

## Try the QR → order flow

1. **Scan the table QR** (or open `/scan?table=3`) → phone login screen shows "Table 3".
2. Enter phone → get OTP (dev: shown on screen / in backend console) → verify.
   You're now logged in **and bound to Table 3**.
3. **Menu** shows what's available and what's not; add items → **Cart** →
   apply `WELCOME10` (10% off) → place order. 5% GST added; it's billed to your table.
4. **Customer dashboard** shows your live order moving through a status timeline.
5. Log in as **chef** (`/staff/login`) → the **Kitchen Display** kanban shows the order;
   advance it Accepted → Preparing → Ready.
6. Log in as **waiter** → mark Delivered, take a Cash/UPI payment.
7. Log in as **manager** → KPIs update, download the PDF/Excel report.

---

## API surface (all under `/api/`)

`auth/` — staff: login, register, refresh, profile, change/forgot/reset password;
customer: `otp/request/`, `otp/verify/` (verify optionally binds a table) ·
`categories/` · `menu/` · `cart/` (+ add, items, merge) · `orders/` (+ checkout,
transition) · `payments/` · `tables/` (auto-QR, `my-session/`, `leave/`) ·
`reservations/` (+ approve/reject) · `inventory/` (+ low_stock) · `suppliers/` ·
`feedback/` · `notifications/` · `dashboard/` · `reports/sales/{pdf,excel}/`.

Django admin at `/admin/` (log in as the admin account).

---

## Architecture notes

- **Custom user** keyed on email with a six-value `role` field; a signal auto-creates
  the matching Customer/Employee profile.
- **Seven permission classes** (`IsAdmin`, `IsManager`, `IsChef`, `IsWaiter`,
  `IsCashier`, `IsCustomer`, `IsStaffUser`, plus `IsAdminOrManager`) enforce RBAC.
- **Order lifecycle** is a guarded state machine — illegal transitions return 400;
  terminal states release the table.
- **Checkout** is one atomic operation: order-number generation, coupon, 5% GST on the
  discounted subtotal, table occupancy, cart clear, staff notification, loyalty points.
- **Dual-mode cart:** DB-backed for authenticated users, `X-Session-ID`-keyed for guests,
  merged on login.
- **Querysets are role-scoped:** customers see only their own orders, chefs see the
  kitchen pipeline, managers/admins see everything.

---

## What's included vs. what to extend

**Fully implemented and tested:** the entire backend (16 apps, JWT + RBAC, cart,
order lifecycle, payments, QR tables, reservations, inventory, suppliers, feedback,
notifications, analytics, PDF/Excel reports) and a working React client covering
browsing, cart, checkout, auth, and all four role dashboards.

**Good next extensions:** image uploads for menu/categories, a richer reservations UI,
websocket push for live order updates (currently short-polling), employee CRUD screens,
per-item review UI, and email delivery for password reset (the dev endpoint returns the
token directly).

> Built from the internship report as a runnable reference implementation — the core is
> real and verified end-to-end, and the structure mirrors the report so the remaining
> screens are straightforward to add.
