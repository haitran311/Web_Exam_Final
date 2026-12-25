from __future__ import annotations

import streamlit as st

from data import load_chapters, load_chapters_map, load_essays, load_exams, load_questions, load_questions_map
from storage import export_progress_bytes, import_progress_bytes, load_progress, set_theme
from styles import icon_svg, inject_css
from views import dashboard, essay, mock_exam, practice, review, theory

NAV_ITEMS = [
    "Tổng quan",
    "Tổng hợp lý thuyết",
    "Luyện tập theo chương",
    "Làm đề thi thử",
    "Ôn tập tự luận (3đ)",
    "Câu sai & Đánh dấu",
]


def _init_state() -> None:
    if "progress" not in st.session_state:
        st.session_state["progress"] = load_progress()
    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = NAV_ITEMS[0]
    if "pending_nav" in st.session_state and st.session_state["pending_nav"] is not None:
        target = st.session_state.pop("pending_nav")
        st.session_state["nav_page"] = target
        st.session_state["sidebar_nav_radio"] = target
    elif "sidebar_nav_radio" not in st.session_state:
        st.session_state["sidebar_nav_radio"] = st.session_state["nav_page"]


def main() -> None:
    st.set_page_config(
        page_title="Ôn Thi Cuối Kỳ — Lập Trình Web (CO3049)",
        page_icon="</>",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _init_state()
    progress = st.session_state["progress"]
    cur_theme = progress.get("theme", "light")
    inject_css(cur_theme)

    chapters = load_chapters()
    chapters_map = load_chapters_map()
    questions = load_questions()
    questions_map = load_questions_map()
    exams = load_exams()
    essays = load_essays()

    # Sidebar Navigation
    with st.sidebar:
        st.markdown(
            f'<div class="ltw-brand">'
            f'  <div class="ltw-brand-mark">{icon_svg("code", 20, "#FFFFFF")}</div>'
            f'  <div>'
            f'    <div class="ltw-brand-title">LTW Exam Studio</div>'
            f'    <div class="ltw-brand-sub">CO3049 · Ôn trắc nghiệm CK</div>'
            f"  </div>"
            f"</div>",
            unsafe_allow_html=True,
        )

        selected_page = st.radio(
            "Điều hướng",
            NAV_ITEMS,
            key="sidebar_nav_radio",
            label_visibility="collapsed",
        )
        st.session_state["nav_page"] = selected_page

        # Light / Dark theme toggle (persisted in progress.json)
        theme_icon = "moon" if cur_theme == "dark" else "sun"
        st.markdown(
            f'<div class="ltw-theme-label">{icon_svg(theme_icon, 14, "currentColor")} Giao diện</div>',
            unsafe_allow_html=True,
        )
        t_col1, t_col2 = st.columns(2)
        with t_col1:
            if st.button(
                "Sáng",
                key="theme_btn_light",
                type="primary" if cur_theme == "light" else "secondary",
                width="stretch",
            ):
                if cur_theme != "light":
                    set_theme(progress, "light")
                    st.rerun()
        with t_col2:
            if st.button(
                "Tối",
                key="theme_btn_dark",
                type="primary" if cur_theme == "dark" else "secondary",
                width="stretch",
            ):
                if cur_theme != "dark":
                    set_theme(progress, "dark")
                    st.rerun()

        # Live sidebar progress snapshot
        answered = progress["answers"]
        total_q = len(questions)
        done_q = sum(1 for qid in answered if qid in questions_map)
        wrong_q = sum(1 for qid, rec in answered.items() if qid in questions_map and not rec.get("is_correct"))
        bm_q = sum(1 for qid in progress["bookmarks"] if qid in questions_map)
        es_done = sum(1 for eid in progress.get("essay_done", []) if any(e["id"] == eid for e in essays))
        pct = int(round((done_q / total_q) * 100)) if total_q else 0

        st.markdown(
            f'<div class="ltw-card" style="margin-top:0.95rem;padding:0.9rem 1rem;">'
            f'  <div style="display:flex;justify-content:space-between;font-size:0.8rem;font-weight:700;color:var(--ltw-primary);">'
            f"    <span>Tiến độ trắc nghiệm</span>"
            f'    <span style="font-family:var(--ltw-mono);">{done_q}/{total_q}</span>'
            f"  </div>"
            f'  <div class="ltw-progress-track"><div class="ltw-progress-fill" style="width:{pct}%;"></div></div>'
            f'  <div style="display:flex;justify-content:space-between;font-size:0.76rem;color:var(--ltw-text-secondary);margin-top:0.4rem;">'
            f"    <span>Sai: <strong style='color:var(--ltw-error);'>{wrong_q}</strong></span>"
            f"    <span>Đánh dấu: <strong style='color:var(--ltw-warn);'>{bm_q}</strong></span>"
            f"  </div>"
            f'  <div style="font-size:0.76rem;color:var(--ltw-text-secondary);margin-top:0.35rem;padding-top:0.35rem;border-top:1px solid var(--ltw-border);">'
            f"    Tự luận: <strong style='color:var(--ltw-primary);font-family:var(--ltw-mono);'>{es_done}/{len(essays)}</strong> chủ đề"
            f"  </div>"
            f"</div>",
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div style="font-size:0.75rem;color:var(--ltw-text-muted);line-height:1.45;margin-top:0.5rem;padding:0 0.2rem;">'
            "Nguồn: 14 slide + 4 lab + 10 file đề/đáp án CO3049 (2019–2025). Tiến độ tự lưu vào <code>progress.json</code>."
            "</div>",
            unsafe_allow_html=True,
        )

        with st.expander("Sao lưu / Khôi phục tiến độ"):
            st.download_button(
                "Tải file progress.json",
                data=export_progress_bytes(progress),
                file_name="progress.json",
                mime="application/json",
                width="stretch",
            )
            uploaded = st.file_uploader(
                "Khôi phục từ progress.json",
                type=["json"],
                key="sidebar_progress_upload",
                label_visibility="collapsed",
            )
            if uploaded is not None:
                if st.button("Áp dụng file đã chọn", key="sidebar_progress_restore", width="stretch"):
                    try:
                        restored = import_progress_bytes(uploaded.getvalue())
                        st.session_state["progress"] = restored
                        st.success("Đã khôi phục tiến độ!")
                        st.rerun()
                    except Exception:
                        st.error("File progress.json không hợp lệ.")

    page = st.session_state["nav_page"]
    if page == "Tổng quan":
        dashboard.render(chapters, questions, exams, essays, progress)
    elif page == "Tổng hợp lý thuyết":
        theory.render(chapters, questions)
    elif page == "Luyện tập theo chương":
        practice.render(chapters, chapters_map, questions, progress)
    elif page == "Làm đề thi thử":
        mock_exam.render(chapters, chapters_map, questions, questions_map, exams, progress)
    elif page == "Ôn tập tự luận (3đ)":
        essay.render(essays, progress)
    elif page == "Câu sai & Đánh dấu":
        review.render(chapters_map, questions_map, progress)


if __name__ == "__main__":
    main()
