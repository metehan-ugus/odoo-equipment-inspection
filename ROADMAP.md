# Roadmap

## 1.0 (released on 2026-12-24)

- [x] Inspections with a result, and the next date on equipment
- [x] One corrective request per failed inspection, with the inspection notes in it
- [x] Negative intervals are refused
- [x] Turkish translation
- [x] Demo with one command, README with screenshots
- [x] Filter for overdue equipment

What the filter had to do:

- Add "Inspection Overdue" to the filters of Maintenance > Equipment.
- Find equipment whose next inspection date is before today, and leave out equipment that is due today or later.
- Find equipment that has an interval but was never inspected. It has no next date, so a filter on the date alone would miss it. The price is that new equipment is listed until its first inspection.
- Have a Turkish label.
