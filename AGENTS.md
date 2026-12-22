# AGENTS.md — Quy Chuẩn Kỹ Thuật Dự Án Thần Số Học Pythagoras Offline

Tài liệu cô đọng các bài học thực tế từ bản **V2.1 + AI 3 Lớp** để các lần nâng cấp sau chạy nhanh, sạch và không hồi quy.

## 1. An toàn tệp & Zero-CDN tuyệt đối
- Luôn sao lưu bản ổn định cũ (vd: `backup_V20_index.html`) trước khi ghi đè `index.html`.
- Phát triển và chạy Verification Gate trên bản có phiên bản (`1222_Than_So_Hoc_Pythagoras_V21.html`), đạt 100% mới sao chép byte-equal sang `index.html` để phát hành GitHub Pages.
- **Zero-CDN:** Không đặt chuỗi `http://` hoặc `https://` nguyên bản trong tệp HTML (kể cả trong comment hoặc `xmlns` của inline `<svg>`). Khi cần dựng endpoint gọi API động cho tính năng người dùng tự cấu hình (Lớp 1/2), nối chuỗi `'https:' + '//...'`.
- Bảo toàn nguyên vẹn API `window.NumerologyEngine` và 3 ca kiểm thử chuẩn (`NGUYỄN ĐỨC ANH`, `ĐẶNG THÚY VY`, `NGUYỄN TIẾN TÚC`), cùng thông tin `Tư Vấn Viên: HOÀNG THỊ HỒNG - 0375150507`.

## 2. Quy chuẩn SVG đổi màu động theo 3 chế độ chống lóa
- Dùng thuộc tính `data-theme="sun" | "overcast" | "night"` trên `<html>` (lưu `localStorage` `'tsh_theme_v21'`).
- Ba bảng màu bắt buộc:
  - `sun` (Nắng gắt): nền `#FAF8F5`, thẻ `#FFFFFF`, chữ `#1F2937`, nhấn `#B8860B` / `#2C3E50`.
  - `overcast` (Trời râm): nền `#F1F5F9`, thẻ `#FFFFFF`, nhấn `#0F766E`.
  - `night` (Buổi tối): nền `#0F172A`, thẻ `#1E293B` viền `#334155`, chữ `#F8FAFC`, nhấn `#F5C542` / `#A78BFA`.
- **Cấm dùng mã màu `#...` cứng bên trong các hàm sinh SVG** (`renderTriangleSvg`, `renderPyramidSvg`, `renderGridChartSvg`). Tất cả fill/stroke/text phải dùng biến `--svg-*` và `currentColor` để tự động sáng rõ trên nền tối `#0F172A`.
- Trong `@media print`, luôn ép lại bộ biến `--bg`, `--card`, `--ink`, `--svg-*` về tông sáng trên nền trắng `#FFFFFF`, đồng thời mở toàn bộ `.disclosure-body` và ẩn `.fab-ai`, `.header-controls`, `#tab-ai`.

## 3. UI/UX di động cho độc giả 38–58 tuổi
- Cỡ chữ nhanh `A- / A / A+` qua `html[data-font="sm" | "md" | "lg"]` (lưu `'tsh_fontsize_v21'`), riêng `<input>` / `<textarea>` giữ `font-size: max(16px, 1rem)` tránh iOS Safari tự phóng to.
- Dùng `min-height: 100dvh`, `overflow-x: clip`, chống vỡ khung ngang ở `360px`.
- Mọi nút bấm/công tắc đạt tối thiểu `48px × 48px`, khoảng cách tối thiểu `8px`.
- Chống rớt từ mồ côi: `text-wrap: balance` cho tiêu đề, `text-wrap: pretty` cho đoạn luận giải, `.nowrap-term { white-space: nowrap; }` cho tên/SĐT/cụm ngắn.
- Áp dụng **Progressive Disclosure** (Mở từng lớp) cho toàn bộ 16 thẻ ở Tab 1 kèm nút `Mở tất cả luận giải / Thu gọn tất cả`.

## 4. Xuất thẻ tóm tắt PNG bằng HTML5 Canvas offline
- Vẽ trực tiếp bằng Canvas 2D (`1080 × 1350`), không dùng thư viện ngoài (`html2canvas` v.v.).
- Đồng bộ màu theo theme đang bật (`sun` / `overcast` / `night`), hiển thị đủ Họ tên, Ngày sinh, Tam giác vàng, 3 từ khóa cốt lõi và chân thẻ `Tư Vấn Viên: HOÀNG THỊ HỒNG - 0375150507`.
- Tải xuống ưu tiên `canvas.toBlob` + `URL.createObjectURL`, dự phòng `canvas.toDataURL('image/png')`.

## 5. Kiến trúc Trợ Lý AI 3 lớp an toàn
- Tự động đóng gói ngữ cảnh `buildAiSystemContext(result)` gồm đủ 16 chỉ số, 4 chặng vận trình, năm/tháng cá nhân và biểu đồ 3×3.
- **Lớp 1 (Mặc định):** Google Apps Script Web App (`1222_Cau_Noi_AI_Than_So_Hoc.gs`), giữ bí mật `GEMINI_API_KEY` và `SHARED_PASSCODE` trong `PropertiesService.getScriptProperties()`. Phía web gửi `POST` với `Content-Type: text/plain;charset=utf-8` để tránh CORS preflight `OPTIONS`.
- **Lớp 2 (Dự phòng BYOK):** Gọi trực tiếp Gemini REST API từ khóa cá nhân do người dùng nhập (chỉ lưu `localStorage` máy khách).
- **Lớp 3 (Dự phòng Offline 100%):** Hàm `generateOfflineAiAnswer(question, result)` tổng hợp tức thì từ kho dữ liệu luận giải nội bộ; mọi lỗi mạng/timeout/thiếu khóa ở Lớp 1–2 đều rơi mượt xuống Lớp 3, không bao giờ treo trang.

