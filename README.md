# Presales Blueprint

[![tests](https://github.com/tangocgianhu/presales-blueprint/actions/workflows/tests.yml/badge.svg)](https://github.com/tangocgianhu/presales-blueprint/actions/workflows/tests.yml)

**Bộ công cụ presales có AI hỗ trợ: từ ghi chú họp discovery đến hồ sơ yêu cầu, ma trận fit-gap, khung ROI và kế hoạch POC**

> Đây là **sáng kiến và prototype** tôi tự làm khi ứng tuyển vị trí *Product Consultant* tại CMC TS. Repo thể hiện cách tôi sẽ làm việc với khách hàng doanh nghiệp và kế hoạch triển khai nếu được nhận, **không phải** công cụ CMC đang dùng.
> **Khách hàng trong repo là giả lập.** Danh mục sản phẩm trong `catalog/products.json` do tôi tự tổng hợp từ thông tin công khai, chỉ ở mức mô tả chung.

**Demo:** https://tangocgianhu.github.io/presales-blueprint/demo/ (chọn khách hàng ở góc phải, kéo thanh ROI ở mục 3 để xem biểu đồ ở mục 4 thay đổi theo)

![Tài liệu cho lãnh đạo khách hàng](docs/images/04-cho-lanh-dao.png)

## 1. Bài toán

Một cơ hội bán giải pháp doanh nghiệp thường đi qua 5 bước: họp tìm hiểu nhu cầu, phân tích quy trình, đề xuất giải pháp, giải thích kỹ thuật cho IT khách hàng, rồi demo và POC. Tôi đặt ra 4 giả thuyết về chỗ hay bị chậm, sẽ kiểm chứng khi làm việc thực tế:

| Giả thuyết | Hệ quả |
|---|---|
| Thông tin sau buổi họp nằm trong ghi chú cá nhân, mỗi người ghi một kiểu | Phải hỏi lại khách, proposal thiếu số liệu |
| Danh mục sản phẩm rộng, việc chọn sản phẩm phụ thuộc kinh nghiệm từng người | Đề xuất thừa hoặc thiếu, người mới khó bắt nhịp |
| Một tài liệu dùng chung cho cả lãnh đạo và IT của khách | Lãnh đạo không thấy giá trị, IT không đủ chi tiết, phê duyệt chậm |
| POC bắt đầu khi chưa thống nhất cách đo thành công | POC kéo dài, khó chuyển thành hợp đồng |

## 2. Cách làm

5 module, mỗi module ứng với một năng lực của Product Consultant:

| Module | Năng lực | Làm gì | File |
|---|---|---|---|
| M1 Discovery Assistant | Requirement Gathering | Che PII, đọc ghi chú họp, xuất hồ sơ yêu cầu theo JSON schema, gợi ý câu hỏi còn thiếu | `src/discovery.py` |
| M2 Business Analysis | Business Analysis | Đánh dấu bước thủ công, chấm tác động × khả thi | `src/analysis.py` |
| M3 Solution Mapper | Solution Proposal | Đối chiếu nhu cầu với danh mục sản phẩm, xếp Fit / Configure / Customize / Gap, tính khung ROI | `src/solution_mapper.py` |
| M4 Tech Explainer | Technical Communication | Một bản cho lãnh đạo (vấn đề → giải pháp, giá trị dự kiến, độ nhạy hoàn vốn), một bản cho IT (sơ đồ tích hợp, nơi lưu dữ liệu, Luật BVDLCN 91/2025) | `src/briefs.py` |
| M5 Demo & POC Planner | Solution Presentation | Kịch bản demo theo từng người tham gia, kế hoạch POC 4 tuần có tiêu chí thành công | `src/briefs.py` |

```mermaid
flowchart LR
    A[Ghi chú họp] --> B[Che PII]
    B --> C[M1 Trích xuất<br/>theo JSON schema]
    C --> D[M3 Đối chiếu<br/>danh mục sản phẩm]
    D --> E[M2 Tác động × khả thi]
    D --> F[Khung ROI]
    E --> G[M4 Bản cho lãnh đạo / IT]
    F --> G
    E --> H[M5 Demo & POC]
    G --> I{Consultant duyệt}
    H --> I
    I --> J[Gửi khách hàng / CRM]
```

Mọi tài liệu sinh ra đều là bản nháp. Consultant là người quyết định nội dung gửi khách.

M1 mặc định dùng luật (đọc theo các mục trong mẫu ghi chú). Nếu đặt biến môi trường `PB_LLM_URL`, ghi chú **đã che PII** được gửi tới một endpoint tương thích OpenAI với prompt trong `prompts/extract_requirements.md`; kết quả vẫn phải qua bước kiểm tra schema.

## 3. Kết quả chạy thử trên 2 hồ sơ giả lập

| | Phân phối Dược Minh An | Bao bì Hưng Phát |
|---|---|---|
| Bài toán chính | Hợp đồng nhà cung cấp, hóa đơn đầu vào | Kiểm tra lỗi in, chấm công |
| Thông tin cá nhân đã che | 5 | 4 |
| Nhu cầu trích được | 7 (4 vấn đề, 3 mục tiêu) | 7 (4 vấn đề, 3 mục tiêu) |
| Gói đề xuất | C-Contract, C-Invoice, C-Sign, C-OCR, CMC Cloud | CMC AI Vision, CIVAMS, CMC AI Box, CeHR |
| Ràng buộc ảnh hưởng đề xuất | Lưu dữ liệu tại Việt Nam, IT chỉ 2 người → thêm CMC Cloud | Hình ảnh không ra khỏi nhà máy → chỉ chọn phương án tại chỗ |

Một kết quả đáng chú ý: với Minh An, nếu chỉ tính giờ công khách nêu (180 giờ/tháng, giả định giảm 50%) thì cần khoảng 59 đến 89 tháng mới hoàn vốn. Nghĩa là proposal không nên dựa vào tiết kiệm giờ công, mà phải lượng hóa thêm phần chiết khấu bị mất do hợp đồng hết hạn. Công cụ liệt kê sẵn những vấn đề chưa có số để consultant hỏi lại.

## 4. Demo

Trang demo là một file HTML tĩnh, đọc kết quả trong `outputs/` và trình bày theo đúng thứ tự làm việc với khách hàng.

| Mục | Nội dung |
|---|---|
| 1. Discovery | Ghi chú họp sau khi che dữ liệu cá nhân, hồ sơ yêu cầu, câu hỏi cần hỏi thêm |
| 2. Phân tích nghiệp vụ | Quy trình hiện tại có đánh dấu bước thủ công, ma trận tác động × khả thi |
| 3. Đối chiếu sản phẩm | Ma trận fit-gap, gói đề xuất, khung ROI có thanh kéo giả định |
| 4. Tài liệu cho khách hàng | 4 bản trình bày theo người đọc: lãnh đạo, IT, kịch bản demo, kế hoạch POC. Có nút xem bản văn bản và in / lưu PDF |

| Discovery | Phân tích nghiệp vụ | Đối chiếu sản phẩm |
|---|---|---|
| ![](docs/images/01-discovery.png) | ![](docs/images/02-phan-tich.png) | ![](docs/images/03-fit-gap.png) |

| Cho IT | Kịch bản demo | Kế hoạch POC |
|---|---|---|
| ![](docs/images/05-cho-it.png) | ![](docs/images/06-kich-ban-demo.png) | ![](docs/images/07-ke-hoach-poc.png) |

Bản cho lãnh đạo không làm đẹp con số: biểu đồ hoàn vốn chỉ dùng giờ công khách đã nêu, và các vấn đề chưa có số được tách riêng thành phần "cần đo trong POC".

## 5. Cấu trúc repo

```
presales-blueprint/
├── catalog/products.json        # Danh mục sản phẩm tự tổng hợp
├── data/
│   ├── notes/                   # 2 ghi chú discovery giả lập
│   └── question_bank.json       # Câu hỏi discovery theo trường, ngành, vai trò
├── schemas/requirement_profile.schema.json
├── prompts/extract_requirements.md
├── src/
│   ├── pii_masking.py           # Lấy từ dự án Client Pulse
│   ├── discovery.py             # M1
│   ├── analysis.py              # M2
│   ├── solution_mapper.py       # M3 + khung ROI
│   ├── briefs.py                # M4, M5
│   ├── run_pipeline.py          # Chạy toàn bộ
│   └── build_demo.py            # Nhúng kết quả vào demo
├── outputs/<khách hàng>/        # Kết quả đã sinh: profile, fit_gap.csv, 4 tài liệu
├── demo/                        # Trang demo tĩnh (template.html + index.html đã nhúng dữ liệu)
├── docs/                        # Chỉ số đo hiệu quả, ảnh chụp màn hình
└── tests/                       # 26 test
```

## 6. Cách chạy

Cần Python 3.9 trở lên, không cần thư viện ngoài. Riêng pytest dùng để chạy test.

```bash
# Chạy toàn bộ cho mọi ghi chú trong data/notes/
python src/run_pipeline.py

# Đổi giả định % giảm thời gian để xem độ nhạy của ROI
python src/run_pipeline.py --reduction 0.3

# Xem từng bước
python src/discovery.py data/notes/minh_an.md
python src/solution_mapper.py data/notes/hung_phat.md

# Dựng lại demo sau khi sửa ghi chú hoặc code, sau đó mở demo/index.html
python src/build_demo.py

# Test
pip install -r requirements-dev.txt
python -m pytest -q
```

Thêm khách hàng mới: viết ghi chú theo các mục `## Người tham gia`, `## Hiện trạng quy trình`, `## Vấn đề`, `## Mục tiêu`, `## Hệ thống hiện có`, `## Ràng buộc`, `## Ngân sách và thời gian`, `## Câu hỏi còn mở`, lưu vào `data/notes/`, rồi chạy lại.

## 7. Giới hạn hiện tại

- Danh mục sản phẩm là bản tự tổng hợp, mô tả chung. Khi làm thật cần lấy từ tài liệu chính thức của Product team.
- Ngưỡng chấm Fit/Configure/Customize chọn bằng tay trên 2 hồ sơ mẫu, chưa hiệu chỉnh trên dữ liệu thật.
- M1 bản luật yêu cầu ghi chú theo mẫu. Ghi chú tự do cần dùng chế độ LLM.
- Che tên người dựa vào từ xưng hô đứng trước. Tên đứng một mình có thể bị sót.
- Khung ROI chỉ tính giờ công khách tự nêu, tỷ lệ giảm là giả định.
- Nhãn "thủ công" trong quy trình dựa vào danh sách từ khóa, nên có thể bỏ sót bước như "soạn trên Word".

## 8. Nếu được nhận: kế hoạch 30-60-90 ngày

| Giai đoạn | Việc chính | Đầu ra |
|---|---|---|
| Ngày 1-30: Học và quan sát | Học danh mục sản phẩm, dự các buổi discovery cùng Sales, ghi lại quy trình presales hiện tại | Danh mục sản phẩm chuẩn hóa, bộ câu hỏi discovery theo ngành |
| Ngày 31-60: Thử nghiệm | Dùng M1 và M3 trên các deal thật, đo số liệu nền, lấy góp ý từ Sales và Product | Số đo trước và sau |
| Ngày 61-90: Chuẩn hóa | Hoàn thiện M2, M4, M5, đưa template vào dùng chung | Bộ công cụ cho đội presales, báo cáo KPI |

Chỉ số sẽ theo dõi (chưa có số nền): thời gian từ buổi discovery đến khi gửi proposal, tỷ lệ thắng deal, tỷ lệ POC chuyển thành hợp đồng, số trường bắt buộc có trong hồ sơ yêu cầu. Chi tiết ở [docs/kpi.md](docs/kpi.md).

## Liên quan

[Client Pulse](https://github.com/tangocgianhu/client-pulse): vòng phản hồi sau bán hàng giữa khách hàng, kỹ thuật và sản phẩm. Module che PII trong repo này lấy từ đó.

## Tác giả

Tạ Ngọc Gia Như. Business Development B2B, học viên Thạc sĩ Khoa học dữ liệu, ĐH Khoa học Tự nhiên – ĐHQG Hà Nội.
