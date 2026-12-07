# Role-Permission Test Matrix

This matrix is derived from the implemented Django role and permission code. "Verified" means an existing or newly run automated test demonstrated the behavior; "Partial" means code exists but the full browser matrix was not exercised.

| Role | Dashboard | Employee scope | Admin settings | Audit | Avatar | Status |
|---|---|---|---|---|---|---|
| Super Administrator | Permitted | Full employee access where implemented | Permitted | Permitted | Own avatar; scoped cross-user avatar according to employee scope | Partial |
| IT Administrator | Permitted | Existing implementation scope | Limited role assignment | Permitted by available permissions | Own avatar | Verified for role assignment restrictions |
| HR/Workforce Manager | Permitted | Full HR-sensitive scope where implemented | Employee and workforce operations | Permitted | Own avatar | Verified for selected authorization tests |
| Department Manager | Permitted | Department scope | Department operations | Scope-dependent | Own avatar | Partial |
| Team Leader | Permitted | Team scope | Team operations | Scope-dependent | Own avatar | Partial |
| Employee | Permitted own/account scope | Own employee record | No administrative settings | No audit modification | Own avatar | Verified for own avatar and restricted cross-user avatar |
| Intern | Permitted own/account scope | Own employee record | None | No audit modification | Own avatar | Partial |
