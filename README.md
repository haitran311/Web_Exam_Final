# Ôn thi Cuối kỳ — Lập trình Web (CO3049)

Ứng dụng web ôn tập trắc nghiệm & tự luận được xây dựng bằng **Streamlit**, tổng hợp toàn bộ kiến thức từ `Slide/` (14 file PDF duy nhất; `Chapter 3 - Introduction to Javascript.pdf` và `(1).pdf` trùng nội dung 100%), `LABs/` (`Lab01.pdf`–`Lab04.pdf`), và 10 file đề/đáp án từ `EXAM/` (2019–2025).

> **Cấu trúc thi cuối kỳ chính thức:** 90 phút · Không dùng tài liệu · **40 câu trắc nghiệm (7 điểm)** + **Tự luận viết code trên giấy (3 điểm)**.

## Cách chạy

```powershell
streamlit run app.py
```

Hoặc cài dependencies trước (nếu chạy trên máy mới):

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\streamlit run app.py
```

## Tính năng chính

0. **Chuyển đổi giao diện Sáng / Tối** ngay trên thanh sidebar (tự lưu lựa chọn vào `progress.json`, đồng bộ cả widget Streamlit lẫn đồng hồ đếm ngược).
1. **Tổng quan**: Bảng điều khiển tiến độ tổng thể, KPI, gợi ý chương yếu và lưới tiến độ 12 chương.
2. **Tổng hợp lý thuyết**: Tóm tắt trọng tâm 12 chương kèm bảng so sánh nhanh, ví dụ code, cảnh báo *Bẫy đề thi hay gặp*, tìm kiếm toàn văn và gợi ý dạng tự luận cũ.
3. **Luyện tập theo chương**: Lọc theo chương / nguồn (đề thật vs tự tạo) / độ khó / trạng thái, trộn đề, 2 chế độ (Từng câu & Danh sách). **Mỗi câu dù trả lời đúng hay sai đều giải thích chi tiết cả đáp án đúng lẫn cả 3 đáp án sai.**
4. **Làm đề thi thử**: Gồm **2 đề chuẩn format mới (40 câu · 7 điểm)**, 3 đề thật (`HK1 2025–2026 251F`, `HK1 2021–2022 211`, `HK2 2020–2021`), 1 đề tổng hợp, và trình sinh đề ngẫu nhiên có đồng hồ đếm ngược.
5. **Ôn tập tự luận (3đ)**: 16 chủ đề tổng hợp toàn bộ đề tự luận 2019–2025 + bài tập Lab 01–04 trọng tâm (PHP/MySQL, JS Form, Fetch API, To-Do List DOM, Layout HTML5/CSS3, W3C errors, GET/POST, MVC, bảng trace code JS/PHP) kèm rubric chấm điểm, đáp án mẫu và lưu trạng thái *Đã nắm vững*.
6. **Câu sai & Đánh dấu**: Ôn lại câu đã sai (làm đúng lại sẽ tự rút khỏi danh sách sai), xem câu đã đánh dấu, xuất lịch sử điểm CSV. Tiến độ được lưu tự động tại `progress.json`.

## Thiết kế UI/UX

Áp dụng hệ thống thiết kế từ `ui-ux-pro-max-skill`: phong cách **Minimalism & Swiss Bento Grid**, bảng màu học thuật (`#1E3A5F` Navy / `#2563EB` Royal Blue / `#F8FAFC` Slate), phông chữ **Be Vietnam Pro** + **JetBrains Mono** (hỗ trợ đầy đủ dấu tiếng Việt), icon vector SVG đồng nhất, tương phản đạt chuẩn WCAG AA, hiển thị `:focus-visible` và tôn trọng `prefers-reduced-motion`.
