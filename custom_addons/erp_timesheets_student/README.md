# erp_timesheets_student (khung add-on Nhóm K)

## Cài đặt
1. Chép thư mục `erp_timesheets_student` vào `custom_addons/` cạnh file `compose.yaml`.
2. Backup database trước.
3. Chạy trong thư mục có `compose.yaml` (thay tên database nếu khác):

```
docker compose stop web
docker compose run --rm web odoo -c /etc/odoo/odoo.conf -d group_k_odoo19 -i erp_timesheets_student --stop-after-init --no-http
docker compose up -d web
```

Sau khi sửa code: chạy lại y như trên, đổi `-i` thành `-u`.

## Chạy test (dùng database riêng, không dùng database thật)
```
docker compose stop web
docker compose run --rm web odoo -c /etc/odoo/odoo.conf -d odoo_test -i erp_timesheets_student --test-enable --test-tags /erp_timesheets_student --stop-after-init --no-http
docker compose up -d web
```
Đạt khi log ghi `0 failed, 0 error(s) of 6 tests`. Nếu `odoo_test` đã cài add-on thì đổi `-i` thành `-u`.

## Phân quyền
| Người | Nhóm cần gán | Được làm |
|---|---|---|
| Nhân viên | Timesheets: User: own timesheets only | Ghi, xem, sửa giờ của mình |
| Quản lý dự án | Nhóm K: Quản lý dự án (duyệt giờ) | Thêm quyền xem giờ của dự án mình phụ trách |
| Người tổng hợp | Nhóm K: Người tổng hợp giờ công | Thêm quyền xem giờ các dự án trong công ty |

Không gán cho các vai trò này nhóm "User: all timesheets", "Administrator" hay quản trị Project,
vì các nhóm đó của Odoo có quyền rộng hơn. Nhân viên phải có hồ sơ Employee gắn với tài khoản.

## Chưa có
Duyệt giờ, khóa kỳ, bộ đếm, điều chỉnh, bàn giao tính phí và hai phần AI.

## Dữ liệu demo (KAN-32)
Gồm công ty A (công ty có sẵn) và Công ty Demo B, 7 user `demo_*`, 3 dự án, 6 task.

Nạp vào database demo **mới** (chạy trong thư mục có `compose.yaml`):

```
docker compose stop web
docker compose run --rm web odoo -c /etc/odoo/odoo.conf -d group_k_demo -i erp_timesheets_student --with-demo --stop-after-init --no-http
docker compose up -d web
```

User demo không có mật khẩu sẵn. Đặt mật khẩu (PowerShell):

```
$env:DEMO_PASSWORD = Read-Host "Mật khẩu demo"
Get-Content scripts/set_demo_password.py | docker compose run --rm -T -e DEMO_PASSWORD web odoo shell -c /etc/odoo/odoo.conf -d group_k_demo --no-http
Remove-Item Env:DEMO_PASSWORD
```
