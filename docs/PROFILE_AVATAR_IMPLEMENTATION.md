# Profile Avatar Implementation

## Status

Implemented and verified through Django tests and live browser QA.

## Supported sources

- Uploaded JPEG, PNG, or WebP files.
- HTTP or HTTPS image URLs.

## API behaviour

- Users can update or remove only their own avatar.
- Uploaded avatars are limited to 5 MiB and 4096 by 4096 pixels.
- File content is verified with Pillow rather than relying on the extension.
- Upload filenames use safe UUID-based names.
- Uploaded images are served through an authenticated avatar endpoint with private cache headers.
- Remote URLs are accepted only with HTTP or HTTPS and without embedded credentials or localhost targets.
- The backend does not fetch arbitrary remote URLs.
- Employee avatar visibility is constrained by the existing employee scope.

## Frontend behaviour

- Profile settings provide file selection and URL entry.
- File and URL choices show a local preview.
- ProfileAvatar provides initials fallback and handles image-load failures.
- The avatar appears in the application header, profile menu, settings, employee directory, and employee profile.

## Verification

- Valid upload, invalid bytes, invalid URL, cross-user access, preference, removal, and malformed-invitation tests pass.
- Live browser QA verified URL preview, URL persistence, removal confirmation, and fallback initials.
