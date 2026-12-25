from __future__ import annotations

import random
from typing import Any

import streamlit as st

from storage import record_answer, toggle_bookmark
from styles import (
    format_radio_label,
    icon_svg,
    render_detailed_explanation,
    render_page_header,
    render_question_card,
)


def _filter_questions(
    questions: list[dict[str, Any]],
    chapter_id: str,
    source_filter: str,
    diff_filter: str,
    status_filter: str,
    progress: dict[str, Any],
) -> list[dict[str, Any]]:
    answers = progress["answers"]
    bookmarks = set(progress["bookmarks"])
    out = []
    for q in questions:
        if chapter_id != "all" and q["chapter"] != chapter_id:
            continue
        if source_filter == "Chỉ đề thật & tự luận cũ" and q["source"] != "past_exam":
            continue
        if source_filter == "Chỉ câu tự tạo theo form" and q["source"] != "generated":
            continue
        if diff_filter != "Tất cả" and q["difficulty"] != diff_filter:
            continue
        rec = answers.get(q["id"])
        if status_filter == "Chưa làm" and rec is not None:
            continue
        if status_filter == "Đã làm sai" and (rec is None or rec.get("is_correct")):
            continue
        if status_filter == "Đã đánh dấu" and q["id"] not in bookmarks:
            continue
        out.append(q)
    return out


