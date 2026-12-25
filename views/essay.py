from __future__ import annotations

import html
from typing import Any

import streamlit as st

from storage import toggle_essay_done
from styles import icon_svg, render_page_header, rich_html


def render(essays: list[dict[str, Any]], progress: dict[str, Any]) -> None:
    render_page_header(
        "code",
        "Ôn tập tự luận viết code (3 điểm)",
        "Tổng hợp toàn bộ dạng đề tự luận 2019–2025 và các bài Lab 01–04 trọng tâm kèm khung chấm điểm, đáp án mẫu chi tiết và lỗi dễ mất điểm trên giấy.",
    )

    done_ids = set(progress.get("essay_done", []))
    total = len(essays)
    done_cnt = sum(1 for e in essays if e["id"] in done_ids)
    pct = int(round((done_cnt / total) * 100)) if total else 0

    # Top progress strip + exam strategy tip
    st.markdown(
        f'<div class="ltw-card" style="padding:1rem 1.2rem;">'
        f'  <div style="display:flex;justify-content:space-between;align-items:center;gap:0.75rem;flex-wrap:wrap;">'
        f'    <div style="font-size:0.9rem;font-weight:700;color:var(--ltw-primary);">'
        f'      {icon_svg("check-circle", 16, "currentColor")} Tiến độ ôn tự luận: '
        f'      <span style="font-family:var(--ltw-mono);">{done_cnt}/{total}</span> chủ đề ({pct}%)'
        f"    </div>"
        f'    <span class="ltw-badge ltw-badge-amber">90 phút · Đóng sách · Viết code trên giấy</span>'
        f"  </div>"
        f'  <div class="ltw-progress-track"><div class="ltw-progress-fill good" style="width:{pct}%;"></div></div>'
        f'  <div style="font-size:0.82rem;color:var(--ltw-text-secondary);">'
        f"    Mẹo phân bổ thời gian: làm 40 câu trắc nghiệm (7đ) trong <strong>50–55 phút</strong>, dành trọn <strong>35–40 phút</strong> viết & dò lỗi phần tự luận (3đ)."
        f"  </div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    categories = ["Tất cả"] + list(dict.fromkeys(e["category"] for e in essays))
    f1, f2, f3 = st.columns([1.4, 1.0, 1.1])
    with f1:
        cat = st.selectbox("Nhóm dạng bài", categories)
    with f2:
        status_f = st.selectbox("Trạng thái ôn", ["Tất cả", "Chưa nắm vững", "Đã nắm vững"])
    with f3:
        show_all = st.checkbox("Mở sẵn đáp án tất cả", value=False)

    filtered = [
        e for e in essays
        if (cat == "Tất cả" or e["category"] == cat)
        and (
            status_f == "Tất cả"
            or (status_f == "Chưa nắm vững" and e["id"] not in done_ids)
            or (status_f == "Đã nắm vững" and e["id"] in done_ids)
        )
    ]

    if not filtered:
        st.info("Không có mục tự luận nào khớp bộ lọc hiện tại.")
        return

    for idx, e in enumerate(filtered):
        eid = e["id"]
        is_done = eid in done_ids
        prio = e.get("priority", "Cao")
        prio_cls = "ltw-badge-red" if "Cực" in prio else ("ltw-badge-amber" if "Cao" in prio else "ltw-badge-slate")
        done_badge = (
            f'<span class="ltw-badge ltw-badge-green">{icon_svg("check-circle", 12, "currentColor")} Đã nắm vững</span>'
            if is_done
            else ""
        )

        st.markdown(
            f'<div class="ltw-q-card" style="border-left:4px solid {"var(--ltw-success-bar)" if is_done else "var(--ltw-primary-solid)"};">'
            f'  <div class="ltw-badges">'
            f'    <span class="ltw-badge ltw-badge-slate">Bài {idx + 1}</span>'
            f'    <span class="ltw-badge ltw-badge-navy">{html.escape(e["category"])}</span>'
            f'    <span class="ltw-badge {prio_cls}">Ưu tiên: {html.escape(prio)}</span>'
            f'    <span class="ltw-badge ltw-badge-blue">{html.escape(e.get("points", ""))}</span>'
            f'    <span class="ltw-badge ltw-badge-slate">{html.escape(e["source_ref"])}</span>'
            f"    {done_badge}"
            f"  </div>"
            f'  <h3 style="font-size:1.1rem;font-weight:800;color:var(--ltw-text);margin:0.15rem 0 0.45rem 0;">{html.escape(e["title"])}</h3>'
            f'  <div style="font-size:0.94rem;line-height:1.6;color:var(--ltw-text-secondary);">{rich_html(e["prompt"])}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )

        if e.get("code"):
            st.code(e["code"], language=e.get("code_lang") or None)

        with st.expander("Xem khung chấm điểm, đáp án mẫu & giải thích chi tiết", expanded=show_all):
            if e.get("rubric"):
                r_lis = "".join(f"<li>{rich_html(r)}</li>" for r in e["rubric"])
                st.markdown(
                    f'<div class="ltw-card" style="background:var(--ltw-surface-alt);padding:0.85rem 1.05rem;">'
                    f'  <div style="font-size:0.8rem;font-weight:700;text-transform:uppercase;letter-spacing:0.04em;color:var(--ltw-primary);margin-bottom:0.35rem;">'
                    f"    Khung chấm điểm tham khảo (Rubric)"
                    f"  </div>"
                    f'  <ul class="ltw-ul" style="margin:0;">{r_lis}</ul>'
                    f"</div>",
                    unsafe_allow_html=True,
                )

            st.markdown(
                '<div class="ltw-expl-section-title" style="margin-top:0.5rem;">Đáp án mẫu (viết sạch, an toàn trên giấy thi)</div>',
                unsafe_allow_html=True,
            )
            st.code(e["answer_code"], language=e.get("code_lang") or None)

            st.markdown(
                f'<div class="ltw-expl-item is-correct" style="margin-top:0.65rem;">'
                f'  <div class="ltw-expl-head" style="color:var(--ltw-success);">'
                f'    {icon_svg("lightbulb", 15, "currentColor")} Giải thích chi tiết từng bước'
                f"  </div>"
                f'  <div>{rich_html(e["explanation"])}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )

            if e.get("traps"):
                t_lis = "".join(f"<li style='margin-bottom:0.25rem;'>{rich_html(t)}</li>" for t in e["traps"])
                st.markdown(
                    f'<div class="ltw-tip-box" style="flex-direction:column;gap:0.25rem;">'
                    f'  <div style="display:flex;align-items:center;gap:0.4rem;font-weight:800;font-size:0.88rem;">'
                    f'    {icon_svg("alert", 16, "currentColor")} Lỗi hay mất điểm khi viết code trên giấy'
                    f"  </div>"
                    f'  <ul style="margin:0;padding-left:1.15rem;font-size:0.89rem;line-height:1.55;">{t_lis}</ul>'
                    f"</div>",
                    unsafe_allow_html=True,
                )

        c_btn, _ = st.columns([1.3, 2.5])
        with c_btn:
            lbl = "Bỏ đánh dấu đã nắm vững" if is_done else "Đánh dấu đã nắm vững bài này"
            if st.button(lbl, key=f"es_done_{eid}", type="secondary" if is_done else "primary", width="stretch"):
                toggle_essay_done(progress, eid)
                st.rerun()

        st.markdown('<div class="ltw-divider"></div>', unsafe_allow_html=True)
