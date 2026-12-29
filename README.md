# Chint — Thành Đạt Electric (chint.thanhdatelectric.com)

Source repo-ready cho website tĩnh thiết bị điện công nghiệp Chint,
chuẩn ChipLED V3, nhân bản từ khung web LS. Chưa deploy: chờ tạo
GitHub repo `thanhdatledtdl-cell/chint-thanhdatelectric`, Sheet
`WEB_CHINT_THANHDATELECTRIC_DB` (ID để trống trong `data/config.csv`), DNS
Cloudflare CNAME `chint` và R2 trên tài khoản thanhdatledtdl@gmail.com.

## Cấu trúc

- `generate.py` — generator Python thuần, đọc `data/*.csv`, sinh HTML tĩnh,
  `sitemap.xml`, `robots.txt`, `CNAME` (chint.thanhdatelectric.com), `404.html`.
  Font Be Vietnam Pro, màu Chint xanh dương/trắng/navy.
- `data/san_pham.csv` (50 SP), `data/bai_viet.csv` (50 bài),
  `data/danh_muc.csv` (12 danh mục), `data/kho_anh.csv`, `data/config.csv`
  — dữ liệu import vào Sheet (tab SAN_PHAM/BAI_VIET/DANH_MUC/Kho_Anh/CONFIG).
- `images/` — 50 ảnh sản phẩm thật JPG vuông 900x900 dưới 200KB, nướng dải
  THÀNH ĐẠT ELECTRIC · 0919931213. Nguồn từng ảnh trong
  `research/image-manifest.csv`.
- `apps-script/Code.gs` — menu "Đẩy web Chint" trong Sheet (Kiểm tra dữ liệu /
  Đẩy web lên GitHub / Xuất sitemap) + API Web App có APP_PIN, token trong
  Script Properties.
- `quan-ly/index.html` — app quản lý web tĩnh Chint (mặt tiền điều khiển).
- `HUONG-DAN.md` — hướng dẫn vận hành và bước cài đặt một lần.
- `tools/build_chint.py` — sinh lại CSV; `tools/check_site.py` —
  quét sitemap local lỗi 0.

## 5 mã chủ lực

NXB-63 (MCB), NM1-250S (MCCB), NC1-3210 (contactor), NVF2-5.5 (biến tần),
NXBLE-63 (RCBO chống rò). 30/50 bài viết xoay quanh 5 mã này (mỗi mã 6 bài),
20 bài còn lại là bài chọn thiết bị. Lô tuần: 50 sản phẩm + 50 bài,
ưu tiên 2-5 mã chủ lực của thương hiệu.

## Chạy lại

```bash
python3 tools/build_chint.py
python3 generate.py
python3 tools/check_site.py
```

## Lưu ý ảnh và thông số

Ảnh sản phẩm thật sạch, không logo/watermark shop khác, resize vuông 900,
nướng dải Thành Đạt Electric + hotline, lưu JPG dưới 200KB. Nguồn từng ảnh
ghi trong `research/image-manifest.csv`. Khi upload R2 dùng prefix
`kho-anh-tdl/chint-thanhdatelectric/`, kiểm link 200 rồi mới đổi sang R2.
Đường dẫn R2 trong kho_anh.csv là dự kiến, chưa có domain R2 thật.

Không bịa thông số chi tiết: trang sản phẩm chỉ ghi nhóm/dòng/ứng dụng/tiêu
chí chọn và lưu ý kiểm tra nhãn/catalog Chint đúng mã. Giá trống hiện
"Liên hệ báo giá". URL_nguon để trang hãng https://www.chintglobal.com/.
Mã PLC/HMI để dạng dòng "PLC Chint"/"HMI Chint", mã biến tần NVF2/NVF3 và
khởi động mềm NJR2 ghi theo công suất phổ thông — đối chiếu catalog Chint
đúng mã đầy đủ trước khi báo giá thật.
