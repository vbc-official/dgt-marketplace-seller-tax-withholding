# Quy trình Sàn TMĐT khấu trừ và nộp thuế thay hộ/cá nhân kinh doanh

> **Nhóm chuyên môn:** TMĐT, Nền tảng số & Bảo vệ Dữ liệu Cá nhân | **Kho độc lập:** `vbc-official/dgt-marketplace-seller-tax-withholding` | **Giấy phép:** MIT

Thiết kế quy trình nghiệp vụ, công thức tính thuế GTGT/TNCN, luồng đối soát ví người bán và kê khai nộp thuế thay cho hộ, cá nhân kinh doanh trên sàn TMĐT có chức năng đặt hàng và thanh toán.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Quy trình Sàn TMĐT khấu trừ và nộp thuế thay hộ/cá nhân kinh doanh** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Sàn TMĐT có tích hợp chức năng đặt hàng trực tuyến và thanh toán trung gian cần triển khai cơ chế khấu trừ thuế tại nguồn.
- Cần chuẩn hóa dữ liệu định danh (CCCD, MST cá nhân), phân loại ngành hàng để áp đúng thuế suất GTGT và TNCN.
- Xử lý hoàn trả thuế khi đơn hàng bị hủy/trả hàng hoặc lập chứng từ khấu trừ thuế điện tử cho người bán.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `dgt-marketplace-seller-tax-withholding` để thực hiện: Quy trình Sàn TMĐT khấu trừ và nộp thuế thay hộ/cá nhân kinh doanh."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Quy trình Sàn TMĐT khấu trừ và nộp thuế thay hộ/cá nhân kinh doanh."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Quy trình Sàn TMĐT khấu trừ và nộp thuế thay hộ/cá nhân kinh doanh."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Luật Quản lý thuế sửa đổi và quy định về trách nhiệm khấu trừ, nộp thuế thay của tổ chức quản lý sàn TMĐT có chức năng thanh toán.
- Luật Thuế GTGT và Luật Thuế TNCN - tỷ lệ % tính thuế trên doanh thu đối với hộ kinh doanh, cá nhân kinh doanh theo ngành nghề.
- Nghị định hướng dẫn kê khai, nộp thuế và cung cấp thông tin giao dịch điện tử cho cơ quan thuế.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Hồ sơ định danh người bán** | Họ tên, số CCCD/Hộ chiếu, Mã số thuế cá nhân, loại hình (cá nhân cư trú/không cư trú, hộ kinh doanh hay doanh nghiệp). |
| **Phân loại danh mục hàng hóa/dịch vụ** | Mapping ngành hàng trên sàn sang nhóm tỷ lệ thuế GTGT và TNCN (phân phối hàng hóa, dịch vụ, sản xuất/vận tải...). |
| **Dữ liệu đơn hàng & đối soát** | Doanh thu tính thuế (giá bán thực tế người mua trả hoặc doanh thu chưa trừ phí sàn tùy chính sách), đơn hủy/hoàn. |
| **Hệ thống hóa đơn/chứng từ điện tử** | Tích hợp chữ ký số sàn và mẫu chứng từ khấu trừ thuế điện tử cấp cho cá nhân kinh doanh. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Hồ sơ định danh người bán": "<Họ tên, số CCCD/Hộ chiếu, Mã số thuế cá nhân, lo>",
  "Phân loại danh mục hàng hóa/dịch vụ": "<Mapping ngành hàng trên sàn sang nhóm tỷ lệ thuế>",
  "Dữ liệu đơn hàng & đối soát": "<Doanh thu tính thuế (giá bán thực tế người mua t>",
  "Hệ thống hóa đơn/chứng từ điện tử": "<Tích hợp chữ ký số sàn và mẫu chứng từ khấu trừ >"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Phân loại đối tượng chịu khấu trừ khi onboarding
  - Tách biệt người bán là Doanh nghiệp (tự kê khai thuế, không khấu trừ thay) và Hộ/Cá nhân kinh doanh (thuộc diện khấu trừ thay).
  - Bắt buộc xác thực MST cá nhân và CCCD qua eKYC trước khi kích hoạt chức năng rút tiền từ ví người bán.

