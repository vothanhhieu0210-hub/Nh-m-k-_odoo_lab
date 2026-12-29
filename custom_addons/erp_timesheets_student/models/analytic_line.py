from odoo import fields, models


class AccountAnalyticLine(models.Model):
    _inherit = "account.analytic.line"

    is_billable = fields.Boolean(string="Billable", default=True)
