# Equipment Inspection for Odoo 20

An Odoo module that adds periodic inspections to the Maintenance app.

Out of the box, Maintenance knows your equipment and your maintenance requests, and a preventive request can repeat every few days, weeks or months. That plans the work. It does not record whether the forklift passed its check on 10 January, and the forklift itself does not show when it was last checked or when the next check is due. This module adds that.

- **Inspections** with a date, an inspector, a result (to do, passed or failed) and notes.
- **The next date** on each piece of equipment, worked out from its last finished inspection and an interval in days.
- **An "Inspection Overdue" filter** on the equipment list, for what should have been checked by now.
- **A corrective maintenance request** from a failed inspection, in one click. The request starts with the inspection notes. An inspection opens one request at most, and the two stay linked.

Use a recurring request for planned work such as an oil change, and an inspection for a check that ends in a result.

It works with Odoo 20 Community and depends only on the Maintenance app. The interface is in English and Turkish.

![Equipment form with the inspection interval, the last inspection and the next due date](docs/images/equipment.png)

![Failed inspection with the Create Request button](docs/images/failed-inspection.png)

![List of inspections, with the failed one in red and linked to its maintenance request](docs/images/inspections.png)

## Try it

You need Docker.

```
docker compose up -d --wait
```

Then open http://127.0.0.1:8070, sign in as `admin` with the password `admin`, and go to Maintenance > Inspections. The first start creates a database with demo data. Odoo is only reachable from your own machine.

- Stop it: `docker compose stop`
- Remove it together with its data: `docker compose down --volumes`

To use the module in your own Odoo 20, copy the `equipment_inspection` folder into your addons path and install "Equipment Inspection" from the Apps menu.

## How it works

| File | What it does |
|---|---|
| `models/equipment_inspection.py` | The inspection record, and the button that opens a maintenance request |
| `models/maintenance_equipment.py` | Adds the interval, the last date and the next date to equipment |
| `views/` | The inspection list and form, the menu, and the additions to the equipment form and search |
| `security/ir.access.csv` | Who may do what (see below) |
| `demo/` | Two inspections and one overdue laptop to look at after the first start |
| `i18n/` | The Turkish translation and its template |
| `tests/` | The tests |

A few rules worth knowing:

- Passed and failed inspections both count as done. An inspection that is still "To Do" does not move the next date.
- The notes are copied when the request is created. Later changes to the notes do not reach the request, so they cannot overwrite what the technician wrote there.
- An interval of 0 means no periodic inspection. Negative intervals are refused.
- Equipment is overdue from the day after its next date. Equipment that has an interval but was never inspected is overdue too, so it does not go unnoticed.
- Every employee can record inspections. Only equipment managers can delete them. With several companies, people see the inspections of the companies they are working in, plus those of equipment without a company.

## Development

Run the tests in their own database:

```
docker compose run --rm test
```

Check the code, with [uv](https://docs.astral.sh/uv/) installed:

```
uvx ruff@0.17.8 check .
uvx ruff@0.17.8 format --check .
uvx --with pylint-odoo==10.1.0 pylint@4.2.1 equipment_inspection
```

See a change in the running demo:

```
docker compose run --rm odoo odoo --database=demo --update=equipment_inspection --stop-after-init
docker compose restart odoo
```

The changes in each version are in the [changelog](CHANGELOG.md).

## License

[LGPL-3](LICENSE), the same license as Odoo Community.
