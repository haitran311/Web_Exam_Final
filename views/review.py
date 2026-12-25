from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from storage import clear_progress, record_answer, toggle_bookmark
from styles import (
    format_radio_label,
    render_detailed_explanation,
    render_page_header,
    render_question_card,
)


def render(
    chapters_map: dict[str, dict[str, Any]],
    questions_map: dict[str, dict[str, Any]],
    progress: dict[str, Any],
) -> None:
    render_page_header(
        "bookmark",
        "Câu sai & Đánh dấu",
        "Ôn tập tập trung những câu đã làm sai, các câu Hai tự đánh dấu và theo dõi lịch sử điểm thi thử.",
    )

    answered = progress["answers"]
    wrong_ids = [qid for qid, rec in answered.items() if qid in questions_map and not rec.get("is_correct")]
    wrong_ids.sort(key=lambda qid: int(answered[qid].get("wrong_count", 1)), reverse=True)
    bm_ids = [qid for qid in progress["bookmarks"] if qid in questions_map]
    history = progress.get("exam_history", [])

    tab_wrong, tab_bm, tab_hist = st.tabs([
        f"Câu đã làm sai ({len(wrong_ids)})",
        f"Đã đánh dấu ({len(bm_ids)})",
        f"Lịch sử làm đề ({len(history)})",
    ])

    with tab_wrong:
        if not wrong_ids:
            st.success("Hiện tại Hai không có câu làm sai nào tồn đọng. Tuyệt vời!")
        else:
            st.caption("Làm đúng lại một câu ở đây sẽ tự động đưa câu đó ra khỏi danh sách câu sai.")
            for idx, qid in enumerate(wrong_ids):
                q = questions_map[qid]
                ch_m = chapters_map[q["chapter"]]
                wc = int(answered[qid].get("wrong_count", 1))
                with st.expander(f"Câu {idx + 1} · {ch_m['short_title']} (sai {wc} lần): {q['question'][:95]}"):
                    render_question_card(q, f"{ch_m['code']} · {ch_m['short_title']}", f"Sai {wc} lần")
                    opt_keys = ["A", "B", "C", "D"]
                    retry_pick = st.radio(
                        "Thử chọn lại:",
                        options=opt_keys,
                        index=None,
                        format_func=lambda k, q=q: format_radio_label(k, q["options"][k]),
                        key=f"rv_retry_{qid}",
                    )
                    c1, c2 = st.columns([1.2, 2.5])
                    with c1:
                        if st.button("Kiểm tra lại", key=f"rv_chk_{qid}", type="primary", width="stretch"):
                            if retry_pick is None:
                                st.warning("Chọn 1 đáp án trước nhé Hai.")
                            else:
                                record_answer(progress, qid, retry_pick, retry_pick == q["correct"])
                                st.session_state[f"rv_last_{qid}"] = retry_pick
                                st.rerun()
                    last_pick = st.session_state.get(f"rv_last_{qid}", answered[qid].get("selected"))
                    render_detailed_explanation(q, last_pick)

    with tab_bm:
        if not bm_ids:
            st.info("Chưa có câu nào được đánh dấu. Trong lúc luyện tập, Hai có thể bấm 'Đánh dấu câu' để lưu lại xem sau.")
        else:
            for idx, qid in enumerate(bm_ids):
                q = questions_map[qid]
                ch_m = chapters_map[q["chapter"]]
                with st.expander(f"#{idx + 1} · {ch_m['short_title']}: {q['question'][:95]}"):
                    render_question_card(q, f"{ch_m['code']} · {ch_m['short_title']}", f"Đánh dấu #{idx + 1}", True)
                    prev_ans = answered.get(qid, {}).get("selected")
                    render_detailed_explanation(q, prev_ans)
                    if st.button("Bỏ đánh dấu câu này", key=f"rv_unbm_{qid}"):
                        toggle_bookmark(progress, qid)
                        st.rerun()

    with tab_hist:
        if not history:
            st.info("Hai chưa hoàn thành bộ đề thi thử nào. Vào mục 'Làm đề thi thử' để bắt đầu nhé!")
        else:
            df = pd.DataFrame([
                {
                    "Bộ đề": h["title"],
                    "Điểm (/10)": h["score_10"],
                    "Đúng": h["correct"],
                    "Tổng": h["total"],
                    "Thời gian (giây)": h["duration_sec"],
                    "Hoàn thành lúc": h["finished_at"],
                }
                for h in history
            ])
            st.dataframe(df, width="stretch", hide_index=True)
            csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "Tải xuống lịch sử điểm (CSV)",
                data=csv_bytes,
                file_name="lich_su_on_thi_LTW.csv",
                mime="text/csv",
            )

        st.markdown('<div class="ltw-divider" style="margin-top:1.25rem;"></div>', unsafe_allow_html=True)
        with st.expander("Quản lý dữ liệu tiến độ (Đặt lại từ đầu)"):
            st.warning("Thao tác này sẽ xóa toàn bộ câu đã làm, câu đánh dấu và lịch sử điểm thi thử trong `progress.json`.")
            confirm_reset = st.checkbox("Tôi hiểu và muốn đặt lại toàn bộ tiến độ ôn tập")
            if st.button("Xóa toàn bộ tiến độ", disabled=not confirm_reset):
                st.session_state["progress"] = clear_progress(keep_theme=progress.get("theme", "light"))
                st.session_state["pr_checked"] = {}
                st.session_state["active_exam"] = None
                st.success("Đã đặt lại tiến độ về 0.")
                st.rerun()