### Bước 2: Cấu hình bảng ánh xạ thuế suất theo ngành hàng
  - Gắn mã ngành hàng trên sàn với tỷ lệ GTGT và TNCN chuẩn: Hàng hóa (1% GTGT + 0.5% TNCN), Dịch vụ (5% GTGT + 2% TNCN), Vận tải/Sản xuất/Dịch vụ gắn hàng hóa (3% GTGT + 1.5% TNCN).
  - Xác định rõ trường hợp doanh thu hỗn hợp hoặc cá nhân không cư trú (áp mức thuế TNCN riêng theo quy định).

### Bước 3: Thiết lập điểm chốt khấu trừ và xử lý hoàn/hủy
  - Thực hiện tạm giữ hoặc khấu trừ thuế ngay tại thời điểm đơn hàng chuyển sang trạng thái Hoàn tất/Hết hạn đổi trả trước khi giải ngân về ví người bán.
  - Xây dựng cơ chế bù trừ (net-off) số thuế đã khấu trừ nếu phát sinh khiếu nại hoàn tiền sau đối soát trong cùng kỳ kê khai.

### Bước 4: Tổng hợp tờ khai và nộp ngân sách nhà nước định kỳ
  - Kết xuất bảng kê chi tiết doanh thu và số thuế khấu trừ theo từng MST cá nhân hàng tháng.
  - Nộp tờ khai khấu trừ thuế thay (theo mẫu quy định trên Cổng Thuế điện tử) và chuyển tiền vào Kho bạc Nhà nước đúng hạn.

### Bước 5: Phát hành chứng từ khấu trừ và đối soát cuối năm
  - Cấp chứng từ khấu trừ thuế điện tử tự động qua cổng người bán hoặc email định kỳ/khi có yêu cầu.
  - Lưu trữ nhật ký tính thuế, biên lai nộp thuế tối thiểu 10 năm phục vụ thanh tra thuế.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Công thức khấu trừ cơ bản (Cá nhân cư trú): Số thuế khấu trừ = Doanh thu tính thuế x (Tỷ lệ % GTGT + Tỷ lệ % TNCN).
- Mức thuế suất phổ biến: Bán buôn/bán lẻ hàng hóa = 1.5% (1% GTGT + 0.5% TNCN); Dịch vụ không bao gồm nguyên vật liệu = 7% (5% GTGT + 2% TNCN).
- Nguyên tắc hoàn/hủy: Chỉ tính thuế trên giao dịch thực tế thành công; đơn hủy trước khi quyết toán phải loại khỏi doanh thu tính thuế.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Áp sai thuế suất cho ngành hàng kết hợp dịch vụ và hàng hóa (ví dụ dịch vụ ăn uống, gia công, lắp đặt) dẫn đến truy thu thuế.
- [!] Không thu thập được MST cá nhân dẫn đến không thể lập bảng kê nộp thuế thay trên hệ thống của Tổng cục Thuế.
- [!] Khấu trừ trên tổng tiền đã bao gồm phí vận chuyển thu hộ đơn vị vận chuyển bên thứ ba mà không tách bạch cấu phần doanh thu.

### Checklist đầu ra bắt buộc
- [ ] Ma trận phân loại đối tượng người bán và bảng ánh xạ thuế suất theo từng danh mục ngành hàng trên sàn.
- [ ] Tài liệu đặc tả luồng ví người bán (Wallet Ledger) thể hiện bút toán tạm giữ, khấu trừ và bù trừ hoàn trả.
- [ ] Quy trình lập tờ khai khấu trừ thuế thay hằng tháng và mẫu chứng từ khấu trừ thuế điện tử.
- [ ] Thông báo chính sách thuế minh bạch gửi tới toàn bộ nhà bán hàng trên sàn.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/dgt-marketplace-seller-tax-withholding.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\dgt-marketplace-seller-tax-withholding` (Windows) hoặc `~/.gemini/config/plugins/dgt-marketplace-seller-tax-withholding` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/dgt-marketplace-seller-tax-withholding/` vào `.agents/skills/dgt-marketplace-seller-tax-withholding` hoặc `.claude/skills/dgt-marketplace-seller-tax-withholding`.

### Cấu trúc tệp trong Repository
```text
dgt-marketplace-seller-tax-withholding/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/dgt-marketplace-seller-tax-withholding/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
