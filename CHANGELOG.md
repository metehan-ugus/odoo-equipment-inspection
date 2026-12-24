# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Odoo modules carry the Odoo version in front of their own, so 1.0.0 is written as 20.0.1.0.0 in the module's manifest.

## [1.0.0] - 2026-12-24

First release, for Odoo 20 Community.

### Added

- Inspections of equipment, with a date, an inspector, a result (to do, passed or failed) and notes.
- An inspection interval on equipment, and the last and next inspection dates worked out from it.
- An "Inspection Overdue" filter on the equipment list. It also finds equipment that has an interval but was never inspected.
- A button on a failed inspection that opens one corrective maintenance request, with the inspection notes in it.
- Access rules: every employee can record inspections, only equipment managers can delete them, and people see the inspections of the companies they are working in, plus those of equipment without a company.
- A Turkish translation.
- A demo that starts with one Docker command.

[1.0.0]: https://github.com/metehan-ugus/odoo-equipment-inspection/releases/tag/v1.0.0
