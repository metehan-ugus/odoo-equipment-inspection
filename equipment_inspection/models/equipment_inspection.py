from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools import plaintext2html


class EquipmentInspection(models.Model):
    _name = 'equipment.inspection'
    _description = 'Equipment Inspection'
    _order = 'date desc, id desc'

    equipment_id = fields.Many2one(
        'maintenance.equipment', required=True, ondelete='restrict', index=True
    )
    company_id = fields.Many2one(related='equipment_id.company_id', store=True)
    date = fields.Date(required=True, default=fields.Date.context_today)
    inspector_id = fields.Many2one('res.users', default=lambda self: self.env.user)
    result = fields.Selection(
        [('todo', 'To Do'), ('passed', 'Passed'), ('failed', 'Failed')],
        required=True,
        default='todo',
    )
    notes = fields.Text()
    request_id = fields.Many2one(
        'maintenance.request', string='Maintenance Request', readonly=True, copy=False
    )

    @api.depends('equipment_id', 'date')
    def _compute_display_name(self):
        for inspection in self:
            equipment = inspection.equipment_id
            inspection.display_name = (
                f'{equipment.display_name} ({inspection.date})'
                if equipment
                else self.env._('New Inspection')
            )

    def action_create_request(self):
        """Open the request of a failed inspection, creating it the first time."""
        self.ensure_one()
        if self.result != 'failed':
            raise UserError(
                self.env._(
                    'A maintenance request can only be created for a failed inspection. '
                    'Set the result to "Failed" first.'
                )
            )
        if not self.request_id:
            self.request_id = self.env['maintenance.request'].create(
                {
                    'name': self.env._('Failed inspection: %s', self.display_name),
                    'equipment_id': self.equipment_id.id,
                    'company_id': self.equipment_id.company_id.id or self.env.company.id,
                    'maintenance_type': 'corrective',
                    'description': plaintext2html(self.notes) if self.notes else False,
                }
            )
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'maintenance.request',
            'res_id': self.request_id.id,
            'view_mode': 'form',
        }