## 6. Quy tắc Năm cá nhân theo sinh nhật & Bảng màu thực tế (V2.1.1)
- Dùng `getPersonalYearInfo(birthDay, birthMonth, targetDay, targetMonth, targetYear)`: nếu ngày tra cứu **chưa đến sinh nhật** trong năm dương lịch đó thì **trừ 1** (chu kỳ quay vòng `1 − 1 → 9`), đồng thời cập nhật đồng bộ cho `personalYear`, `currentAge`, trọn 1 chu kỳ 9 Năm cá nhân, 6 Tháng cá nhân, `calculatePersonalDay` và ngữ cảnh AI.
- Mục **Bảng màu & phong cách tham khảo** cho đủ 12 con số (`1–9, 11, 22, 33`) bắt buộc kèm `mainSwatches` (3 màu) và `accentSwatches` (2 màu) có mã `hex` và màu chữ `text` tương phản rõ, hiển thị thành dải màu `.palette-strip` + thẻ màu thực `.swatch-pill`.

## 7. Chuẩn V2.2: QR Offline, Zalo In-App Modal, BRAND_CONFIG & Deploy `.bat`
- **`BRAND_CONFIG` (White-Label 1 nguồn duy nhất):** Khai báo `appName`, `version`, `consultantRole`, `consultantName`, `phone`, `zaloUrl` (`'https:' + '//zalo.me/...'` giữ chuẩn Zero-CDN) ở đầu `<script>`; gọi `applyBrandConfig()` đồng bộ mọi vị trí (Header, Thẻ liên hệ, Footer, QR, Canvas PNG, lời chào Zalo, Prompt AI).
- **QR Code thuần JS chuẩn ISO/IEC 18004 (Byte mode, Level M, V1–V6):** GF(256) `0x11D`, Reed-Solomon thực tế, **quan trọng:** ghi bit format MSB `14..0` đúng vị trí Hình 25 (Copy 2 chỉ ghi 7 bit ở cột 8 đáy trái `(n-1..n-7,8)` để **không ghi đè dark module cố định `(4v+9,8) = 1`** và 8 bit ở hàng 8 góc phải trên `(8,n-8..n-1)`). Luôn kiểm chứng round-trip decode + BCH(15,5) syndrome = 0.
- **Zalo / In-App Browser Download Fallback:** Nhận diện qua UA `/Zalo|FBAN|FBAV|FB_IAB|Messenger|Instagram|Line\/|MicroMessenger/i`; khi tải PNG/in PDF trong trình duyệt nhúng thì mở Modal xem trước `<img src="data:image/png;base64,...">` kèm hướng dẫn chữ to *"Chạm giữ vào ảnh 2 giây → Chọn Lưu ảnh"* và nút chép link mở Chrome/Safari.
- **Web Share API Level 2:** Ẩn `#shareCardBtn` nếu không có `navigator.share`; ưu tiên `navigator.canShare({ files: [file] })` chia sẻ trực tiếp ảnh PNG, rơi mượt về chia sẻ link hoặc Modal nếu không hỗ trợ.
- **URL Hash Deep-Link & Invite:** Dùng `#n=...&d=...&m=...&y=...&yv=...` (tránh đổi query path làm trượt cache Service Worker) và `#invite=1&from=...&lp=...` cho lời mời xem độ hợp lan truyền trên Zalo.
- **Web Speech TTS (`vi-VN`, chuẩn bền vững V2.2.1):**
  - Không gọi `cancel()` khi `speechSynthesis` đang rảnh (tránh race condition tự hủy utterance mới trên Chrome/Edge/Android/Safari); khi đang bận thì tăng `ttsSessionId`, `cancel()` 1 lần và đợi `80ms` trước khi phát mới.
  - Luôn làm ấm `getVoices()` + lắng nghe `voiceschanged`; chuẩn hóa ngày `dd/mm/yyyy`, chia văn bản dài thành từng đoạn `≤ 165` ký tự (tránh regex lookbehind để tương thích iOS Safari cũ) và giữ tham chiếu `activeUtterance` ở scope ngoài chống GC.
  - Gọi `resume()` khi `paused`, đặt watchdog `onstart` và fallback thử lại 1 lần bằng giọng local `vi-VN` (hoặc `voice = null` + `lang = 'vi-VN'`) khi gặp `'network'`/`'synthesis-failed'`; nếu vẫn thất bại (nhất là trong Zalo/FB In-App Browser) phải reset nút và hiện toast hướng dẫn rõ.
  - Mỗi lần sửa tệp HTML phát hành phải nâng `CACHE_NAME` trong `sw.js` (vd: `v2.2.0` → `v2.2.1`).
- **Đóng gói `.bat` 1 chạm (`1222_Mo_Va_Day_Web_V22.bat`):** Dùng UTF-8 (`chcp 65001 >nul`), xuống dòng CRLF, menu `[1]` mở xem thử cục bộ và `[2]` kiểm tra `git` → liệt kê `git status --short` → hỏi `Y/N` trước khi `git add/commit/push`, dừng an toàn nếu cần đăng nhập GitHub.
