# Remediation Register

| Issue ID | Severity | Module | Finding | Root cause | Correction | Status |
|---|---|---|---|---|---|---|
| REM-001 | High | Password recovery | Recovery endpoints did not exist and the frontend showed an unavailable state | Previous implementation was intentionally 503 | Added signed reset request, validate and confirm endpoints and reset UI | Fixed |
| REM-002 | High | Password reset security | UID/token confirmation could produce server errors | Missing UID decode import | Added `urlsafe_base64_decode` and malformed UID handling | Fixed |
| REM-003 | Medium | Password reset UX | Reset component could retain checking state | Missing-link branch set state in effect | Reworked initial checking state and async validation | Fixed |
| REM-004 | Medium | Internationalisation | Secondary modules contain hardcoded English text | Catalogue and shared components cover only part of the UI | Existing eight-locale infrastructure retained; broad coverage partially audited | Open/partially complete |
| REM-005 | Medium | Role QA | Browser matrix remains incomplete | Full role-specific workflow acceptance requires extensive fixtures and repeated browser sessions | Backend permission tests remain available; matrix documented below | Partially verified |
| REM-006 | Medium | Previous HTML QA | Encoding corruption and base64 duplication | Report was generated without stable UTF-8 relative-link handling | Rebuilt report with UTF-8 meta and relative screenshot links | Fixed |
| REM-007 | External | Email delivery | No real email provider | No approved provider or credentials | Configure `DJANGO_EMAIL_BACKEND`, sender and provider environment values | External decision required |
| REM-008 | External | Production media/security | Private object storage and malware scanning are not configured | External infrastructure is not authorised | Documented as deployment blocker | External decision required |
