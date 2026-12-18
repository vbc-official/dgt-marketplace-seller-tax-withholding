import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
