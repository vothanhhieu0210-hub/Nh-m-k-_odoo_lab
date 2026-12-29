# Nap du lieu demo KAN-32 vao database da co (chi file demo cua add-on nay).
from odoo.tools import convert_file

convert_file(env, 'erp_timesheets_student', 'demo/demo_data.xml', {}, mode='init', noupdate=True)
env.cr.commit()
n = env['ir.model.data'].search_count([('module', '=', 'erp_timesheets_student'), ('name', '=like', 'demo_%')])
print('Da nap ban ghi demo:', n)
