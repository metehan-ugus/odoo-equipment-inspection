# Roadmap

## 1.0

- [x] Inspections with a result, and the next date on equipment
- [x] One corrective request per failed inspection
- [x] Negative intervals are refused
- [x] Turkish translation
- [x] Demo with one command, README with screenshots
- [ ] Filter for overdue equipment

The filter is done when:

- Maintenance > Equipment has an "Inspection Overdue" filter.
- It finds equipment whose next inspection date is before today, and leaves out equipment that is due today or later.
- It is decided and tested what happens to equipment that has an interval but was never inspected. It has no next date, so a filter on the date alone misses it.
- The label is translated into Turkish.
