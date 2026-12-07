# BN2 Workforce — Prototype Implementation Status

**Status:** Isolated, non-production prototype  
**Date:** 2026-12-06  
**Official Phase 3 entry gate:** **Failed** (0 of 4 Phase 2 sign-offs; 0 of 41 decisions approved)

## What this is

This repository now contains an independent, fictional-data prototype of BN2 Workforce. It exists to demonstrate the application and validate the documented workflows. It is **not** an approved BN2 production system.

## What this is not

- It is not evidence that the official Phase 3 gate has passed.
- It does not change any Pending decision in `docs/DECISION_REGISTER.md`.
- It does not record any Phase 2 approval.
- It does not connect to BN2 production systems, real employee records, or real credentials.
- It does not define official BN2 HR policy, statutory leave entitlements, or legal requirements.

## Prototype conventions

- All people, candidates, documents, and records are fictional.
- The application displays a persistent **Prototype** label.
- Roles and permissions are prototype configuration derived from the proposed catalogue, not approved BN2 policy.
- Compensation and payroll are deliberately **not implemented** because DR-04 remains Pending.
- Leave types are configurable demo data, not statutory entitlements.
- Password reset is shown as unavailable unless an email provider is configured.

## Local environment

- Backend: Django 5.2 LTS + Django REST Framework + PostgreSQL 19 (project-local cluster on port 5433).
- Frontend: Next.js + React + TypeScript + Tailwind CSS.
- The project-local PostgreSQL cluster lives in `.pgdata/` and is excluded from version control.

## Gate relationship

The implementation is deliberately isolated so that prototype work cannot be mistaken for authorised delivery. Official Phase 3 work still requires the approvals listed in `docs/PHASE_3_GATE_STATUS_REPORT.md`.
