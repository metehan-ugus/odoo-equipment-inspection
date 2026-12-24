from ast import literal_eval
from datetime import date

from lxml import etree
from psycopg2 import IntegrityError

from odoo.exceptions import UserError
from odoo.tests import freeze_time, new_test_user
from odoo.tests.common import TransactionCase
from odoo.tools import mute_logger


class TestEquipmentInspection(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.equipment = cls.env['maintenance.equipment'].create(
            {'name': 'Forklift', 'inspection_interval': 30}
        )

    def _inspect(self, result, day, equipment=None):
        return self.env['equipment.inspection'].create(
            {
                'equipment_id': (equipment or self.equipment).id,
                'date': day,
                'result': result,
            }
        )

    def _overdue_equipment(self):
        """Equipment found by the "Inspection Overdue" filter of the search view."""
        equipment = self.env['maintenance.equipment']
        arch = etree.fromstring(equipment.get_view(view_type='search')['arch'])
        filters = arch.xpath("//filter[@name='inspection_overdue']")
        self.assertTrue(filters, 'The search view has no "inspection_overdue" filter')
        return equipment.search(literal_eval(filters[0].get('domain')))

    def test_next_date_follows_the_last_done_inspection(self):
        self._inspect('passed', date(2026, 1, 10))
        self._inspect('failed', date(2026, 3, 1))
        self._inspect('todo', date(2026, 5, 1))

        self.assertEqual(self.equipment.last_inspection_date, date(2026, 3, 1))
        self.assertEqual(self.equipment.next_inspection_date, date(2026, 3, 31))
        self.assertEqual(self.equipment.inspection_count, 3)
        self.assertIn(
            self.equipment,
            self.env['maintenance.equipment'].search(
                [('next_inspection_date', '=', date(2026, 3, 31))]
            ),
        )

    def test_next_date_follows_later_changes(self):
        inspection = self._inspect('todo', date(2026, 1, 10))
        self.assertFalse(self.equipment.next_inspection_date)

        inspection.result = 'passed'
        self.assertEqual(self.equipment.next_inspection_date, date(2026, 2, 9))

        self.equipment.inspection_interval = 10
        self.assertEqual(self.equipment.next_inspection_date, date(2026, 1, 20))

    def test_no_next_date_without_an_interval(self):
        self.equipment.inspection_interval = 0
        self._inspect('passed', date(2026, 1, 10))

        self.assertEqual(self.equipment.last_inspection_date, date(2026, 1, 10))
        self.assertFalse(self.equipment.next_inspection_date)

    def test_overdue_filter(self):
        equipment = self.env['maintenance.equipment']
        late = equipment.create({'name': 'Late', 'inspection_interval': 30})
        self._inspect('passed', date(2026, 5, 15), late)
        due_today = equipment.create({'name': 'Due today', 'inspection_interval': 30})
        self._inspect('passed', date(2026, 5, 16), due_today)
        due_tomorrow = equipment.create({'name': 'Due tomorrow', 'inspection_interval': 30})
        self._inspect('passed', date(2026, 5, 17), due_tomorrow)
        no_interval = equipment.create({'name': 'No interval'})

        with freeze_time('2026-06-15'):
            overdue = self._overdue_equipment()

        self.assertIn(late, overdue)
        self.assertNotIn(due_today, overdue)
        self.assertNotIn(due_tomorrow, overdue)
        self.assertNotIn(no_interval, overdue)
        self.assertIn(self.equipment, overdue, 'It has an interval but was never inspected')

    def test_interval_cannot_be_negative(self):
        with (
            mute_logger('odoo.sql_db'),
            self.assertRaisesRegex(IntegrityError, 'inspection_interval_not_negative'),
        ):
            self.equipment.inspection_interval = -1
            self.equipment.flush_recordset()

    def test_request_is_created_once_and_linked(self):
        inspection = self._inspect('failed', date(2026, 1, 10))

        inspection.action_create_request()
        request = inspection.request_id
        inspection.action_create_request()

        self.assertEqual(inspection.request_id, request)
        self.assertEqual(
            self.env['maintenance.request'].search([('equipment_id', '=', self.equipment.id)]),
            request,
        )
        self.assertEqual(request.maintenance_type, 'corrective')
        self.assertEqual(request.name, 'Failed inspection: Forklift (2026-01-10)')

    def test_request_carries_the_notes(self):
        inspection = self._inspect('failed', date(2026, 1, 10))
        inspection.notes = 'The left fork is bent.\nPressure < 5 bar.'
        without_notes = self._inspect('failed', date(2026, 1, 11))

        inspection.action_create_request()
        without_notes.action_create_request()

        self.assertEqual(
            inspection.request_id.description,
            '<p>The left fork is bent.<br>Pressure &lt; 5 bar.</p>',
        )
        self.assertFalse(without_notes.request_id.description)

    def test_no_request_unless_failed(self):
        for result in ('todo', 'passed'):
            inspection = self._inspect(result, date(2026, 1, 10))
            with self.assertRaisesRegex(UserError, 'failed inspection'):
                inspection.action_create_request()
            self.assertFalse(inspection.request_id)

    def test_employee_can_inspect_and_request(self):
        user = new_test_user(self.env, login='inspector', groups='base.group_user')
        inspection = (
            self.env['equipment.inspection']
            .with_user(user)
            .create({'equipment_id': self.equipment.id})
        )
        self.assertEqual(inspection.inspector_id, user)
        self.assertEqual(inspection.result, 'todo')

        inspection.result = 'failed'
        inspection.action_create_request()

        self.assertEqual(inspection.request_id.owner_user_id, user)

    def test_unsaved_inspection_has_a_readable_name(self):
        inspection = self.env['equipment.inspection'].new({})

        self.assertEqual(inspection.display_name, 'New Inspection')
