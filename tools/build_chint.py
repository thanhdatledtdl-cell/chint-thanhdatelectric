#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh data CSV (ảnh thật JPG giữ trong images/) cho web Chint (chint.thanhdatelectric.com).
Không bịa thông số chi tiết: chỉ nhóm/dòng/ứng dụng/tiêu chí chọn + lưu ý
kiểm tra nhãn/catalog đúng mã. Ảnh là thẻ sản phẩm tạm chờ ảnh hãng/R2.
Chạy: python3 tools/build_chint.py
"""
import csv, json, os, re, unicodedata, html

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOTLINE = "0919931213"
NGAY = "2026-12-29"
URL_HANG = "https://www.chintglobal.com/"

CATEGORIES = [
    ("mcb", "MCB Chint NXB-63, DZ47", "Aptomat tép MCB Chint dòng NXB-63, DZ47 bảo vệ quá tải, ngắn mạch cho tủ điện công nghiệp và dân dụng."),
    ("rcbo", "RCBO chống rò Chint NXBLE, DZ47LE", "Aptomat chống rò RCBO Chint dòng NXBLE, DZ47LE bảo vệ người và chống cháy do rò điện."),
    ("mccb", "MCCB Chint NM1, NXM", "Aptomat khối MCCB Chint dòng NM1, NXM cho tủ tổng, tủ phân phối nhà xưởng."),
    ("acb", "ACB Chint NA1", "Máy cắt không khí ACB Chint dòng NA1 cho tủ MSB dòng lớn, bảo vệ chọn lọc hệ thống điện nhà máy."),
    ("contactor", "Contactor Chint NC1, NXC", "Khởi động từ contactor Chint dòng NC1, NXC điều khiển động cơ và tải công nghiệp."),
    ("relay-nhiet", "Relay nhiệt Chint NR2", "Relay nhiệt Chint dòng NR2 bảo vệ quá tải cho động cơ, lắp kèm contactor NC1, NXC."),
    ("bien-tan", "Biến tần Chint NVF2, NVF3", "Biến tần Chint dòng NVF2, NVF3 điều khiển tốc độ động cơ bơm, quạt, băng tải, tiết kiệm điện."),
    ("khoi-dong-mem", "Khởi động mềm Chint NJR2", "Khởi động mềm Chint dòng NJR2 giảm dòng khởi động cho động cơ bơm, quạt, máy nén."),
    ("plc", "PLC Chint", "PLC Chint cho tự động hóa máy, băng tải, tủ điều khiển nhà xưởng, đối chiếu catalog đúng mã khi đặt."),
    ("hmi", "Màn hình HMI Chint", "Màn hình cảm ứng HMI Chint giám sát, vận hành máy và dây chuyền sản xuất, đối chiếu catalog đúng mã."),
    ("dieu-khien", "Nút nhấn NP2, đèn báo ND16, relay JQX Chint", "Nút nhấn NP2, đèn báo ND16 và relay trung gian JQX Chint cho tủ điều khiển, tủ máy."),
    ("bao-ve-ats", "ATS NZ7, chống sét NU6 Chint", "Bộ chuyển nguồn tự động ATS Chint NZ7 và thiết bị chống sét lan truyền NU6 cho tủ điện công trình."),
]
CAT = {c[0]: c for c in CATEGORIES}

# (mã hãng, tên nhóm, danh mục, dòng, ứng dụng, tiêu chí chọn) — 5 mã chủ lực đầu tiên
P = [
    ("NXB-63", "MCB aptomat tép", "mcb", "NXB-63", "bảo vệ quá tải, ngắn mạch cho nhánh tải trong tủ điện công nghiệp và dân dụng", "dòng định mức theo tải và tiết diện dây, số cực, đường cong cắt và khả năng cắt theo catalog đúng mã"),
    ("NM1-250S", "MCCB aptomat khối", "mccb", "NM1", "aptomat khối cho tủ tổng, tủ phân phối nhà xưởng và nhánh tải lớn", "dòng định mức theo phụ tải, số cực, khả năng cắt và phụ kiện đi kèm theo catalog đúng mã"),
    ("NC1-3210", "Contactor", "contactor", "NC1", "điều khiển đóng cắt động cơ, bơm, quạt và tải công nghiệp trong tủ điện", "dòng tải động cơ, điện áp cuộn hút, tiếp điểm phụ và relay nhiệt NR2 lắp kèm"),
    ("NVF2-5.5", "Biến tần", "bien-tan", "NVF2", "điều khiển tốc độ động cơ bơm, quạt, băng tải và máy công nghiệp phổ thông", "công suất và dòng định mức động cơ, điện áp nguồn, chế độ tải và nhu cầu truyền thông, đối chiếu mã đầy đủ trên nhãn"),
    ("NXBLE-63", "RCBO chống rò", "rcbo", "NXBLE", "chống rò điện bảo vệ người, đồng thời bảo vệ quá tải và ngắn mạch cho nhánh tải", "dòng định mức, dòng rò tác động, số cực và đường cong cắt theo catalog đúng mã"),
    ("NXB-63 1P", "MCB 1 cực", "mcb", "NXB-63", "bảo vệ nhánh tải 1 pha, chiếu sáng, ổ cắm trong tủ điện", "dòng định mức theo tải và tiết diện dây, đường cong cắt theo catalog đúng mã"),
    ("NXB-63 2P", "MCB 2 cực", "mcb", "NXB-63", "bảo vệ nhánh tải 1 pha có cắt cả dây trung tính", "dòng định mức theo tải, nhu cầu cắt trung tính và đường cong cắt"),
    ("NXB-63 3P", "MCB 3 cực", "mcb", "NXB-63", "bảo vệ nhánh tải 3 pha, động cơ nhỏ và tủ máy", "dòng định mức theo tải, khả năng cắt và phối hợp bảo vệ với MCCB phía trên"),
    ("NXB-125", "MCB aptomat tép", "mcb", "NXB-125", "bảo vệ nhánh tải dòng lớn hơn trong tủ phân phối", "dòng định mức, số cực và khả năng cắt theo catalog đúng mã"),
    ("DZ47-63", "MCB aptomat tép", "mcb", "DZ47", "bảo vệ quá tải, ngắn mạch cho tủ điện dân dụng và công nghiệp nhẹ", "dòng định mức theo tải, số cực và đường cong cắt"),
    ("NXBLE-40", "RCBO chống rò", "rcbo", "NXBLE", "chống rò điện cho nhánh ổ cắm, khu vực ẩm ướt, thiết bị cầm tay", "dòng định mức, dòng rò tác động và số cực theo catalog đúng mã"),
    ("NXBLE-32", "RCBO chống rò", "rcbo", "NXBLE", "chống rò điện bảo vệ người cho mạch tải nhỏ trong công trình", "dòng định mức theo tải, dòng rò tác động theo yêu cầu an toàn khu vực lắp đặt"),
    ("DZ47LE-63", "RCBO chống rò", "rcbo", "DZ47LE", "chống rò điện kết hợp bảo vệ quá tải cho tủ phân phối", "dòng định mức, dòng rò tác động, số cực và phối hợp với MCB/MCCB phía trên"),
    ("NM1-125S", "MCCB aptomat khối", "mccb", "NM1", "aptomat khối cho nhánh phân phối và tủ máy", "dòng định mức theo tải, số cực và khả năng cắt theo catalog đúng mã"),
    ("NM1-400S", "MCCB aptomat khối", "mccb", "NM1", "aptomat khối dòng lớn cho tủ phân phối nhà xưởng", "dòng định mức, khả năng cắt, kích thước lắp đặt và phụ kiện đi kèm"),
    ("NM1-630S", "MCCB aptomat khối", "mccb", "NM1", "aptomat khối cho tủ tổng quy mô lớn trong nhà máy", "dòng định mức theo phụ tải tính toán, khả năng cắt và không gian tủ"),
    ("NXM-125S", "MCCB aptomat khối", "mccb", "NXM", "aptomat khối cho tủ phân phối và bảo vệ nhánh tải công nghiệp", "dòng định mức, số cực, khả năng cắt và phụ kiện theo catalog đúng mã"),
    ("NXM-250S", "MCCB aptomat khối", "mccb", "NXM", "aptomat khối cho tủ tổng, tủ phân phối nhà xưởng", "dòng định mức theo tải, khả năng cắt tại điểm lắp và phối hợp chọn lọc"),
    ("NXM-400S", "MCCB aptomat khối", "mccb", "NXM", "aptomat khối dòng lớn cho hệ thống phân phối nhà máy", "dòng định mức, khả năng cắt, điều kiện lắp đặt và phụ kiện đo lường"),
    ("NA1-1000", "ACB máy cắt không khí", "acb", "NA1", "máy cắt tổng tủ MSB, bảo vệ chọn lọc hệ thống điện nhà máy", "dòng định mức theo máy biến áp/phụ tải, khả năng cắt, bộ điều khiển bảo vệ và kiểu lắp đặt"),
    ("NA1-2000", "ACB máy cắt không khí", "acb", "NA1", "máy cắt tổng dòng lớn cho nhà máy, tòa nhà, trạm phân phối nội bộ", "dòng định mức, khả năng cắt, chức năng bảo vệ và phụ kiện đi kèm theo catalog đúng mã"),
    ("NC1-0910", "Contactor", "contactor", "NC1", "đóng cắt động cơ nhỏ, bơm, quạt, chiếu sáng công nghiệp", "dòng tải, điện áp cuộn hút và tần suất đóng cắt"),
    ("NC1-1210", "Contactor", "contactor", "NC1", "khởi động động cơ, bơm nước, máy nén khí nhỏ", "dòng định mức theo động cơ, điện áp cuộn hút và relay nhiệt lắp kèm"),
    ("NC1-1810", "Contactor", "contactor", "NC1", "điều khiển động cơ, tủ bơm, tủ quạt thông gió", "dòng tải, chế độ khởi động trực tiếp hay sao tam giác, điện áp cuộn hút"),
    ("NC1-2510", "Contactor", "contactor", "NC1", "đóng cắt động cơ và tải nhiệt, tủ điều khiển máy", "dòng tải liên tục, điện áp cuộn hút và không gian lắp trong tủ"),
    ("NC1-4011", "Contactor", "contactor", "NC1", "khởi động động cơ công suất trung bình, bơm và quạt công nghiệp", "dòng định mức theo động cơ, điện áp cuộn hút, tiếp điểm phụ"),
    ("NC1-6511", "Contactor", "contactor", "NC1", "điều khiển động cơ lớn, tủ bơm, hệ thống HVAC", "dòng tải, điện áp cuộn hút, relay nhiệt và MCCB bảo vệ phía trên"),
    ("NXC-09", "Contactor", "contactor", "NXC", "đóng cắt động cơ nhỏ và tải công nghiệp phổ thông", "dòng tải, điện áp cuộn hút và tiếp điểm phụ cần dùng"),
    ("NXC-25", "Contactor", "contactor", "NXC", "khởi động động cơ, bơm, quạt trong tủ điều khiển", "dòng định mức theo động cơ, điện áp cuộn hút và relay nhiệt NR2 lắp kèm"),
    ("NXC-65", "Contactor", "contactor", "NXC", "điều khiển động cơ và tải công nghiệp dòng lớn hơn", "dòng tải, chế độ làm việc, phụ kiện tiếp điểm phụ và MCCB bảo vệ"),
    ("NR2-25", "Relay nhiệt", "relay-nhiet", "NR2", "bảo vệ quá tải động cơ lắp kèm contactor khung nhỏ", "dải chỉnh dòng theo dòng định mức động cơ và khung contactor lắp kèm"),
    ("NR2-36", "Relay nhiệt", "relay-nhiet", "NR2", "bảo vệ quá tải động cơ lắp kèm contactor NC1, NXC", "dải chỉnh dòng, cách reset và tiếp điểm báo lỗi cần dùng"),
    ("NR2-93", "Relay nhiệt", "relay-nhiet", "NR2", "bảo vệ quá tải động cơ lắp kèm contactor khung lớn", "dải chỉnh dòng theo nhãn động cơ và tương thích khung contactor"),
    ("NR2-150", "Relay nhiệt", "relay-nhiet", "NR2", "bảo vệ quá tải động cơ lớn trong tủ điều khiển trung tâm", "dải chỉnh dòng, kiểu lắp đặt và phối hợp với MCCB bảo vệ ngắn mạch"),
    ("NVF2-1.5", "Biến tần", "bien-tan", "NVF2", "điều khiển bơm, quạt, băng tải và máy công nghiệp nhỏ", "dòng định mức động cơ, điện áp nguồn và môi trường lắp đặt, đối chiếu mã đầy đủ trên nhãn"),
    ("NVF2-7.5", "Biến tần", "bien-tan", "NVF2", "điều khiển động cơ bơm, quạt, máy nén và dây chuyền sản xuất", "công suất động cơ, dòng tải, nhu cầu điện trở phanh và truyền thông"),
    ("NVF2-15", "Biến tần", "bien-tan", "NVF2", "điều khiển tốc độ động cơ công nghiệp quy mô trung bình", "dòng định mức, chế độ tải nặng/nhẹ và tản nhiệt trong tủ"),
    ("NVF3-5.5", "Biến tần", "bien-tan", "NVF3", "điều khiển động cơ máy công nghiệp, băng tải, hệ thống nâng hạ", "dòng định mức, chế độ điều khiển và phụ kiện lọc, phanh đi kèm"),
    ("NVF3-11", "Biến tần", "bien-tan", "NVF3", "điều khiển bơm, quạt và máy sản xuất yêu cầu ổn định tốc độ", "công suất/dòng động cơ, điện áp nguồn và card truyền thông cần dùng"),
    ("NVF3-22", "Biến tần", "bien-tan", "NVF3", "điều khiển động cơ công nghiệp công suất lớn hơn trong nhà xưởng", "dòng định mức, chế độ tải, tản nhiệt và phụ kiện đi kèm theo catalog đúng mã"),
    ("NJR2-7.5", "Khởi động mềm", "khoi-dong-mem", "NJR2", "khởi động êm động cơ bơm, quạt, giảm sụt áp khi khởi động", "công suất/dòng động cơ, điện áp nguồn và chế độ khởi động yêu cầu"),
    ("NJR2-15", "Khởi động mềm", "khoi-dong-mem", "NJR2", "khởi động mềm động cơ máy nén, bơm nước, quạt công nghiệp", "dòng định mức động cơ, thời gian khởi động và contactor bypass nếu cần"),
    ("NJR2-30", "Khởi động mềm", "khoi-dong-mem", "NJR2", "khởi động mềm động cơ công suất lớn, bảo vệ cơ khí và lưới điện", "dòng tải, chế độ dừng mềm và phối hợp bảo vệ quá tải"),
    ("PLC Chint", "PLC điều khiển lập trình", "plc", "PLC", "điều khiển tự động máy, băng tải, tủ điều khiển nhà xưởng", "số ngõ vào/ra, loại ngõ ra, module mở rộng và truyền thông, đối chiếu catalog Chint đúng mã khi đặt"),
    ("HMI Chint", "Màn hình HMI", "hmi", "HMI", "giám sát và vận hành máy, tủ điều khiển PLC", "kích thước màn hình, cổng truyền thông với PLC và điều kiện môi trường, đối chiếu catalog đúng mã"),
    ("NP2-BA31", "Nút nhấn", "dieu-khien", "NP2", "nút nhấn điều khiển khởi động, dừng máy trong tủ điện", "màu nút, loại tiếp điểm và đường kính lỗ khoan theo catalog đúng mã"),
    ("ND16-22B", "Đèn báo", "dieu-khien", "ND16", "đèn báo trạng thái nguồn, chạy máy, báo lỗi trên mặt tủ", "màu đèn, điện áp cấp và đường kính lỗ khoan theo catalog đúng mã"),
    ("JQX-13F", "Relay trung gian", "dieu-khien", "JQX", "relay trung gian điều khiển, liên động tín hiệu trong tủ điện", "điện áp cuộn hút, số tiếp điểm và đế relay lắp kèm"),
    ("NZ7-125", "ATS chuyển nguồn tự động", "bao-ve-ats", "NZ7", "chuyển nguồn tự động giữa điện lưới và máy phát cho công trình, nhà xưởng", "dòng định mức theo phụ tải, số cực, điện áp điều khiển và thời gian chuyển nguồn"),
    ("NU6-40", "Chống sét lan truyền", "bao-ve-ats", "NU6", "chống sét lan truyền bảo vệ tủ phân phối, thiết bị điện tử trong công trình", "cấp bảo vệ, điện áp làm việc, dòng xả và sơ đồ nối đất theo catalog đúng mã"),
]

def slugify(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("đ", "d").replace("Đ", "D").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def faq_sp(ma):
    return json.dumps([
        {"q": f"{ma} giá bao nhiêu tại Thành Đạt Electric?",
         "a": f"Giá {ma} báo theo số lượng và thời điểm đặt. Gửi mã {ma} qua Zalo hoặc gọi {HOTLINE} để nhận báo giá."},
        {"q": f"Chọn {ma} cần kiểm tra thông tin gì?",
         "a": f"Kiểm tra dòng tải, điện áp, số cực hoặc điện áp điều khiển và phụ kiện đi kèm theo nhãn/catalog Chint đúng mã {ma} trước khi đặt."},
        {"q": f"{ma} có phải hàng Chint chính hãng không?",
         "a": f"Sản phẩm bán theo mã hãng Chint {ma}, khách đối chiếu nhãn và mã trên thiết bị khi nhận hàng."},
        {"q": "Thành Đạt Electric giao hàng ở đâu?",
         "a": "Thành Đạt Electric tại Hà Đông, Hà Nội, giao hàng toàn quốc cho nhà xưởng, công trình và tủ điện."},
    ], ensure_ascii=False)

def build_products():
    rows, kho = [], []
    for ma, nhom, cat, dong, ung_dung, tieu_chi in P:
        ten = f"{nhom} Chint {dong} {ma}"
        slug = slugify(ten)
        anh = f"chint-{slugify(ma)}.svg"
        alt = f"{ten} chính hãng Chint"
        mo_ta = (f"{ten} dùng cho {ung_dung}. Thiết bị điện công nghiệp Chint "
                 f"bán theo mã hãng {ma}, tư vấn chọn đúng tải và báo giá tại Thành Đạt Electric, hotline {HOTLINE}.")
        thong_so = (f"Mã hãng Chint: {ma}; Dòng sản phẩm: {dong}; Nhóm thiết bị: {nhom}; "
                    f"Ứng dụng: {ung_dung}; Tiêu chí chọn: {tieu_chi}; "
                    f"Lưu ý: kiểm tra nhãn và catalog Chint đúng mã {ma} trước khi lắp đặt, không suy thông số từ mã tương tự")
        rows.append({
            "Ma_TDL": f"TDL-CHINT-{ma}", "Ma_hang": ma, "Ten_san_pham": ten, "Danh_muc": cat,
            "Dong_san_pham": dong, "Gia": "", "Mo_ta_ngan": mo_ta, "Thong_so": thong_so,
            "Anh_chinh": anh, "Anh_phu": "", "Alt": alt, "YouTube": "",
            "URL_nguon": URL_HANG, "Trang_thai": "Dang", "Ngay_dang": NGAY, "Slug": slug,
            "SEO_title": f"{ten} | Thành Đạt Electric",
            "Meta_description": f"{ten}: {ung_dung}. Giá liên hệ báo giá theo số lượng, hotline/Zalo {HOTLINE}, giao toàn quốc.",
            "FAQ": faq_sp(ma),
        })
        kho.append({"Ma_TDL": f"TDL-CHINT-{ma}", "Ma_hang": ma, "File_anh": anh,
                    "URL_R2_du_kien": f"kho-anh-tdl/chint-thanhdatelectric/{anh}",
                    "URL_nguon": "", "Alt": alt,
                    "Trang_thai": "Anh_that_cho_R2"})
    return rows, kho

CHU_LUC = ["NXB-63", "NM1-250S", "NC1-3210", "NVF2-5.5", "NXBLE-63"]
GOC_CHU_LUC = [
    ("Cách chọn {ma} đúng tải cho tủ điện công nghiệp", "chọn đúng tải, tránh chọn thừa hoặc thiếu gây nhảy bảo vệ và tốn chi phí"),
    ("{ma} dùng cho ứng dụng nào, khi nào nên chọn", "nhận diện đúng ứng dụng thực tế trước khi quyết định mua"),
    ("Lỗi thường gặp khi lắp và vận hành {ma}", "tránh các lỗi đấu nối, cài đặt và phối hợp bảo vệ hay gặp tại công trình"),
    ("So sánh {ma} với mã lân cận cùng dòng Chint", "cân nhắc giữa các mã gần nhau theo tải thật thay vì chọn theo cảm tính"),
    ("Checklist kiểm tra {ma} trước khi đặt hàng và nghiệm thu", "đối chiếu nhãn, mã hãng, phụ kiện và điều kiện lắp đặt trước khi thanh toán"),
    ("Báo giá {ma} tại Hà Đông, Hà Nội và giao toàn quốc", "cách gửi mã, số lượng để nhận báo giá nhanh và đúng cấu hình"),
]
BAI_CHON = [
    ("Cách chọn MCB Chint NXB-63, DZ47 cho tủ điện công nghiệp", "mcb"),
    ("Cách chọn MCCB Chint NM1, NXM theo phụ tải", "mccb"),
    ("Phân biệt MCB, MCCB và ACB Chint trong tủ phân phối", "mccb"),
    ("Cách chọn contactor Chint NC1, NXC theo động cơ", "contactor"),
    ("Chọn relay nhiệt Chint NR2 lắp kèm contactor NC1", "relay-nhiet"),
    ("Khởi động sao tam giác bằng contactor Chint NC1 cần lưu ý gì", "contactor"),
    ("Cách chọn biến tần Chint NVF2 cho bơm, quạt, băng tải", "bien-tan"),
    ("So sánh biến tần Chint NVF2 và NVF3 theo ứng dụng", "bien-tan"),
    ("Khởi động mềm Chint NJR2 khác biến tần ở điểm nào", "khoi-dong-mem"),
    ("Cách chọn khởi động mềm Chint NJR2 cho bơm và quạt", "khoi-dong-mem"),
    ("PLC và HMI Chint trong tủ điều khiển: chọn theo điểm vào ra", "plc"),
    ("Kết nối HMI Chint với PLC trong tủ điều khiển máy", "hmi"),
    ("Nút nhấn NP2 và đèn báo ND16 Chint chọn màu, điện áp thế nào", "dieu-khien"),
    ("Relay trung gian JQX Chint chọn điện áp cuộn hút và tiếp điểm", "dieu-khien"),
    ("RCBO Chint NXBLE, DZ47LE chống rò điện chọn dòng rò thế nào", "rcbo"),
    ("ATS Chint NZ7 chuyển nguồn lưới máy phát chọn dòng thế nào", "bao-ve-ats"),
    ("Chống sét lan truyền Chint NU6 lắp ở tủ nào cho đúng", "bao-ve-ats"),
    ("ACB Chint NA1 cho tủ MSB: tiêu chí chọn và nghiệm thu", "acb"),
    ("Phối hợp bảo vệ chọn lọc MCB, MCCB, ACB Chint trong nhà xưởng", "acb"),
    ("Quy trình gửi mã thiết bị Chint để báo giá đúng và nhanh", "contactor"),
]

def noi_dung_bai(tieu_de, trong_tam, sp, cat_slug):
    ma = sp["Ma_hang"] if sp else "thiết bị Chint"
    link_sp = (f'<a href="/san-pham/{sp["Slug"]}/">{sp["Ten_san_pham"]}</a>' if sp else "thiết bị Chint")
    cat_name = CAT[cat_slug][1]
    return f"""<p>{tieu_de} là nội dung Thành Đạt Electric tư vấn thường xuyên cho khách làm tủ điện nhà xưởng, tủ máy và cải tạo hệ thống cũ. Trọng tâm của bài là {trong_tam}. Nguyên tắc xuyên suốt: chọn thiết bị theo tải thật, điện áp thật và điều kiện lắp đặt thật, đối chiếu nhãn và catalog Chint đúng mã trước khi đặt hàng, không chọn theo cảm tính hay chỉ nhìn giá rẻ nhất.</p>
