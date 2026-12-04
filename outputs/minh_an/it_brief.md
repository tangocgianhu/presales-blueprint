# Công ty CP Phân phối Dược Minh An: ghi chú kỹ thuật cho IT

_Bản nháp sinh tự động từ ghi chú discovery. Consultant cần rà lại trước khi gửi khách hàng._

## Thành phần dự kiến

| Nhu cầu | Sản phẩm | Mức đáp ứng | Ghi chú |
| --- | --- | --- | --- |
| P1 Tìm lại điều khoản chiết khấu trong hợp đồng cũ mất nhiều… | C-Contract | Configure | Cần tích hợp với ERP; Lưu dữ liệu trên hạ tầng tại Việt Nam |
| P2 Nhập hóa đơn tay hay sai mã số thuế, kế toán mất khoảng 120… | C-Invoice | Configure | Cần tích hợp với ERP; Lưu dữ liệu trên hạ tầng tại Việt Nam |
| P3 Hợp đồng hết hạn không có cảnh báo, quý trước bỏ lỡ gia hạn… | C-Contract | Configure | Cần tích hợp với ERP; Lưu dữ liệu trên hạ tầng tại Việt Nam |
| P4 Phê duyệt chậm vì phải chờ người ký tay khi lãnh đạo đi… | C-Sign | Fit | Lưu dữ liệu trên hạ tầng tại Việt Nam |
| G1 Rút thời gian phê duyệt hợp đồng xuống dưới 3 ngày | C-Contract | Configure | Cần tích hợp với ERP; Lưu dữ liệu trên hạ tầng tại Việt Nam |
| G2 Giảm một nửa thời gian nhập hóa đơn | C-OCR | Configure | Cần tích hợp với ERP; Lưu dữ liệu trên hạ tầng tại Việt Nam |
| G3 Có cảnh báo trước 30 ngày khi hợp đồng sắp hết hạn | C-Contract | Configure | Cần tích hợp với ERP; Lưu dữ liệu trên hạ tầng tại Việt Nam |

## Hệ thống hiện có cần tích hợp

- ERP: SAP Business One
- Email và lưu trữ: Microsoft 365

## Ràng buộc và cách đáp ứng

- **Dữ liệu hợp đồng phải lưu tại Việt Nam**: Chọn phương án lưu trữ tại Việt Nam hoặc triển khai tại chỗ; xác nhận vị trí trung tâm dữ liệu trong hợp đồng.
- **Tuân thủ Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15**: Che dữ liệu cá nhân trước khi xử lý bằng AI, ghi nhật ký truy cập, thống nhất văn bản đồng ý và quy trình xử lý yêu cầu của chủ thể dữ liệu.
- **Phòng IT chỉ có 2 người, không muốn tự vận hành máy chủ**: Ưu tiên dịch vụ quản lý sẵn (managed), CMC vận hành hạ tầng, IT khách hàng chỉ quản trị người dùng.

## Câu hỏi kỹ thuật cần trả lời trước POC

- Phương thức tích hợp với từng hệ thống ở trên (API, file, kết nối trực tiếp CSDL)?
- Dữ liệu mẫu nào được phép dùng cho POC, đã che dữ liệu cá nhân chưa?
- Ai bên khách hàng là đầu mối kỹ thuật trong 4 tuần POC?
- Nhà cung cấp có sẵn sàng ký số không, hay cần hỗ trợ họ đăng ký chứng thư số?
- Pháp chế có muốn AI rà soát điều khoản không, hay chỉ cần lưu trữ và tìm kiếm?
