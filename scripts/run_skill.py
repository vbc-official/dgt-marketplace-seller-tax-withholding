#!/usr/bin/env python3
"""Python runner and input validator for dgt-marketplace-seller-tax-withholding."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "079",
  "slug": "dgt-marketplace-seller-tax-withholding",
  "title": "Quy trình Sàn TMĐT khấu trừ và nộp thuế thay hộ/cá nhân kinh doanh",
  "description": "Thiết kế quy trình nghiệp vụ, công thức tính thuế GTGT/TNCN, luồng đối soát ví người bán và kê khai nộp thuế thay cho hộ, cá nhân kinh doanh trên sàn TMĐT có chức năng đặt hàng và thanh toán.",
  "category": "TMĐT, Nền tảng số & Bảo vệ Dữ liệu Cá nhân",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Hồ sơ định danh người bán",
      "detail": "Họ tên, số CCCD/Hộ chiếu, Mã số thuế cá nhân, loại hình (cá nhân cư trú/không cư trú, hộ kinh doanh hay doanh nghiệp)."
    },
    {
      "field": "Phân loại danh mục hàng hóa/dịch vụ",
      "detail": "Mapping ngành hàng trên sàn sang nhóm tỷ lệ thuế GTGT và TNCN (phân phối hàng hóa, dịch vụ, sản xuất/vận tải...)."
    },
    {
      "field": "Dữ liệu đơn hàng & đối soát",
      "detail": "Doanh thu tính thuế (giá bán thực tế người mua trả hoặc doanh thu chưa trừ phí sàn tùy chính sách), đơn hủy/hoàn."
    },
    {
      "field": "Hệ thống hóa đơn/chứng từ điện tử",
      "detail": "Tích hợp chữ ký số sàn và mẫu chứng từ khấu trừ thuế điện tử cấp cho cá nhân kinh doanh."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Phân loại đối tượng chịu khấu trừ khi onboarding",
      "actions": [
        "Tách biệt người bán là Doanh nghiệp (tự kê khai thuế, không khấu trừ thay) và Hộ/Cá nhân kinh doanh (thuộc diện khấu trừ thay).",
        "Bắt buộc xác thực MST cá nhân và CCCD qua eKYC trước khi kích hoạt chức năng rút tiền từ ví người bán."
      ]
    },
    {
      "stepTitle": "Cấu hình bảng ánh xạ thuế suất theo ngành hàng",
      "actions": [
        "Gắn mã ngành hàng trên sàn với tỷ lệ GTGT và TNCN chuẩn: Hàng hóa (1% GTGT + 0.5% TNCN), Dịch vụ (5% GTGT + 2% TNCN), Vận tải/Sản xuất/Dịch vụ gắn hàng hóa (3% GTGT + 1.5% TNCN).",
        "Xác định rõ trường hợp doanh thu hỗn hợp hoặc cá nhân không cư trú (áp mức thuế TNCN riêng theo quy định)."
      ]
    },
    {
      "stepTitle": "Thiết lập điểm chốt khấu trừ và xử lý hoàn/hủy",
      "actions": [
        "Thực hiện tạm giữ hoặc khấu trừ thuế ngay tại thời điểm đơn hàng chuyển sang trạng thái Hoàn tất/Hết hạn đổi trả trước khi giải ngân về ví người bán.",
        "Xây dựng cơ chế bù trừ (net-off) số thuế đã khấu trừ nếu phát sinh khiếu nại hoàn tiền sau đối soát trong cùng kỳ kê khai."
      ]
    },
    {
      "stepTitle": "Tổng hợp tờ khai và nộp ngân sách nhà nước định kỳ",
      "actions": [
        "Kết xuất bảng kê chi tiết doanh thu và số thuế khấu trừ theo từng MST cá nhân hàng tháng.",
        "Nộp tờ khai khấu trừ thuế thay (theo mẫu quy định trên Cổng Thuế điện tử) và chuyển tiền vào Kho bạc Nhà nước đúng hạn."
      ]
    },
    {
      "stepTitle": "Phát hành chứng từ khấu trừ và đối soát cuối năm",
      "actions": [
        "Cấp chứng từ khấu trừ thuế điện tử tự động qua cổng người bán hoặc email định kỳ/khi có yêu cầu.",
        "Lưu trữ nhật ký tính thuế, biên lai nộp thuế tối thiểu 10 năm phục vụ thanh tra thuế."
      ]
    }
  ],
  "rules": [
    "Công thức khấu trừ cơ bản (Cá nhân cư trú): Số thuế khấu trừ = Doanh thu tính thuế x (Tỷ lệ % GTGT + Tỷ lệ % TNCN).",
    "Mức thuế suất phổ biến: Bán buôn/bán lẻ hàng hóa = 1.5% (1% GTGT + 0.5% TNCN); Dịch vụ không bao gồm nguyên vật liệu = 7% (5% GTGT + 2% TNCN).",
    "Nguyên tắc hoàn/hủy: Chỉ tính thuế trên giao dịch thực tế thành công; đơn hủy trước khi quyết toán phải loại khỏi doanh thu tính thuế."
  ],
  "pitfalls": [
    "Áp sai thuế suất cho ngành hàng kết hợp dịch vụ và hàng hóa (ví dụ dịch vụ ăn uống, gia công, lắp đặt) dẫn đến truy thu thuế.",
    "Không thu thập được MST cá nhân dẫn đến không thể lập bảng kê nộp thuế thay trên hệ thống của Tổng cục Thuế.",
    "Khấu trừ trên tổng tiền đã bao gồm phí vận chuyển thu hộ đơn vị vận chuyển bên thứ ba mà không tách bạch cấu phần doanh thu."
  ],
  "checklist": [
    "Ma trận phân loại đối tượng người bán và bảng ánh xạ thuế suất theo từng danh mục ngành hàng trên sàn.",
    "Tài liệu đặc tả luồng ví người bán (Wallet Ledger) thể hiện bút toán tạm giữ, khấu trừ và bù trừ hoàn trả.",
    "Quy trình lập tờ khai khấu trừ thuế thay hằng tháng và mẫu chứng từ khấu trừ thuế điện tử.",
    "Thông báo chính sách thuế minh bạch gửi tới toàn bộ nhà bán hàng trên sàn."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
