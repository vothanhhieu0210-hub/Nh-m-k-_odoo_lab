
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TimesheetPeriod(models.Model):
    _name = 'erp.timesheet.period'
    _description = 'Kỳ giờ công'

    name = fields.Char(
        string='Tên kỳ',
        required=True
    )

    date_from = fields.Date(
        string='Từ ngày',
        required=True
    )

    date_to = fields.Date(
        string='Đến ngày',
        required=True
    )

    company_id = fields.Many2one(
        'res.company',
        string='Công ty',
        required=True,
        default=lambda self: self.env.company
    )

    state = fields.Selection(
        [
            ('open', 'Mở'),
            ('pending', 'Chờ duyệt'),
            ('closed', 'Chốt')
        ],
        string='Trạng thái',
        default='open',
        required=True
    )

    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for period in self:
            if period.date_to < period.date_from:
                raise ValidationError(
                    'Ngày kết thúc phải sau ngày bắt đầu.'
                )
