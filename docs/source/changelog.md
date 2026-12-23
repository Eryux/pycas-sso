# Changelog

All notable changes to PyCAS-SSO are documented here.

This project follows [Keep a Changelog](https://keepachangelog.com/) and [Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-23

### Fixed
- Fixed `CASServiceAuthentication` dependency in FastAPI integration to use `settings.cas_version` instead of `self.CAS_VERSION`.

## [1.0.0] - 2026-12-19

### Added
- **Django integration** (`pycas_sso.apps.django`) with authentication backend, sync/async views, configuration helpers, and proxy support middleware/model.
- **Django REST Framework integration** (`pycas_sso.apps.rest_framework`) with `CASProxyTicketAuthentication`.
- **Flask integration** (`pycas_sso.apps.flask`) with extension, blueprint views, callbacks, configuration helpers, and `@proxy_ticket_required`.
- **FastAPI integration** (`pycas_sso.apps.fastapi`) with `setup_pycas`, Pydantic-based `CASSettings`, URL helpers, and async authentication dependencies.
- **`httpx2` HTTP client support** alongside `httpx`, `requests`, and `aiohttp`.
- Support for passing extra query parameters (`extra_params`) to `login_form_url()`.

### Changed
- Raised the minimum required Python version to **3.11** and updated the test matrix.

### Fixed
- Fixed `requests.Session` initialization in `CASClient_Requests.__init__`.
- Replaced deprecated `asgiref.sync.iscoroutinefunction` usage.
- Removed unused `urlparse` import from `pycas_sso/schemas.py`.

## [0.1.0] - 2026-02-14

### Added
- Initial CAS client implementation.
- Support for `httpx`, `requests`, and `aiohttp` HTTP clients.
- Documentation and quickstart guide.

[1.0.1]: https://github.com/unguestapp/pycas-sso/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/unguestapp/pycas-sso/compare/v0.1.0...v1.0.0
[0.1.0]: https://github.com/unguestapp/pycas-sso/releases/tag/v0.1.0
