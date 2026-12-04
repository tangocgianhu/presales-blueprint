# Công ty TNHH Bao bì Hưng Phát: ghi chú kỹ thuật cho IT

_Bản nháp sinh tự động từ ghi chú discovery. Consultant cần rà lại trước khi gửi khách hàng._

## Thành phần dự kiến

| Nhu cầu | Sản phẩm | Mức đáp ứng | Ghi chú |
| --- | --- | --- | --- |
| P1 Lỗi in lệch màu, mất nét lọt tới khách hàng, tháng trước bị… | CMC AI Vision | Configure | Cần tích hợp với camera IP; Triển khai tại chỗ (on-prem/edge) |
| P2 QC mất khoảng 200 giờ/tháng cho kiểm tra thủ công | CMC AI Vision | Configure | Cần tích hợp với camera IP; Triển khai tại chỗ (on-prem/edge) |
| P3 Chấm công thẻ giấy có tình trạng chấm hộ, tổng hợp công mất… | CIVAMS | Fit | Triển khai tại chỗ (on-prem/edge) |
| P4 Mạng internet tại xưởng yếu, không ổn định | CMC AI Box | Configure | Cần tích hợp với camera IP; Triển khai tại chỗ (on-prem/edge) |
| G1 Phát hiện lỗi in ngay trên dây chuyền thay vì cuối ca | CMC AI Vision | Configure | Cần tích hợp với camera IP; Triển khai tại chỗ (on-prem/edge) |
| G2 Giảm số lô bị khách trả về | CMC AI Vision | Configure | Cần tích hợp với camera IP; Triển khai tại chỗ (on-prem/edge) |
| G3 Chấm công tự động, đồng bộ sang tính lương | CeHR | Fit | - |

## Hệ thống hiện có cần tích hợp

- Camera IP đã lắp ở 4 trên 6 dây chuyền để giám sát an ninh
- Phần mềm kế toán MISA, tính lương bằng Excel

## Ràng buộc và cách đáp ứng

- **Hình ảnh sản xuất không được gửi ra khỏi nhà máy**: Chọn phương án lưu trữ tại Việt Nam hoặc triển khai tại chỗ; xác nhận vị trí trung tâm dữ liệu trong hợp đồng.
- **Không dừng dây chuyền quá 1 ca khi lắp đặt**: Lắp đặt ngoài giờ sản xuất hoặc làm song song, có phương án quay lại cách cũ.

## Câu hỏi kỹ thuật cần trả lời trước POC

- Phương thức tích hợp với từng hệ thống ở trên (API, file, kết nối trực tiếp CSDL)?
- Dữ liệu mẫu nào được phép dùng cho POC, đã che dữ liệu cá nhân chưa?
- Ai bên khách hàng là đầu mối kỹ thuật trong 4 tuần POC?
- Camera hiện tại có đủ độ phân giải để thấy lỗi in nhỏ không?
- Tính lương có chuyển sang phần mềm nhân sự hay giữ Excel?
