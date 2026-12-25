from __future__ import annotations

import html
from typing import Any

import streamlit as st

from styles import icon_svg, render_page_header, render_theory_table, rich_html


def _chapter_matches(ch: dict[str, Any], keyword: str) -> bool:
    kw = keyword.lower().strip()
    if not kw:
        return True
    haystack = [ch["title"], ch["summary"], ch["source_slide"]]
    for sec in ch.get("sections", []):
        haystack.append(sec.get("heading", ""))
        haystack.extend(sec.get("bullets", []))
        haystack.append(sec.get("code", ""))
        tbl = sec.get("table")
        if tbl:
            haystack.extend(tbl.get("headers", []))
            for r in tbl.get("rows", []):
                haystack.extend(r)
    haystack.extend(ch.get("traps", []))
    haystack.extend(ch.get("essay_hints", []))
    return any(kw in str(part).lower() for part in haystack)


def render(chapters: list[dict[str, Any]], questions: list[dict[str, Any]]) -> None:
    render_page_header(
        "book",
        "Tổng hợp lý thuyết",
        "Cô đọng trọng tâm từ 14 file Slide môn học kèm bảng so sánh nhanh, ví dụ code và các bẫy hay gặp trong đề thi.",
    )

    q_counts: dict[str, int] = {}
    for q in questions:
        q_counts[q["chapter"]] = q_counts.get(q["chapter"], 0) + 1

    # Search & Chapter selector bar
    c_sel, c_search = st.columns([1.35, 1])
    with c_search:
        keyword = st.text_input(
            "Tìm nhanh khái niệm trong toàn bộ slide",
            placeholder="Ví dụ: session_destroy, rem, enctype, 301, XSS, .htaccess...",
        )

    matched_chapters = [ch for ch in chapters if _chapter_matches(ch, keyword)]
    if not matched_chapters:
        st.info(f"Không tìm thấy nội dung khớp từ khóa `{keyword}`. Hai thử từ khóa ngắn hơn nhé.")
        return

    ids = [ch["id"] for ch in matched_chapters]
    labels = {ch["id"]: f"{ch['code']} — {ch['title']} ({q_counts.get(ch['id'], 0)} câu)" for ch in matched_chapters}

    default_id = st.session_state.get("theory_chapter_id", ids[0])
    if default_id not in ids:
        default_id = ids[0]

    with c_sel:
        selected_id = st.selectbox(
            "Chọn chương",
            options=ids,
            index=ids.index(default_id),
            format_func=lambda cid: labels[cid],
        )
    st.session_state["theory_chapter_id"] = selected_id
    ch = next(c for c in matched_chapters if c["id"] == selected_id)

    if keyword.strip():
        st.caption(f"Tìm thấy **{len(matched_chapters)}** chương chứa từ khóa `{keyword}`.")

    # Chapter Summary Hero Card
    w_cls = "ltw-badge-red" if ch["weight"] == "Rất cao" else ("ltw-badge-amber" if "Cao" in ch["weight"] else "ltw-badge-slate")
    st.markdown(
        f'<div class="ltw-card" style="border-left:4px solid var(--ltw-primary-solid);">'
        f'  <div class="ltw-badges">'
        f'    <span class="ltw-badge ltw-badge-navy">{html.escape(ch["code"])}</span>'
        f'    <span class="ltw-badge {w_cls}">Tần suất thi: {html.escape(ch["weight"])}</span>'
        f'    <span class="ltw-badge ltw-badge-slate">{html.escape(ch["source_slide"])}</span>'
        f'    <span class="ltw-badge ltw-badge-blue">{q_counts.get(ch["id"], 0)} câu trắc nghiệm</span>'
        f"  </div>"
        f'  <h2 style="font-size:1.3rem;font-weight:800;color:var(--ltw-text);margin:0.15rem 0 0.45rem 0;display:flex;align-items:center;gap:0.45rem;">'
        f'    {icon_svg(ch["icon"], 20, "var(--ltw-primary)")} <span>{html.escape(ch["title"])}</span>'
        f"  </h2>"
        f'  <p style="margin:0;color:var(--ltw-text-secondary);font-size:0.95rem;line-height:1.6;">{rich_html(ch["summary"])}</p>'
        f"</div>",
        unsafe_allow_html=True,
    )

    # Theory Sections
    for sec in ch.get("sections", []):
        bullets_html = ""
        if sec.get("bullets"):
            lis = "".join(f"<li>{rich_html(b)}</li>" for b in sec["bullets"])
            bullets_html = f'<ul class="ltw-ul">{lis}</ul>'
        st.markdown(
            f'<div class="ltw-card">'
            f'  <h3 style="font-size:1.05rem;font-weight:700;color:var(--ltw-primary);margin:0 0 0.45rem 0;">'
            f'    {html.escape(sec["heading"])}'
            f"  </h3>"
            f"  {bullets_html}"
            f"</div>",
            unsafe_allow_html=True,
        )
        if sec.get("table"):
            render_theory_table(sec["table"]["headers"], sec["table"]["rows"])
        if sec.get("code"):
            st.code(sec["code"], language=sec.get("code_lang") or None)

    # Exam Traps Card
    if ch.get("traps"):
        trap_items = "".join(f'<li style="margin-bottom:0.32rem;">{rich_html(t)}</li>' for t in ch["traps"])
        st.markdown(
            f'<div class="ltw-tip-box" style="flex-direction:column;gap:0.35rem;padding:1rem 1.2rem;">'
            f'  <div style="display:flex;align-items:center;gap:0.45rem;font-weight:800;font-size:0.92rem;">'
            f'    {icon_svg("alert", 17, "currentColor")} Bẫy đề thi hay gặp ({html.escape(ch["code"])})'
            f"  </div>"
            f'  <ul style="margin:0;padding-left:1.2rem;font-size:0.91rem;line-height:1.58;">{trap_items}</ul>'
            f"</div>",
            unsafe_allow_html=True,
        )

    # Essay hints note (secondary, collapsible since user focuses on MCQ first)
    if ch.get("essay_hints"):
        with st.expander("Gợi ý dạng câu tự luận cũ của chương này (để ôn sau phần trắc nghiệm)"):
            for h in ch["essay_hints"]:
                st.markdown(f"- {h}")

    st.markdown('<div style="height:0.6rem;"></div>', unsafe_allow_html=True)

    # Prev / Practice CTA / Next
    all_ids = [c["id"] for c in chapters]
    cur_idx = all_ids.index(selected_id)
    b1, b2, b3 = st.columns([1, 1.5, 1])
    with b1:
        if st.button("← Chương trước", disabled=cur_idx == 0, width="stretch"):
            st.session_state["theory_chapter_id"] = all_ids[cur_idx - 1]
            st.rerun()
    with b2:
        if st.button(f"Luyện trắc nghiệm {ch['code']} ({q_counts.get(selected_id, 0)} câu) →", type="primary", width="stretch"):
            st.session_state["practice_chapter_id"] = selected_id
            st.session_state["pending_nav"] = "Luyện tập theo chương"
            st.rerun()
    with b3:
        if st.button("Chương tiếp →", disabled=cur_idx == len(all_ids) - 1, width="stretch"):
            st.session_state["theory_chapter_id"] = all_ids[cur_idx + 1]
            st.rerun()