def render(
    chapters: list[dict[str, Any]],
    chapters_map: dict[str, dict[str, Any]],
    questions: list[dict[str, Any]],
    progress: dict[str, Any],
) -> None:
    render_page_header(
        "target",
        "Luyện tập theo chương",
        "Chọn chương và bộ lọc để ôn luyện. Dù chọn đúng hay sai, hệ thống đều giải thích đầy đủ cả đáp án đúng lẫn 3 đáp án sai.",
    )

    ch_options = ["all"] + [c["id"] for c in chapters]
    ch_labels = {"all": f"Tất cả các chương ({len(questions)} câu)"}
    for c in chapters:
        cnt = sum(1 for q in questions if q["chapter"] == c["id"])
        ch_labels[c["id"]] = f"{c['code']} — {c['short_title']} ({cnt} câu)"

    default_ch = st.session_state.get("practice_chapter_id", "ch1")
    if default_ch not in ch_options:
        default_ch = "all"

    # Compact Filter Bar
    with st.container(border=True):
        f1, f2, f3, f4 = st.columns([1.6, 1.15, 0.9, 1.0])
        with f1:
            chapter_id = st.selectbox(
                "Chương ôn tập",
                options=ch_options,
                index=ch_options.index(default_ch),
                format_func=lambda cid: ch_labels[cid],
            )
            st.session_state["practice_chapter_id"] = chapter_id
        with f2:
            source_filter = st.selectbox(
                "Nguồn câu hỏi",
                ["Tất cả", "Chỉ đề thật & tự luận cũ", "Chỉ câu tự tạo theo form"],
            )
        with f3:
            diff_filter = st.selectbox(
                "Độ khó",
                ["Tất cả", "Cơ bản", "Trung bình", "Nâng cao"],
            )
        with f4:
            status_filter = st.selectbox(
                "Trạng thái",
                ["Tất cả", "Chưa làm", "Đã làm sai", "Đã đánh dấu"],
            )

        m1, m2, m3 = st.columns([1.6, 1.2, 1.0])
        with m1:
            view_mode = st.radio(
                "Chế độ hiển thị",
                ["Từng câu (Tập trung)", "Danh sách toàn bộ"],
                horizontal=True,
                label_visibility="collapsed",
            )
        filter_sig = (chapter_id, source_filter, diff_filter, status_filter)
        filtered = _filter_questions(questions, chapter_id, source_filter, diff_filter, status_filter, progress)
        if st.session_state.get("pr_sig") != filter_sig:
            st.session_state["pr_sig"] = filter_sig
            st.session_state["pr_idx"] = 0
            st.session_state["pr_order"] = [q["id"] for q in filtered]
            st.session_state["pr_checked"] = {}
        # Re-sync order with filtered pool (preserves shuffle when filter unchanged)
        valid_ids = {q["id"] for q in filtered}
        order = [qid for qid in st.session_state.get("pr_order", []) if qid in valid_ids]
        missing = [q["id"] for q in filtered if q["id"] not in set(order)]
        order.extend(missing)
        st.session_state["pr_order"] = order
        q_by_id = {q["id"]: q for q in filtered}
        ordered_qs = [q_by_id[qid] for qid in order]

        with m2:
            st.markdown(
                f'<div style="padding-top:0.5rem;font-size:0.88rem;color:var(--ltw-text-secondary);">'
                f'Hiển thị <strong style="color:var(--ltw-primary);">{len(ordered_qs)}</strong> câu hỏi phù hợp</div>',
                unsafe_allow_html=True,
            )
        with m3:
            if st.button("Trộn ngẫu nhiên", width="stretch", disabled=len(ordered_qs) < 2):
                ids_copy = [q["id"] for q in ordered_qs]
                random.shuffle(ids_copy)
                st.session_state["pr_order"] = ids_copy
                st.session_state["pr_idx"] = 0
                st.session_state["pr_checked"] = {}
                st.rerun()

    if not ordered_qs:
        st.info("Không có câu hỏi nào khớp bộ lọc hiện tại. Hai thử đổi trạng thái hoặc chọn 'Tất cả' nhé!")
        return

    checked_map: dict[str, str] = st.session_state.setdefault("pr_checked", {})
    bookmarks = set(progress["bookmarks"])

    if view_mode == "Từng câu (Tập trung)":
        idx = int(st.session_state.get("pr_idx", 0))
        if idx >= len(ordered_qs):
            idx = 0
            st.session_state["pr_idx"] = 0
        q = ordered_qs[idx]
        qid = q["id"]
        ch_meta = chapters_map[q["chapter"]]

        # Top progress strip
        pct = int(round(((idx + 1) / len(ordered_qs)) * 100))
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:0.83rem;color:var(--ltw-text-secondary);margin:0.75rem 0 0.2rem 0;">'
            f'  <span>Câu <strong style="color:var(--ltw-text);">{idx + 1}</strong> / {len(ordered_qs)}</span>'
            f'  <span>Đã kiểm tra trong phiên: <strong style="color:var(--ltw-primary);">{sum(1 for x in ordered_qs if x["id"] in checked_map)}/{len(ordered_qs)}</strong></span>'
            f"</div>"
            f'<div class="ltw-progress-track" style="margin-bottom:0.8rem;"><div class="ltw-progress-fill" style="width:{pct}%;"></div></div>',
            unsafe_allow_html=True,
        )

        render_question_card(
            q,
            chapter_label=f"{ch_meta['code']} · {ch_meta['short_title']}",
            number_label=f"Câu {idx + 1}/{len(ordered_qs)}",
            is_bookmarked=(qid in bookmarks),
        )

        opt_keys = ["A", "B", "C", "D"]
        prev_pick = checked_map.get(qid)
        radio_index = opt_keys.index(prev_pick) if prev_pick in opt_keys else None

        choice = st.radio(
            "Chọn một đáp án:",
            options=opt_keys,
            index=radio_index,
            format_func=lambda k: format_radio_label(k, q["options"][k]),
            key=f"pr_radio_{qid}_{idx}",
        )

        # Action row
        act1, act2, act3, act4 = st.columns([1.45, 1, 0.9, 1])
        with act1:
            if st.button("Kiểm tra đáp án", type="primary", width="stretch", key=f"pr_check_{qid}"):
                if choice is None:
                    st.warning("Hai hãy chọn một đáp án A, B, C hoặc D trước khi kiểm tra nhé.")
                else:
                    checked_map[qid] = choice
                    record_answer(progress, qid, choice, choice == q["correct"])
                    st.rerun()
        with act2:
            bm_label = "Bỏ đánh dấu" if qid in bookmarks else "Đánh dấu câu"
            if st.button(bm_label, width="stretch", key=f"pr_bm_{qid}"):
                toggle_bookmark(progress, qid)
                st.rerun()
        with act3:
            if st.button("← Trước", disabled=idx == 0, width="stretch", key="pr_prev"):
                st.session_state["pr_idx"] = idx - 1
                st.rerun()
        with act4:
            if st.button("Tiếp theo →", disabled=idx == len(ordered_qs) - 1, width="stretch", key="pr_next"):
                st.session_state["pr_idx"] = idx + 1
                st.rerun()

        # ALWAYS show detailed explanation for correct + all 3 wrong answers after checking
        if qid in checked_map:
            render_detailed_explanation(q, checked_map[qid])

        # Compact question jump strip
        with st.expander(f"Chuyển nhanh câu hỏi ({len(ordered_qs)} câu)", expanded=False):
            cols_per_row = 10
            for start in range(0, len(ordered_qs), cols_per_row):
                row_cols = st.columns(cols_per_row)
                for offset in range(cols_per_row):
                    qi = start + offset
                    if qi >= len(ordered_qs):
                        break
                    item = ordered_qs[qi]
                    mark = ""
                    if item["id"] in checked_map:
                        mark = " ✓" if checked_map[item["id"]] == item["correct"] else " ✗"
                    elif item["id"] in progress["answers"]:
                        mark = " •"
                    btn_type = "primary" if qi == idx else "secondary"
                    if row_cols[offset].button(f"{qi + 1}{mark}", key=f"pr_jump_{qi}", type=btn_type, width="stretch"):
                        st.session_state["pr_idx"] = qi
                        st.rerun()
    else:
        # List Mode
        for idx, q in enumerate(ordered_qs):
            qid = q["id"]
            ch_meta = chapters_map[q["chapter"]]
            render_question_card(
                q,
                chapter_label=f"{ch_meta['code']} · {ch_meta['short_title']}",
                number_label=f"Câu {idx + 1}",
                is_bookmarked=(qid in bookmarks),
            )
            opt_keys = ["A", "B", "C", "D"]
            prev_pick = checked_map.get(qid)
            choice = st.radio(
                f"Đáp án câu {idx + 1}",
                options=opt_keys,
                index=opt_keys.index(prev_pick) if prev_pick in opt_keys else None,
                format_func=lambda k, q=q: format_radio_label(k, q["options"][k]),
                key=f"pr_list_radio_{qid}",
                label_visibility="collapsed",
            )
            lc1, lc2, _ = st.columns([1.2, 1.0, 2.5])
            with lc1:
                if st.button("Kiểm tra", key=f"pr_list_check_{qid}", type="primary", width="stretch"):
                    if choice is None:
                        st.warning("Chọn đáp án trước khi kiểm tra nhé Hai.")
                    else:
                        checked_map[qid] = choice
                        record_answer(progress, qid, choice, choice == q["correct"])
                        st.rerun()
            with lc2:
                bm_lbl = "Bỏ đánh dấu" if qid in bookmarks else "Đánh dấu"
                if st.button(bm_lbl, key=f"pr_list_bm_{qid}", width="stretch"):
                    toggle_bookmark(progress, qid)
                    st.rerun()

            if qid in checked_map:
                render_detailed_explanation(q, checked_map[qid])

            st.markdown('<div class="ltw-divider"></div>', unsafe_allow_html=True)
