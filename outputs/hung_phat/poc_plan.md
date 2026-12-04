# Kế hoạch POC 4 tuần: Công ty TNHH Bao bì Hưng Phát

_Bản nháp sinh tự động từ ghi chú discovery. Consultant cần rà lại trước khi gửi khách hàng._

## Phạm vi

- QC mất khoảng 200 giờ/tháng cho kiểm tra thủ công (CMC AI Vision, Configure)
- Lỗi in lệch màu, mất nét lọt tới khách hàng, tháng trước bị trả 3 lô hàng (CMC AI Vision, Configure)

## Tiêu chí thành công

| Mục tiêu khách hàng nêu | Cách đo trong POC |
| --- | --- |
| Phát hiện lỗi in ngay trên dây chuyền thay vì cuối ca | Đo trước POC (tuần 1) và cuối POC (tuần 4) trên cùng phạm vi chạy thử |
| Giảm số lô bị khách trả về | Đo trước POC (tuần 1) và cuối POC (tuần 4) trên cùng phạm vi chạy thử |
| Chấm công tự động, đồng bộ sang tính lương | Đo trước POC (tuần 1) và cuối POC (tuần 4) trên cùng phạm vi chạy thử |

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