<h2>Nguyên tắc chọn đúng ngay từ đầu</h2>
<p>Trước hết cần xác định rõ tải: dòng điện làm việc, điện áp nguồn, số pha, chế độ khởi động và thời gian vận hành liên tục. Với {link_sp}, hãy ghi lại mã hãng đầy đủ trên nhãn thiết bị cũ hoặc trong bản vẽ tủ điện, chụp ảnh nhãn và ảnh vị trí lắp đặt để đối chiếu. Các thông số chi tiết như khả năng cắt, dải chỉnh dòng hay điện áp điều khiển phải kiểm tra trên catalog Chint đúng mã {ma}, không suy ra từ mã tương tự của hãng khác.</p>
<h2>Tiêu chí kiểm tra tại công trình</h2>
<p>Kiểm tra không gian lắp đặt trong tủ, khoảng cách tản nhiệt, tiết diện dây dẫn và đầu cốt đấu nối. Thiết bị bảo vệ phía trên và phía dưới cần phối hợp chọn lọc để sự cố nhánh nhỏ không làm mất điện toàn bộ tủ. Nếu thay thế thiết bị cũ khác hãng, cần so sánh kích thước, cách đấu nối và phụ kiện đi kèm, không chỉ so dòng định mức ghi trên vỏ.</p>
<h2>Lỗi thường gặp và cách tránh</h2>
<p>Lỗi phổ biến nhất là chọn dòng định mức quá sát tải khiến thiết bị tác động khi khởi động, hoặc chọn quá lớn khiến bảo vệ không còn ý nghĩa với dây dẫn. Lỗi thứ hai là bỏ qua điện áp điều khiển của cuộn hút, cuộn cắt và tiếp điểm phụ. Lỗi thứ ba là không kiểm tra phụ kiện đi kèm như relay nhiệt, tiếp điểm phụ, module truyền thông. Xem thêm nhóm <a href="/danh-muc/{cat_slug}/">{cat_name}</a> để chọn đúng dòng sản phẩm trước khi chốt mã.</p>
<h2>Kết luận và cách đặt hàng</h2>
<p>Khi đã xác định được mã, gửi mã hãng kèm số lượng và ảnh nhãn qua Zalo hoặc gọi {HOTLINE} để Thành Đạt Electric tại Hà Đông, Hà Nội kiểm tra cấu hình và báo giá. Giá báo theo số lượng và thời điểm đặt, giao hàng toàn quốc cho nhà xưởng, công trình và tủ điện.</p>"""

def faq_bai(tieu_de, ma):
    return json.dumps([
        {"q": f"{tieu_de} cần chuẩn bị thông tin gì?",
         "a": f"Chuẩn bị mã hãng {ma} nếu đã có, dòng tải, điện áp nguồn, số lượng và ảnh nhãn thiết bị cũ hoặc ảnh tủ điện để đối chiếu đúng cấu hình."},
        {"q": "Thông số chi tiết của thiết bị Chint kiểm tra ở đâu?",
         "a": "Kiểm tra nhãn trên thiết bị và catalog Chint đúng mã hãng. Không suy thông số từ mã tương tự hoặc từ trang bán hàng của shop khác."},
        {"q": "Thành Đạt Electric báo giá và giao hàng thế nào?",
         "a": f"Gửi mã và số lượng qua Zalo hoặc gọi {HOTLINE} để nhận báo giá theo thời điểm đặt. Thành Đạt Electric tại Hà Đông, Hà Nội, giao hàng toàn quốc."},
    ], ensure_ascii=False)

def build_articles(products):
    by_ma = {p["Ma_hang"]: p for p in products}
    rows = []
    for ma in CHU_LUC:
        sp = by_ma[ma]
        for mau_tieu_de, trong_tam in GOC_CHU_LUC:
            rows.append((mau_tieu_de.format(ma=ma), trong_tam, sp, sp["Danh_muc"]))
    for tieu_de, cat_slug in BAI_CHON:
        sp = next((p for p in products if p["Danh_muc"] == cat_slug), products[0])
        rows.append((tieu_de, "chọn đúng nhóm thiết bị Chint theo tải và ứng dụng thực tế", sp, cat_slug))
    out = []
    for tieu_de, trong_tam, sp, cat_slug in rows:
        out.append({
            "Slug": slugify(tieu_de), "Tieu_de": tieu_de, "Danh_muc": CAT[cat_slug][1],
            "Mo_ta_ngan": f"{tieu_de}: nguyên tắc chọn, lỗi thường gặp và trình tự kiểm tra trước khi đặt hàng, tư vấn bởi Thành Đạt Electric, hotline {HOTLINE}.",
            "Noi_dung": noi_dung_bai(tieu_de, trong_tam, sp, cat_slug),
            "Anh_hero": sp["Anh_chinh"], "Alt": f"{tieu_de} - thiết bị điện Chint tại Thành Đạt Electric",
            "YouTube": "", "Trang_thai": "Dang", "Ngay_dang": NGAY,
            "SEO_title": f"{tieu_de} | Thành Đạt Electric",
            "Meta_description": f"{tieu_de}. Tư vấn theo mã hãng Chint, báo giá theo số lượng, hotline/Zalo {HOTLINE}, giao toàn quốc.",
            "FAQ": faq_bai(tieu_de, sp["Ma_hang"]),
        })
    assert len({r["Slug"] for r in out}) == len(out), "trùng slug bài viết"
    return out

NAVY, BLUE, GREY = "#0a2a4a", "#005bac", "#5b6b7a"

def esc(s):
    return html.escape(str(s), quote=True)

def make_image(p):
    """Ảnh thẻ SVG 900x900: nền sáng, khối thiết bị, mã lớn, dải thương hiệu."""
    ten_nhom = p["Ten_san_pham"].replace(p["Ma_hang"], "").strip()
    ma_size = 72 if len(p["Ma_hang"]) <= 12 else 56
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900" viewBox="0 0 900 900">
<rect width="900" height="900" fill="#f4f7fa"/>
<rect x="0" y="0" width="900" height="18" fill="{BLUE}"/>
<rect x="300" y="120" width="300" height="380" rx="28" fill="#e2e8ee" stroke="{GREY}" stroke-width="4"/>
<rect x="300" y="120" width="300" height="70" fill="{NAVY}"/>
<text x="450" y="166" font-family="'Be Vietnam Pro',Arial,sans-serif" font-size="40" font-weight="700" fill="#ffffff" text-anchor="middle">Chint</text>
<circle cx="367" cy="257" r="22" fill="none" stroke="{GREY}" stroke-width="5"/>
<circle cx="450" cy="257" r="22" fill="none" stroke="{GREY}" stroke-width="5"/>
<circle cx="533" cy="257" r="22" fill="none" stroke="{GREY}" stroke-width="5"/>
<circle cx="367" cy="427" r="22" fill="none" stroke="{GREY}" stroke-width="5"/>
<circle cx="450" cy="427" r="22" fill="none" stroke="{GREY}" stroke-width="5"/>
<circle cx="533" cy="427" r="22" fill="none" stroke="{GREY}" stroke-width="5"/>
<rect x="325" y="305" width="250" height="70" fill="{BLUE}"/>
<text x="450" y="350" font-family="'Be Vietnam Pro',Arial,sans-serif" font-size="30" font-weight="700" fill="#ffffff" text-anchor="middle">{esc(p["Dong_san_pham"][:18])}</text>
<text x="450" y="585" font-family="'Be Vietnam Pro',Arial,sans-serif" font-size="42" font-weight="700" fill="{NAVY}" text-anchor="middle">{esc(ten_nhom[:42])}</text>
<text x="450" y="670" font-family="'Be Vietnam Pro',Arial,sans-serif" font-size="{ma_size}" font-weight="800" fill="{BLUE}" text-anchor="middle">{esc(p["Ma_hang"])}</text>
<text x="450" y="725" font-family="'Be Vietnam Pro',Arial,sans-serif" font-size="32" fill="{GREY}" text-anchor="middle">Mã TDL: {esc(p["Ma_TDL"])} · Liên hệ báo giá</text>
<rect x="0" y="812" width="900" height="88" fill="{NAVY}"/>
<text x="450" y="868" font-family="'Be Vietnam Pro',Arial,sans-serif" font-size="40" font-weight="700" fill="#ffffff" text-anchor="middle">THÀNH ĐẠT ELECTRIC · {HOTLINE}</text>
</svg>
'''
    path = os.path.join(BASE, "images", p["Anh_chinh"])
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg)
    return os.path.getsize(path)

def write_csv(name, rows, fields):
    with open(os.path.join(BASE, "data", name), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)

def main():
    os.makedirs(os.path.join(BASE, "data"), exist_ok=True)
    os.makedirs(os.path.join(BASE, "images"), exist_ok=True)
    products, kho = build_products()
    assert len(products) == 50, len(products)
    assert len({p["Slug"] for p in products}) == 50
    assert len({p["Ma_TDL"] for p in products}) == 50
    articles = build_articles(products)
    assert len(articles) == 50, len(articles)
    sizes = [0]
    write_csv("san_pham.csv", products, list(products[0].keys()))
    write_csv("bai_viet.csv", articles, list(articles[0].keys()))
    write_csv("kho_anh.csv", kho, list(kho[0].keys()))
    write_csv("danh_muc.csv",
              [{"Slug": s, "Ten_danh_muc": n, "Mo_ta": m, "Thu_tu": i + 1, "Trang_thai": "Dang"}
               for i, (s, n, m) in enumerate(CATEGORIES)],
              ["Slug", "Ten_danh_muc", "Mo_ta", "Thu_tu", "Trang_thai"])
    config = [
        ("DOMAIN", "chint.thanhdatelectric.com"),
        ("BRAND", "Chint"),
        ("HOTLINE", HOTLINE),
        ("EMAIL_CHU", "thanhdatledtdl@gmail.com"),
        ("SHEET_DB_NAME", "WEB_CHINT_THANHDATELECTRIC_DB"),
        ("SHEET_DB_ID", ""),
        ("GITHUB_OWNER", "thanhdatledtdl-cell"),
        ("GITHUB_REPO_NAME", "chint-thanhdatelectric"),
        ("GITHUB_REPO", "thanhdatledtdl-cell/chint-thanhdatelectric"),
        ("GITHUB_BRANCH", "main"),
        ("GITHUB_PAGES_URL", "https://thanhdatledtdl-cell.github.io/chint-thanhdatelectric/"),
        ("R2_BUCKET", "tdl-images"),
        ("R2_PREFIX", "kho-anh-tdl/chint-thanhdatelectric/"),
        ("R2_PUBLIC_BASE", ""),
    ]
    write_csv("config.csv", [{"Khoa": k, "Gia_tri": v} for k, v in config], ["Khoa", "Gia_tri"])
    print(f"OK: {len(products)} SP, {len(articles)} bài, {len(CATEGORIES)} danh mục, "
          "ảnh thật JPG trong images/ (manifest research/image-manifest.csv)")

if __name__ == "__main__":
    main()
