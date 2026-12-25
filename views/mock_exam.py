from __future__ import annotations

import html
import random
import time
from typing import Any

import pandas as pd
import streamlit as st

from storage import record_answer, record_exam_attempt
from styles import (
    format_radio_label,
    icon_svg,
    render_detailed_explanation,
    render_page_header,
    render_question_card,
)


def _render_countdown_timer(end_epoch_ms: int, total_q: int, answered_cnt: int, theme: str = "light") -> None:
    """Zero-flicker client-side countdown clock (no Streamlit reruns needed)."""
    is_dark = theme == "dark"
    bar_bg = "#111827" if is_dark else "#FFFFFF"
    bar_bd = "#334155" if is_dark else "#E2E8F0"
    txt_main = "#F8FAFC" if is_dark else "#0F172A"
    txt_sub = "#CBD5E1" if is_dark else "#475569"
    txt_strong = "#93C5FD" if is_dark else "#1E3A5F"
    tm_bg, tm_fg, tm_bd = ("#172554", "#93C5FD", "#1E40AF") if is_dark else ("#EFF6FF", "#1E3A5F", "#BFDBFE")
    warn_bg, warn_fg, warn_bd = ("#422006", "#FCD34D", "#92400E") if is_dark else ("#FFFBEB", "#92400E", "#FCD34D")
    done_bg, done_fg, done_bd = ("#450A0A", "#FCA5A5", "#991B1B") if is_dark else ("#FEF2F2", "#B91C1C", "#FCA5A5")
    st.iframe(
        f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="utf-8" />
        <style>
          body {{
            margin: 0;
            font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background: transparent;
          }}
          .bar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            background: {bar_bg};
            border: 1px solid {bar_bd};
            border-radius: 12px;
            padding: 10px 16px;
            color: {txt_main};
          }}
          .left {{ font-size: 13px; color: {txt_sub}; font-weight: 500; }}
          .left strong {{ color: {txt_strong}; }}
          .timer {{
            font-family: 'JetBrains Mono', Consolas, monospace;
            font-size: 18px;
            font-weight: 700;
            padding: 4px 12px;
            border-radius: 8px;
            background: {tm_bg};
            color: {tm_fg};
            border: 1px solid {tm_bd};
          }}
          .timer.warn {{ background: {warn_bg}; color: {warn_fg}; border-color: {warn_bd}; }}
          .timer.done {{ background: {done_bg}; color: {done_fg}; border-color: {done_bd}; }}
        </style>
        </head>
        <body>
          <div class="bar">
            <div class="left">Đã trả lời: <strong>{answered_cnt}/{total_q}</strong> câu · Thời gian đếm ngược không làm gián đoạn chọn đáp án</div>
            <div id="clock" class="timer">--:--</div>
          </div>
          <script>
            const endMs = {end_epoch_ms};
            const el = document.getElementById('clock');
            function tick() {{
              const remain = Math.max(0, Math.floor((endMs - Date.now()) / 1000));
              const mm = String(Math.floor(remain / 60)).padStart(2, '0');
              const ss = String(remain % 60).padStart(2, '0');
              if (remain === 0) {{
                el.textContent = "Hết giờ (00:00)";
                el.className = "timer done";
              }} else if (remain <= 300) {{
                el.textContent = mm + ":" + ss;
                el.className = "timer warn";
              }} else {{
                el.textContent = mm + ":" + ss;
                el.className = "timer";
              }}
            }}
            tick();
            setInterval(tick, 1000);
          </script>
        </body>
        </html>
        """,
        height=64,
    )


def _start_exam(
    exam_id: str,
    title: str,
    question_ids: list[str],
    duration_min: int,
    official_points: float | None = None,
) -> None:
    st.session_state["active_exam"] = {
        "exam_id": exam_id,
        "title": title,
        "question_ids": question_ids,
        "duration_min": duration_min,
        "official_points": official_points,
        "start_ts": time.time(),
        "end_epoch_ms": int((time.time() + duration_min * 60) * 1000),
        "idx": 0,
        "answers": {},      # qid -> "A"|"B"|"C"|"D"
        "flagged": [],      # list[str]
        "submitted": False,
        "confirm_submit": False,
        "result_entry": None,
    }


def _submit_exam(
    session: dict[str, Any],
    questions_map: dict[str, dict[str, Any]],
    progress: dict[str, Any],
) -> None:
    qids = session["question_ids"]
    user_answers = session["answers"]
    correct_cnt = 0
    chapter_stats: dict[str, dict[str, int]] = {}
    for qid in qids:
        q = questions_map[qid]
        cid = q["chapter"]
        chapter_stats.setdefault(cid, {"correct": 0, "total": 0})
        chapter_stats[cid]["total"] += 1
        pick = user_answers.get(qid)
        is_ok = pick == q["correct"]
        if is_ok:
            correct_cnt += 1
            chapter_stats[cid]["correct"] += 1
        if pick in ("A", "B", "C", "D"):
            record_answer(progress, qid, pick, is_ok)

    duration_sec = int(time.time() - session["start_ts"])
    entry = record_exam_attempt(
        progress=progress,
        exam_id=session["exam_id"],
        title=session["title"],
        correct=correct_cnt,
        total=len(qids),
        duration_sec=duration_sec,
        chapter_stats=chapter_stats,
    )
    session["submitted"] = True
    session["result_entry"] = entry
    session["confirm_submit"] = False


def render(
    chapters: list[dict[str, Any]],
    chapters_map: dict[str, dict[str, Any]],
    questions: list[dict[str, Any]],
    questions_map: dict[str, dict[str, Any]],
    exams: list[dict[str, Any]],
    progress: dict[str, Any],
) -> None:
    # Support quick jump from Dashboard
    autostart_id = st.session_state.pop("autostart_exam_id", None)
    if autostart_id:
        target = next((e for e in exams if e["id"] == autostart_id), None)
        if target:
            _start_exam(
                target["id"],
                target["title"],
                list(target["question_ids"]),
                target["duration_min"],
                target.get("official_points"),
            )

    session = st.session_state.get("active_exam")

    # ── STATE 1: LOBBY ────────────────────────────────────────────────────────
    if session is None:
        render_page_header(
            "file-text",
            "Làm đề thi thử",
            "Có sẵn 2 đề chuẩn format mới (40 câu = 7 điểm), 3 đề thật CO3049 (251F, 211, HK2 2020–2021), 1 đề tổng hợp và trình sinh đề ngẫu nhiên có bấm giờ.",
        )

        history = progress.get("exam_history", [])
        best_by_exam: dict[str, float] = {}
        count_by_exam: dict[str, int] = {}
        for h in history:
            eid = h["exam_id"]
            count_by_exam[eid] = count_by_exam.get(eid, 0) + 1
            best_by_exam[eid] = max(best_by_exam.get(eid, 0.0), float(h["score_10"]))

        for i in range(0, len(exams), 2):
            cols = st.columns(2)
            for j in range(2):
                if i + j >= len(exams):
                    break
                ex = exams[i + j]
                tag = ex.get("tag", "Đề thi")
                tag_cls = (
                    "ltw-badge-green"
                    if "gần nhất" in tag
                    else ("ltw-badge-navy" if "Đề thật" in tag else ("ltw-badge-red" if "Nâng cao" in tag else "ltw-badge-blue"))
                )
                eid = ex["id"]
                hist_note = (
                    f"Cao nhất: {best_by_exam[eid]:.2f}/10 ({count_by_exam[eid]} lần)"
                    if eid in best_by_exam
                    else "Chưa làm lần nào"
                )
                with cols[j]:
                    st.markdown(
                        f'<div class="ltw-card" style="height:100%;display:flex;flex-direction:column;justify-content:space-between;">'
                        f'  <div class="ltw-badges">'
                        f'    <span class="ltw-badge {tag_cls}">{html.escape(tag)}</span>'
                        f'    <span class="ltw-badge ltw-badge-slate">{len(ex["question_ids"])} câu</span>'
                        f'    <span class="ltw-badge ltw-badge-slate">{icon_svg("clock", 12, "currentColor")} {ex["duration_min"]} phút</span>'
                        f"  </div>"
                        f'  <div style="font-size:1.06rem;font-weight:800;color:var(--ltw-text);margin-bottom:0.35rem;line-height:1.35;">{html.escape(ex["title"])}</div>'
                        f'  <div style="font-size:0.88rem;color:var(--ltw-text-secondary);line-height:1.5;margin-bottom:0.55rem;">{html.escape(ex["description"])}</div>'
                        f'  <div style="font-size:0.8rem;font-weight:600;color:var(--ltw-primary);">{html.escape(hist_note)}</div>'
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    if st.button(f"Bắt đầu làm đề ({len(ex['question_ids'])} câu)", key=f"start_{eid}", type="primary", width="stretch"):
                        _start_exam(
                            eid,
                            ex["title"],
                            list(ex["question_ids"]),
                            ex["duration_min"],
                            ex.get("official_points"),
                        )
                        st.rerun()
                    st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)

        # Custom Random Exam Builder
        with st.expander("Tạo đề ngẫu nhiên tùy chỉnh (theo chương, độ khó, số câu)", expanded=False):
            c1, c2, c3 = st.columns(3)
            with c1:
                num_q = st.select_slider("Số lượng câu hỏi", options=[10, 15, 20, 30, 40, 50], value=40)
            with c2:
                src_opt = st.selectbox("Nguồn câu", ["Tất cả", "Chỉ đề thật", "Chỉ tự tạo"], key="cust_src")
            with c3:
                dur_min = st.number_input("Thời gian (phút)", min_value=5, max_value=120, value=60, step=5)

            selected_chs = st.multiselect(
                "Chọn chương (để trống = lấy tất cả 12 chương)",
                options=[c["id"] for c in chapters],
                format_func=lambda cid: f"{chapters_map[cid]['code']} — {chapters_map[cid]['short_title']}",
            )
            pool = [
                q for q in questions
                if (not selected_chs or q["chapter"] in selected_chs)
                and (src_opt == "Tất cả" or (src_opt == "Chỉ đề thật" and q["source"] == "past_exam") or (src_opt == "Chỉ tự tạo" and q["source"] == "generated"))
            ]
            st.caption(f"Kho câu phù hợp hiện có: **{len(pool)}** câu.")
            if st.button("Sinh đề ngẫu nhiên & Bắt đầu ngay", type="primary", disabled=len(pool) == 0):
                picked = random.sample(pool, min(num_q, len(pool)))
                _start_exam(
                    f"custom_{int(time.time())}",
                    f"Đề ngẫu nhiên ({len(picked)} câu · {src_opt})",
                    [q["id"] for q in picked],
                    int(dur_min),
                )
                st.rerun()
        return

    # ── STATE 2: ACTIVE EXAM ──────────────────────────────────────────────────
    if not session["submitted"]:
        qids: list[str] = session["question_ids"]
        idx = int(session["idx"])
        cur_qid = qids[idx]
        cur_q = questions_map[cur_qid]
        ch_meta = chapters_map[cur_q["chapter"]]
        user_answers: dict[str, str] = session["answers"]
        flagged: list[str] = session["flagged"]

        # Header + live JS countdown timer
        st.markdown(
            f'<h1 style="font-size:1.3rem;font-weight:800;color:var(--ltw-primary);margin:0 0 0.45rem 0;display:flex;align-items:center;gap:0.5rem;">'
            f'{icon_svg("file-text", 20, "currentColor")} {html.escape(session["title"])}</h1>',
            unsafe_allow_html=True,
        )
        _render_countdown_timer(
            session["end_epoch_ms"], len(qids), len(user_answers), theme=progress.get("theme", "light")
        )

        col_main, col_nav = st.columns([2.35, 1])
        with col_main:
            render_question_card(
                cur_q,
                chapter_label=f"{ch_meta['code']} · {ch_meta['short_title']}",
                number_label=f"Câu {idx + 1}/{len(qids)}",
                is_bookmarked=(cur_qid in flagged),
            )
            opt_keys = ["A", "B", "C", "D"]
            prev_pick = user_answers.get(cur_qid)
            choice = st.radio(
                "Chọn đáp án của Hai:",
                options=opt_keys,
                index=opt_keys.index(prev_pick) if prev_pick in opt_keys else None,
                format_func=lambda k: format_radio_label(k, cur_q["options"][k]),
                key=f"ex_radio_{session['exam_id']}_{cur_qid}",
            )
            if choice is not None and choice != prev_pick:
                user_answers[cur_qid] = choice
                st.rerun()

            b1, b2, b3, b4 = st.columns([1, 1.15, 1, 1.15])
            with b1:
                if st.button("← Câu trước", disabled=idx == 0, width="stretch"):
                    session["idx"] = idx - 1
                    st.rerun()
            with b2:
                flag_lbl = "Bỏ cờ xem lại" if cur_qid in flagged else "Gắn cờ xem lại"
                if st.button(flag_lbl, width="stretch"):
                    if cur_qid in flagged:
                        flagged.remove(cur_qid)
                    else:
                        flagged.append(cur_qid)
                    st.rerun()
            with b3:
                if st.button("Câu tiếp →", disabled=idx == len(qids) - 1, width="stretch"):
                    session["idx"] = idx + 1
                    st.rerun()
            with b4:
                if st.button("Xóa lựa chọn", disabled=cur_qid not in user_answers, width="stretch"):
                    user_answers.pop(cur_qid, None)
                    st.rerun()

        with col_nav:
            with st.container(border=True):
                st.markdown(
                    f'<div style="font-size:0.86rem;font-weight:700;color:var(--ltw-primary);margin-bottom:0.45rem;">'
                    f'Bảng câu hỏi ({len(user_answers)}/{len(qids)})</div>',
                    unsafe_allow_html=True,
                )
                cols_per_row = 5
                for start in range(0, len(qids), cols_per_row):
                    row_cols = st.columns(cols_per_row)
                    for off in range(cols_per_row):
                        qi = start + off
                        if qi >= len(qids):
                            break
                        item_id = qids[qi]
                        lbl = str(qi + 1)
                        if item_id in flagged:
                            lbl += "*"
                        elif item_id in user_answers:
                            lbl += "✓"
                        btype = "primary" if qi == idx else "secondary"
                        if row_cols[off].button(lbl, key=f"ex_nav_{qi}", type=btype, width="stretch"):
                            session["idx"] = qi
                            st.rerun()

                st.caption("Ký hiệu: `✓` đã chọn · `*` gắn cờ xem lại")
                st.markdown('<div style="height:0.35rem;"></div>', unsafe_allow_html=True)

                if not session.get("confirm_submit"):
                    if st.button("Nộp bài & Chấm điểm", type="primary", width="stretch"):
                        if len(user_answers) < len(qids):
                            session["confirm_submit"] = True
                            st.rerun()
                        else:
                            _submit_exam(session, questions_map, progress)
                            st.rerun()
                else:
                    unanswered = len(qids) - len(user_answers)
                    st.warning(f"Còn **{unanswered}** câu chưa chọn đáp án. Hai chắc chắn muốn nộp?")
                    sc1, sc2 = st.columns(2)
                    with sc1:
                        if st.button("Xác nhận nộp", type="primary", width="stretch"):
                            _submit_exam(session, questions_map, progress)
                            st.rerun()
                    with sc2:
                        if st.button("Làm tiếp", width="stretch"):
                            session["confirm_submit"] = False
                            st.rerun()

                if st.button("Thoát về danh sách đề", width="stretch"):
                    st.session_state["active_exam"] = None
                    st.rerun()
        return

    # ── STATE 3: RESULTS & FULL EXPLANATIONS ──────────────────────────────────
    entry = session["result_entry"]
    score_10 = entry["score_10"]
    correct = entry["correct"]
    total = entry["total"]
    dur = entry["duration_sec"]
    acc = round((correct / total) * 100) if total else 0
    badge_text = "Xuất sắc!" if score_10 >= 8.5 else ("Khá tốt!" if score_10 >= 6.5 else "Cần ôn thêm")
    bg_grad = (
        "linear-gradient(135deg,#047857 0%,#059669 100%)"
        if score_10 >= 8.0
        else ("linear-gradient(135deg,#1E3A5F 0%,#2563EB 100%)" if score_10 >= 5.0 else "linear-gradient(135deg,#991B1B 0%,#DC2626 100%)")
    )

    off_pts = session.get("official_points")
    score_headline = (
        f"{round((correct / total) * off_pts, 2):.2f} / {off_pts:.0f} điểm (≈ {score_10:.2f}/10)"
        if off_pts and total
        else f"{score_10:.2f} / 10 điểm"
    )
    st.markdown(
        f'<div class="ltw-hero" style="background:{bg_grad};">'
        f'  <div class="ltw-hero-eyebrow">{icon_svg("award", 13, "#FFFFFF")} Kết quả bài thi · {html.escape(badge_text)}</div>'
        f'  <h1>{html.escape(score_headline)}</h1>'
        f'  <p>{html.escape(session["title"])} · Đúng <strong>{correct}/{total}</strong> câu ({acc}%) · '
        f'Thời gian làm: <strong>{dur // 60} phút {dur % 60:02d} giây</strong>.</p>'
        f"</div>",
        unsafe_allow_html=True,
    )

    rc1, rc2, _ = st.columns([1.2, 1.2, 2.0])
    with rc1:
        if st.button("Làm lại đề này", type="primary", width="stretch"):
            _start_exam(
                session["exam_id"],
                session["title"],
                list(session["question_ids"]),
                session["duration_min"],
                off_pts,
            )
            st.rerun()
    with rc2:
        if st.button("← Về danh sách đề", width="stretch"):
            st.session_state["active_exam"] = None
            st.rerun()

    # Breakdown by chapter
    st.markdown(
        '<h2 class="ltw-sec-title" style="margin-top:1rem;">Phân tích theo chương</h2>',
        unsafe_allow_html=True,
    )
    ch_rows = []
    for cid, cst in entry["chapter_stats"].items():
        ch_m = chapters_map[cid]
        pct_c = round((cst["correct"] / cst["total"]) * 100) if cst["total"] else 0
        ch_rows.append(
            {
                "Chương": f"{ch_m['code']} — {ch_m['short_title']}",
                "Đúng": cst["correct"],
                "Tổng số câu": cst["total"],
                "Tỉ lệ": f"{pct_c}%",
            }
        )
    st.dataframe(pd.DataFrame(ch_rows), width="stretch", hide_index=True)

    # Full detailed review for EVERY question
    st.markdown(
        '<h2 class="ltw-sec-title" style="margin-top:1.1rem;">'
        f"Xem lại chi tiết từng câu (đáp án đúng & lý do 3 đáp án sai)</h2>",
        unsafe_allow_html=True,
    )
    rev_filter = st.radio(
        "Lọc câu hỏi",
        ["Tất cả", "Chỉ câu sai", "Chỉ câu đúng", "Chưa làm"],
        horizontal=True,
        label_visibility="collapsed",
    )

    user_answers = session["answers"]
    shown = 0
    for idx, qid in enumerate(session["question_ids"]):
        q = questions_map[qid]
        pick = user_answers.get(qid)
        is_ok = pick == q["correct"]
        if rev_filter == "Chỉ câu sai" and (pick is None or is_ok):
            continue
        if rev_filter == "Chỉ câu đúng" and not is_ok:
            continue
        if rev_filter == "Chưa làm" and pick is not None:
            continue
        shown += 1
        ch_meta = chapters_map[q["chapter"]]
        render_question_card(
            q,
            chapter_label=f"{ch_meta['code']} · {ch_meta['short_title']}",
            number_label=f"Câu {idx + 1}",
        )
        render_detailed_explanation(q, pick)
        st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)

    if shown == 0:
        st.info("Không có câu hỏi nào thuộc nhóm lọc này.")
