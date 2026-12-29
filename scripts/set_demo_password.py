# Đặt mật khẩu cho các user demo, lấy từ biến môi trường DEMO_PASSWORD.
import os

password = os.environ.get('DEMO_PASSWORD')
if not password:
    raise SystemExit('Chưa đặt biến môi trường DEMO_PASSWORD')

data = env['ir.model.data'].search([
    ('module', '=', 'erp_timesheets_student'),
    ('model', '=', 'res.users'),
    ('name', '=like', 'demo_user_%'),
])
users = env['res.users'].browse(data.mapped('res_id')).exists()
users.write({'password': password})
env.cr.commit()
print('Đã đặt mật khẩu cho:', ', '.join(users.mapped('login')))
