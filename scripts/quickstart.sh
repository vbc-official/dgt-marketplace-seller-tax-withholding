#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="079"
SKILL_SLUG="dgt-marketplace-seller-tax-withholding"
REPO_URL="https://github.com/vbc-official/dgt-marketplace-seller-tax-withholding.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Hồ sơ định danh người bán" "Họ tên, số CCCD/Hộ chiếu, Mã số thuế cá nhân, loại hình (cá nhân cư trú/không cư trú, hộ kinh doanh hay doanh nghiệp)."
  printf '  - %s: %s\n' "Phân loại danh mục hàng hóa/dịch vụ" "Mapping ngành hàng trên sàn sang nhóm tỷ lệ thuế GTGT và TNCN (phân phối hàng hóa, dịch vụ, sản xuất/vận tải...)."
  printf '  - %s: %s\n' "Dữ liệu đơn hàng & đối soát" "Doanh thu tính thuế (giá bán thực tế người mua trả hoặc doanh thu chưa trừ phí sàn tùy chính sách), đơn hủy/hoàn."
  printf '  - %s: %s\n' "Hệ thống hóa đơn/chứng từ điện tử" "Tích hợp chữ ký số sàn và mẫu chứng từ khấu trừ thuế điện tử cấp cho cá nhân kinh doanh."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Ma trận phân loại đối tượng người bán và bảng ánh xạ thuế suất theo từng danh mục ngành hàng trên sàn."
  printf '%s\n' "2. [ ] Tài liệu đặc tả luồng ví người bán (Wallet Ledger) thể hiện bút toán tạm giữ, khấu trừ và bù trừ hoàn trả."
  printf '%s\n' "3. [ ] Quy trình lập tờ khai khấu trừ thuế thay hằng tháng và mẫu chứng từ khấu trừ thuế điện tử."
  printf '%s\n' "4. [ ] Thông báo chính sách thuế minh bạch gửi tới toàn bộ nhà bán hàng trên sàn."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --playbook)
    printf 'Workflow Playbook for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. Phân loại đối tượng chịu khấu trừ khi onboarding"
  printf '   - %s\n' "Tách biệt người bán là Doanh nghiệp (tự kê khai thuế, không khấu trừ thay) và Hộ/Cá nhân kinh doanh (thuộc diện khấu trừ thay)."
  printf '   - %s\n' "Bắt buộc xác thực MST cá nhân và CCCD qua eKYC trước khi kích hoạt chức năng rút tiền từ ví người bán."
  printf '%s\n' "2. Cấu hình bảng ánh xạ thuế suất theo ngành hàng"
  printf '   - %s\n' "Gắn mã ngành hàng trên sàn với tỷ lệ GTGT và TNCN chuẩn: Hàng hóa (1% GTGT + 0.5% TNCN), Dịch vụ (5% GTGT + 2% TNCN), Vận tải/Sản xuất/Dịch vụ gắn hàng hóa (3% GTGT + 1.5% TNCN)."
  printf '   - %s\n' "Xác định rõ trường hợp doanh thu hỗn hợp hoặc cá nhân không cư trú (áp mức thuế TNCN riêng theo quy định)."
  printf '%s\n' "3. Thiết lập điểm chốt khấu trừ và xử lý hoàn/hủy"
  printf '   - %s\n' "Thực hiện tạm giữ hoặc khấu trừ thuế ngay tại thời điểm đơn hàng chuyển sang trạng thái Hoàn tất/Hết hạn đổi trả trước khi giải ngân về ví người bán."
  printf '   - %s\n' "Xây dựng cơ chế bù trừ (net-off) số thuế đã khấu trừ nếu phát sinh khiếu nại hoàn tiền sau đối soát trong cùng kỳ kê khai."
  printf '%s\n' "4. Tổng hợp tờ khai và nộp ngân sách nhà nước định kỳ"
  printf '   - %s\n' "Kết xuất bảng kê chi tiết doanh thu và số thuế khấu trừ theo từng MST cá nhân hàng tháng."
  printf '   - %s\n' "Nộp tờ khai khấu trừ thuế thay (theo mẫu quy định trên Cổng Thuế điện tử) và chuyển tiền vào Kho bạc Nhà nước đúng hạn."
  printf '%s\n' "5. Phát hành chứng từ khấu trừ và đối soát cuối năm"
  printf '   - %s\n' "Cấp chứng từ khấu trừ thuế điện tử tự động qua cổng người bán hoặc email định kỳ/khi có yêu cầu."
  printf '   - %s\n' "Lưu trữ nhật ký tính thuế, biên lai nộp thuế tối thiểu 10 năm phục vụ thanh tra thuế."
    printf '\nRules & Guardrails:\n'
  printf '  * %s\n' "Công thức khấu trừ cơ bản (Cá nhân cư trú): Số thuế khấu trừ = Doanh thu tính thuế x (Tỷ lệ % GTGT + Tỷ lệ % TNCN)."
  printf '  * %s\n' "Mức thuế suất phổ biến: Bán buôn/bán lẻ hàng hóa = 1.5% (1% GTGT + 0.5% TNCN); Dịch vụ không bao gồm nguyên vật liệu = 7% (5% GTGT + 2% TNCN)."
  printf '  * %s\n' "Nguyên tắc hoàn/hủy: Chỉ tính thuế trên giao dịch thực tế thành công; đơn hủy trước khi quyết toán phải loại khỏi doanh thu tính thuế."
    ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
