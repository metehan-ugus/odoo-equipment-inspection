from datetime import timedelta

from odoo import api, fields, models


class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'

    inspection_ids = fields.One2many('equipment.inspection', 'equipment_id', string='Inspections')
    inspection_count = fields.Integer(compute='_compute_inspection_count')
    inspection_interval = fields.Integer(string='Inspection Interval (days)')
    # Stored so that equipment can be searched and sorted by these dates.
    last_inspection_date = fields.Date(compute='_compute_last_inspection_date', store=True)
    next_inspection_date = fields.Date(
        string='Next Inspection Due', compute='_compute_next_inspection_date', store=True
    )

    _inspection_interval_not_negative = models.Constraint(
        'CHECK(inspection_interval >= 0)',
        'The inspection interval cannot be negative. Leave it at 0 for no periodic inspection.',
    )

    @api.depends('inspection_ids')
    def _compute_inspection_count(self):
        for equipment in self:
            equipment.inspection_count = len(equipment.inspection_ids)

    @api.depends('inspection_ids.date', 'inspection_ids.result')
    def _compute_last_inspection_date(self):
        for equipment in self:
            done = equipment.inspection_ids.filtered(lambda i: i.result != 'todo')
            equipment.last_inspection_date = max(done.mapped('date'), default=False)

    @api.depends('last_inspection_date', 'inspection_interval')
    def _compute_next_inspection_date(self):
        for equipment in self:
            last = equipment.last_inspection_date
            interval = equipment.inspection_interval
            equipment.next_inspection_date = (
                last + timedelta(days=interval) if last and interval > 0 else False
            )
