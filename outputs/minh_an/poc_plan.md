# Kế hoạch POC 4 tuần: Công ty CP Phân phối Dược Minh An

_Bản nháp sinh tự động từ ghi chú discovery. Consultant cần rà lại trước khi gửi khách hàng._

## Phạm vi

- Nhập hóa đơn tay hay sai mã số thuế, kế toán mất khoảng 120 giờ/tháng cho nhập liệu và sửa sai (C-Invoice, Configure)
- Hợp đồng hết hạn không có cảnh báo, quý trước bỏ lỡ gia hạn 2 hợp đồng và mất chiết khấu (C-Contract, Configure)
- Tìm lại điều khoản chiết khấu trong hợp đồng cũ mất nhiều thời gian, phòng Mua hàng ước tính 60 giờ/tháng (C-Contract, Configure)

## Tiêu chí thành công

| Mục tiêu khách hàng nêu | Cách đo trong POC |
| --- | --- |
| Rút thời gian phê duyệt hợp đồng xuống dưới 3 ngày | Đo trước POC (tuần 1) và cuối POC (tuần 4) trên cùng phạm vi chạy thử |
| Giảm một nửa thời gian nhập hóa đơn | Đo trước POC (tuần 1) và cuối POC (tuần 4) trên cùng phạm vi chạy thử |
| Có cảnh báo trước 30 ngày khi hợp đồng sắp hết hạn | Đo trước POC (tuần 1) và cuối POC (tuần 4) trên cùng phạm vi chạy thử |

## Lịch

| Tuần | Việc | Đầu ra |
| --- | --- | --- |
| 1 | Đo số liệu hiện tại, chuẩn bị dữ liệu mẫu đã che PII, cấu hình môi trường | Số liệu nền |
| 2 | Cấu hình sản phẩm và tích hợp tối thiểu | Môi trường chạy thử |
| 3 | Người dùng chính dùng thật trên phạm vi nhỏ | Nhật ký sử dụng, góp ý |
| 4 | Đo lại, so với số liệu nền, họp tổng kết | Báo cáo POC, đề xuất triển khai |

## Điều kiện dừng

- Không đạt tiêu chí thành công nào sau tuần 4
- Dữ liệu mẫu không đủ để đo
