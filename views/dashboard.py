from __future__ import annotations

import html
from typing import Any

import pandas as pd
import streamlit as st

from styles import icon_svg, render_kpi_card


def _goto(page: str, **extra_state: Any) -> None:
    st.session_state["pending_nav"] = page
    for k, v in extra_state.items():
        st.session_state[k] = v
    st.rerun()


def render(
    chapters: list[dict[str, Any]],
    questions: list[dict[str, Any]],
    exams: list[dict[str, Any]],
    essays: list[dict[str, Any]],
    progress: dict[str, Any],
) -> None:
    answered = progress["answers"]
    q_ids = {q["id"] for q in questions}
    total_q = len(questions)
    past_q = sum(1 for q in questions if q["source"] == "past_exam")
    gen_q = total_q - past_q
    es_done = sum(1 for eid in progress.get("essay_done", []) if any(e["id"] == eid for e in essays))

    done_items = {qid: rec for qid, rec in answered.items() if qid in q_ids}
    done_q = len(done_items)
    correct_q = sum(1 for rec in done_items.values() if rec.get("is_correct"))
    wrong_q = done_q - correct_q
    acc_pct = round((correct_q / done_q) * 100) if done_q else 0
    done_pct = round((done_q / total_q) * 100) if total_q else 0
    history = progress.get("exam_history", [])
    best_score = max((h["score_10"] for h in history), default=None)

    # Hero Banner
    st.markdown(
        f'<div class="ltw-hero">'
        f'  <div class="ltw-hero-eyebrow">{icon_svg("code", 13, "#FFFFFF")} CO3049 · 90 phút · Đóng sách · 40 câu MCQ (7đ) + Tự luận viết code (3đ)</div>'
        f"  <h1>Ôn thi Cuối kỳ Lập trình Web</h1>"
        f"  <p>Tổng hợp từ 14 slide, 4 bài Lab và 10 file đề/đáp án 2019–2025: <strong>{total_q} câu trắc nghiệm</strong> "
        f"({past_q} đề thật/tự luận cũ + {gen_q} câu tự tạo & Lab/Fetch) cùng <strong>{len(essays)} chủ đề tự luận viết code</strong> "
        f"có khung chấm điểm và đáp án mẫu.</p>"
        f"</div>",
        unsafe_allow_html=True,
    )

    # 4 KPI Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            render_kpi_card(
                "Tiến độ câu hỏi",
                f"{done_q}/{total_q}",
                f"Đã làm {done_pct}% ngân hàng",
                "target",
                "blue",
            ),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            render_kpi_card(
                "Tỉ lệ chính xác",
                f"{acc_pct}%" if done_q else "—",
                f"{correct_q} đúng / {done_q} đã làm",
                "check-circle",
                "green",
            ),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            render_kpi_card(
                "Câu sai cần ôn",
                str(wrong_q),
                f"{len(progress['bookmarks'])} câu đang đánh dấu",
                "alert",
                "red",
            ),
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            render_kpi_card(
                "Đề thi đã làm",
                str(len(history)),
                f"Điểm cao nhất: {best_score:.2f}/10" if best_score is not None else f"Có {len(exams)} bộ đề sẵn sàng",
                "award",
                "amber",
            ),
            unsafe_allow_html=True,
        )

    st.markdown('<div style="height:0.9rem;"></div>', unsafe_allow_html=True)

    # Quick Action Strip
    a1, a2, a3, a4 = st.columns(4)
    with a1:
        if st.button("Làm đề chuẩn 40 câu (7đ)", type="primary", width="stretch"):
            _goto("Làm đề thi thử", autostart_exam_id="exam_official_form_1")
    with a2:
        if st.button(f"Ôn tự luận ({es_done}/{len(essays)} · 3đ)", width="stretch"):
            _goto("Ôn tập tự luận (3đ)")
    with a3:
        if st.button("Lý thuyết 12 chương", width="stretch"):
            _goto("Tổng hợp lý thuyết")
    with a4:
        label = f"Ôn {wrong_q} câu sai" if wrong_q > 0 else "Câu sai & Đánh dấu"
        if st.button(label, width="stretch"):
            _goto("Câu sai & Đánh dấu")

    # Compute per-chapter stats & smart recommendation
    ch_stats: dict[str, dict[str, int]] = {}
    for ch in chapters:
        cid = ch["id"]
        c_qs = [q for q in questions if q["chapter"] == cid]
        c_done = sum(1 for q in c_qs if q["id"] in done_items)
        c_ok = sum(1 for q in c_qs if q["id"] in done_items and done_items[q["id"]].get("is_correct"))
        c_past = sum(1 for q in c_qs if q["source"] == "past_exam")
        ch_stats[cid] = {
            "total": len(c_qs),
            "done": c_done,
            "ok": c_ok,
            "wrong": c_done - c_ok,
            "past": c_past,
        }

    # Recommend chapter with lowest accuracy (if attempted >= 2) else highest-weight unstarted
    weak_ch = None
    attempted_chs = [c for c in chapters if ch_stats[c["id"]]["done"] >= 1]
    if attempted_chs:
        weak_ch = min(
            attempted_chs,
            key=lambda c: (ch_stats[c["id"]]["ok"] / ch_stats[c["id"]]["done"], -ch_stats[c["id"]]["wrong"]),
        )
    else:
        weak_ch = next((c for c in chapters if c["id"] == "ch1"), chapters[0])

    ws = ch_stats[weak_ch["id"]]
    if ws["done"] > 0 and ws["wrong"] > 0:
        rec_msg = (
            f"Gợi ý tiếp theo: Hai đang sai <strong>{ws['wrong']}/{ws['done']}</strong> câu ở "
            f"<strong>{html.escape(weak_ch['code'])}: {html.escape(weak_ch['title'])}</strong>. "
            f"Ôn lại phần <em>Bẫy đề thi</em> và luyện lại chương này trước khi vào làm đề tổng hợp nhé."
        )
    else:
        rec_msg = (
            f"Lộ trình gợi ý: Bắt đầu với các chương trọng số <strong>Rất cao</strong> "
            f"(HTML5, CSS3, JavaScript, PHP, MySQL, DOM/AJAX/jQuery, Cookies/Sessions), sau đó thử sức "
            f"<strong>Đề thật HK1 2025–2026 (251F)</strong> để đo tốc độ và nắm cấu trúc mới nhất."
        )

    st.markdown(
        f'<div class="ltw-tip-box info" style="margin-bottom:1.15rem;">'
        f'{icon_svg("lightbulb", 18, "currentColor")}'
        f"<div>{rec_msg}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    # Chapter Mastery Grid
    st.markdown(
        f'<h2 class="ltw-sec-title">{icon_svg("layers", 18, "currentColor")} Tiến độ theo từng chương ({len(chapters)} chương)</h2>',
        unsafe_allow_html=True,
    )

    for i in range(0, len(chapters), 2):
        cols = st.columns(2)
        for j in range(2):
            if i + j >= len(chapters):
                break
            ch = chapters[i + j]
            cid = ch["id"]
            stt = ch_stats[cid]
            pct = int(round((stt["done"] / stt["total"]) * 100)) if stt["total"] else 0
            acc = int(round((stt["ok"] / stt["done"]) * 100)) if stt["done"] else None
            fill_cls = "good" if (acc is not None and acc >= 80) else ("warn" if (acc is not None and acc < 60) else "")
            w_badge_cls = "ltw-badge-red" if ch["weight"] == "Rất cao" else ("ltw-badge-amber" if "Cao" in ch["weight"] else "ltw-badge-slate")
            acc_text = f"Đúng {acc}%" if acc is not None else "Chưa làm"

            with cols[j]:
                st.markdown(
                    f'<div class="ltw-chapter-card">'
                    f'  <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:0.5rem;">'
                    f'    <div style="display:flex;align-items:center;gap:0.55rem;">'
                    f'      <span class="ltw-kpi-icon tone-navy">{icon_svg(ch["icon"], 17, "currentColor")}</span>'
                    f"      <div>"
                    f'        <div style="font-size:0.74rem;font-weight:700;color:var(--ltw-text-muted);text-transform:uppercase;">{html.escape(ch["code"])}</div>'
                    f'        <div style="font-size:0.97rem;font-weight:700;color:var(--ltw-text);line-height:1.25;">{html.escape(ch["short_title"])}</div>'
                    f"      </div>"
                    f"    </div>"
                    f'    <span class="ltw-badge {w_badge_cls}">{html.escape(ch["weight"])}</span>'
                    f"  </div>"
                    f'  <div class="ltw-progress-track"><div class="ltw-progress-fill {fill_cls}" style="width:{pct}%;"></div></div>'
                    f'  <div style="display:flex;justify-content:space-between;font-size:0.79rem;color:var(--ltw-text-secondary);">'
                    f'    <span><strong style="color:var(--ltw-text);">{stt["done"]}/{stt["total"]}</strong> câu ({stt["past"]} đề cũ)</span>'
                    f'    <span style="font-weight:600;color:var(--ltw-primary);">{acc_text}</span>'
                    f"  </div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
                bc1, bc2 = st.columns(2)
                with bc1:
                    if st.button("Lý thuyết", key=f"dash_th_{cid}", width="stretch"):
                        _goto("Tổng hợp lý thuyết", theory_chapter_id=cid)
                with bc2:
                    if st.button("Luyện tập", key=f"dash_pr_{cid}", width="stretch"):
                        _goto("Luyện tập theo chương", practice_chapter_id=cid)
                st.markdown('<div style="height:0.35rem;"></div>', unsafe_allow_html=True)

    # Recent exam attempts if any
    if history:
        st.markdown(
            f'<h2 class="ltw-sec-title" style="margin-top:1rem;">{icon_svg("file-text", 18, "currentColor")} Lần làm đề gần đây</h2>',
            unsafe_allow_html=True,
        )
        rows = [
            {
                "Bộ đề": h["title"],
                "Điểm (/10)": f"{h['score_10']:.2f}",
                "Số câu đúng": f"{h['correct']}/{h['total']}",
                "Thời gian": f"{h['duration_sec'] // 60}p {h['duration_sec'] % 60:02d}s",
                "Hoàn thành": h["finished_at"],
            }
            for h in history[:5]
        ]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
