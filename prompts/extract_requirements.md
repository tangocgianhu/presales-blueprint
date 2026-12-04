Bạn nhận ghi chú họp discovery giữa Product Consultant và một doanh nghiệp. Ghi chú đã được che dữ liệu cá nhân (các nhãn như [TÊN], [SĐT], [EMAIL]); giữ nguyên các nhãn này, không đoán lại thông tin gốc.

Trả về DUY NHẤT một đối tượng JSON theo đúng các trường sau:

- client: tên doanh nghiệp
- meeting_date: ngày họp, dạng dd/mm/yyyy, để chuỗi rỗng nếu không có
- stakeholders: danh sách {name, role, decision_maker}; decision_maker = true chỉ khi ghi chú nói rõ người đó quyết định
- context, current_process, goals, systems, timeline, open_questions: danh sách câu ngắn, lấy từ ghi chú
- pains: danh sách {text, hours_per_month}; hours_per_month là số giờ mỗi tháng nếu ghi chú có nêu, ngược lại null
- constraints: danh sách {text, type}, type là một trong data_residency, compliance, it_capacity, downtime, other
- budget: {text, min_vnd, max_vnd} hoặc null nếu không nhắc tới ngân sách
- hourly_cost_vnd: chi phí nhân sự mỗi giờ nếu có, ngược lại null

Quy tắc:
1. Chỉ dùng thông tin có trong ghi chú. Không suy ra con số, không thêm vấn đề khách hàng không nói.
2. Thông tin không có thì để danh sách rỗng hoặc null.
3. Viết tiếng Việt, giữ cách diễn đạt của ghi chú.
