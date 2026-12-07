# Internationalisation Report

## Status

Partially complete. The infrastructure, locale catalogue, selector, persisted preference, and RTL foundation are implemented and live-tested. Broad page-specific catalogue coverage remains incomplete.

## Supported locales

English, French, Arabic, Spanish, Portuguese, German, Simplified Chinese, and Hausa.

## Implemented

- Next-intl provider under the authentication provider.
- Locale persisted in local storage and the authenticated preference API.
- Document `lang` and `dir` updates.
- Arabic RTL document direction and workspace-side overrides.
- Locale-aware date and time formatting.
- Locale/timezone-aware shared date formatter.
- Supported locale and IANA timezone validation in the backend.
- Native locale names in selectors.

## Live verification

- Arabic selection changed navigation and dashboard headings.
- Arabic date formatting was displayed.
- Mobile navigation remained usable at 390 by 844.
- English and French selectors were available.

## Remaining limitation

Several non-core module forms and tables still contain untranslated user-interface copy. This is a partial catalogue integration, not a claim of complete localisation.

## Audit

Automated coverage cannot accurately translate all dynamic user-entered text. The following visible user-interface areas remain only partially covered:

- Several module-specific page headings and form fields.
- Some status labels and confirmation-dialog text.
- Some validation and server-returned strings.

The catalogue, locale persistence and RTL foundation cover the authentication, shell, dashboard, employee-directory and shared status infrastructure. No machine-translated placeholders are presented as evidence of complete localization.
