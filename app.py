from fractions import Fraction
import random
from typing import Dict, List, Optional, Set

import pandas as pd
import streamlit as st


# -----------------------------------------------------------------------------
# 앱 기본 설정 및 실험에서 사용할 사건
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="주사위를 이용한 확률 탐구",
    page_icon="🎲",
    layout="wide",
)

EVENTS: Dict[str, Set[int]] = {
    "짝수 눈이 나오는 사건": {2, 4, 6},
    "3의 배수가 나오는 사건": {3, 6},
    "4 이상의 눈이 나오는 사건": {4, 5, 6},
    "6의 눈이 나오는 사건": {6},
}
ANSWER_OPTIONS = ["1/6", "1/3", "1/2", "2/3", "1"]


def get_event_probability(event_name: str) -> Fraction:
    """공정한 주사위에서 선택한 사건의 수학적 확률을 반환한다."""
    favorable = EVENTS[event_name]
    return Fraction(len(favorable), 6)


def format_fraction(value: Fraction) -> str:
    """분수를 보기 쉬운 문자열로 바꾼다."""
    return f"{value.numerator}/{value.denominator}"


def get_event_hits(results: List[int], event_name: str) -> int:
    """실험 결과 중 선택한 사건이 발생한 횟수를 센다."""
    favorable = EVENTS[event_name]
    return sum(1 for result in results if result in favorable)


def make_frequency_table(results: List[int]) -> pd.DataFrame:
    """주사위 눈 1~6의 발생 횟수를 표로 만든다."""
    counts = pd.Series(results, dtype="int64").value_counts()
    counts = counts.reindex(range(1, 7), fill_value=0)
    return pd.DataFrame(
        {
            "주사위 눈": [str(face) for face in range(1, 7)],
            "발생 횟수": counts.values,
        }
    )


def make_cumulative_chart_data(
    results: List[int], event_name: str, display_count: int
) -> pd.DataFrame:
    """누적 시행에 따른 사건 발생 비율과 수학적 확률을 계산한다."""
    favorable = EVENTS[event_name]
    observed = results[:display_count]
    cumulative_hits = 0
    cumulative_rates: List[float] = []

    for index, result in enumerate(observed, start=1):
        if result in favorable:
            cumulative_hits += 1
        cumulative_rates.append(cumulative_hits / index)

    theoretical_probability = float(get_event_probability(event_name))
    return pd.DataFrame(
        {
            "시행 횟수": list(range(1, display_count + 1)),
            "누적 발생 비율": cumulative_rates,
            "수학적 확률": [theoretical_probability] * display_count,
        }
    )


def make_checkpoint_table(results: List[int], event_name: str) -> pd.DataFrame:
    """주요 시행 횟수에서 누적 결과를 요약한다."""
    checkpoints = [10, 100, 500, 1000, 1500, 2000]
    favorable = EVENTS[event_name]
    theoretical = get_event_probability(event_name)
    rows = []

    for count in checkpoints:
        if count <= len(results):
            hits = sum(1 for value in results[:count] if value in favorable)
            ratio = hits / count
            rows.append(
                {
                    "시행 횟수": count,
                    "사건 발생 횟수": hits,
                    "실험에서 구한 비율": f"{hits}/{count} = {ratio:.3f}",
                    "수학적 확률": f"{format_fraction(theoretical)} = {float(theoretical):.3f}",
                }
            )

    return pd.DataFrame(rows)


# -----------------------------------------------------------------------------
# 세션 상태 초기화: 장면 2에서 만든 실험 결과를 장면 3에서도 그대로 사용
# -----------------------------------------------------------------------------
if "dice_results" not in st.session_state:
    st.session_state.dice_results = None
if "experiment_version" not in st.session_state:
    st.session_state.experiment_version = 0
if "trial_count" not in st.session_state:
    st.session_state.trial_count = 100
if "event_name" not in st.session_state:
    st.session_state.event_name = "짝수 눈이 나오는 사건"


# -----------------------------------------------------------------------------
# 앱 제목 및 안내
# -----------------------------------------------------------------------------
st.title("🎲 주사위를 이용한 확률 탐구")
st.subheader("수학적 확률과 통계적 확률의 의미를 이해하기")
st.markdown(
    "주사위를 이용하여 **수학적 확률**과 **실험을 통해 얻은 확률**을 비교해 봅시다. "
    "아래 세 활동을 차례대로 탐구해 보세요."
)
st.info(
    "활동 순서 : ① 수학적 확률 구하기 → ② 주사위 실험하기 → "
    "③ 두 확률 비교하기"
)


# -----------------------------------------------------------------------------
# 활동별 화면
# -----------------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs(
    ["① 수학적 확률 구하기", "② 주사위 실험하기", "③ 두 확률 비교하기"]
)


# 활동 1 -----------------------------------------------------------------------
with tab1:
    st.header("활동 1. 주사위를 던지기 전, 확률 계산하기")
    st.write(
        "탐구할 사건을 선택한 뒤, 경우의 수를 이용해 확률을 구해 보세요."
    )

    selected_event = st.selectbox(
        "탐구할 사건을 선택하세요.",
        options=list(EVENTS.keys()),
        key="event_name",
    )
    favorable_faces = sorted(EVENTS[selected_event])
    theoretical_probability = get_event_probability(selected_event)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("**주사위의 전체 눈**")
        st.markdown("🎲　1　2　3　4　5　6")
        st.markdown("**선택한 사건에 해당하는 눈**")
        st.success(", ".join(map(str, favorable_faces)))
    with col2:
        st.markdown("**생각해 볼 내용**")
        st.write(f"전체 경우의 수 : 6가지")
        st.write(f"사건에 해당하는 경우의 수 : {len(favorable_faces)}가지")
    st.divider()
    st.markdown("#### 선택한 사건이 일어날 확률은 얼마일까요?")
    student_answer = st.radio(
        "답을 선택하세요.",
        options=ANSWER_OPTIONS,
        horizontal=True,
        key="probability_answer",
    )

    if st.button("정답 확인하기", type="primary", key="check_probability"):
        correct_answer = format_fraction(theoretical_probability)
        if student_answer == correct_answer:
            st.success("정답입니다! 경우의 수를 정확하게 비교했어요.")
        else:
            st.warning("다시 생각해 보세요. 사건에 해당하는 눈의 개수를 세어 보세요.")

    st.info(
        "교사 : 실제로 주사위를 던져 보지 않아도 사건이 일어날 확률을 "
        "구할 수 있는 이유는 무엇일까요?"
    )
    st.text_area(
        "나의 생각을 작성해 보세요.",
        key="scene1_reflection",
        placeholder="주사위의 각 눈이 나올 확률이 같으므로, 전체 경우의 수와 사건에 해당하는 경우의 수를 이용하면 ...",
        height=110,
    )


# 활동 2 -----------------------------------------------------------------------
with tab2:
    st.header("활동 2. 주사위를 직접 던져 보기")
    st.write(
        "이제 주사위를 이용하여 시행을 해 봅시다. 시행 횟수를 정하고 버튼을 누르면 "
        "무작위 시행 결과가 생성됩니다."
    )

    selected_event = st.session_state.event_name
    theoretical_probability = get_event_probability(selected_event)
    st.markdown(f"**현재 선택한 사건 :** {selected_event}")
    st.markdown(
        f"**수학적 확률 :** {format_fraction(theoretical_probability)} "
        f"({float(theoretical_probability):.1%})"
    )

    trial_count = st.slider(
        "주사위를 몇 번 던질까요?",
        min_value=10,
        max_value=2000,
        step=10,
        key="trial_count",
        help="실험을 실행한 뒤에는 같은 결과를 장면 3에서도 이어서 관찰합니다.",
    )

    if st.button("🎲 주사위 굴리기", type="primary", key="roll_dice"):
        st.session_state.dice_results = [
            random.randint(1, 6) for _ in range(trial_count)
        ]
        st.session_state.experiment_version += 1
        st.success(f"주사위를 {trial_count:,}회 던지는 실험을 완료했습니다.")

    results: Optional[List[int]] = st.session_state.dice_results

    if results:
        total_trials = len(results)
        event_hits = get_event_hits(results, selected_event)
        event_rate = event_hits / total_trials
        rate_fraction = Fraction(event_hits, total_trials)

        st.divider()
        st.subheader("실험 결과")
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("전체 시행 횟수", f"{total_trials:,}회")
        metric2.metric("사건 발생 횟수", f"{event_hits:,}회")
        metric3.metric("실험에서 구한 비율", f"{event_rate:.3f} ({event_rate:.1%})")

        st.markdown(
            f"실험에서 구한 비율은 **{event_hits}/{total_trials} = "
            f"{float(rate_fraction):.3f}**입니다."
        )

        st.subheader("주사위 눈별 발생 횟수")
        frequency_df = make_frequency_table(results)
        st.bar_chart(
            frequency_df,
            x="주사위 눈",
            y="발생 횟수"
        )
        st.dataframe(frequency_df, hide_index=True)
    else:
        st.warning("아직 실험 결과가 없습니다. 시행 횟수를 정한 뒤 '주사위 굴리기'를 눌러 주세요.")

    st.info(
        "교사 : 수학적 확률과 실제 실험에서 얻은 비율이 다르게 나타났습니다. "
        "그렇다면 수학적 확률이 잘못된 것일까요?"
    )
    st.text_area(
        "나의 생각을 작성해 보세요.",
        key="scene2_reflection",
        placeholder="실제 실험에서는 주사위를 던지는 횟수와 결과가 달라질 수 있으므로 ...",
        height=110,
    )


# 활동 3 -----------------------------------------------------------------------
with tab3:
    st.header("활동 3. 시행 횟수에 따른 결과 비교하기")
    st.write(
        "활동 2에서 생성한 실험 결과를 그대로 사용합니다. "
        "시행 횟수가 누적될 때 선택한 사건의 발생 비율이 어떻게 변하는지 살펴보세요."
    )

    results = st.session_state.dice_results
    selected_event = st.session_state.event_name
    theoretical_probability = get_event_probability(selected_event)

    if results:
        total_trials = len(results)
        graph_count = st.slider(
            "그래프에 표시할 시행 횟수",
            min_value=1,
            max_value=total_trials,
            value=total_trials,
            key=f"graph_count_{st.session_state.experiment_version}",
        )

        chart_df = make_cumulative_chart_data(
            results=results,
            event_name=selected_event,
            display_count=graph_count,
        )
        hits_at_count = get_event_hits(results[:graph_count], selected_event)
        observed_rate = hits_at_count / graph_count
        theoretical_value = float(theoretical_probability)

        st.subheader("누적 발생 비율의 변화")
        st.line_chart(
            chart_df,
            x="시행 횟수",
            y=["누적 발생 비율", "수학적 확률"]
        )

        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("관찰한 시행 횟수", f"{graph_count:,}회")
        metric2.metric("누적 발생 비율", f"{observed_rate:.3f}")
        metric3.metric("수학적 확률", f"{theoretical_value:.3f}")

        st.caption(
            "한 선은 실험이 누적됨에 따라 계산한 사건 발생 비율이고, "
            "다른 선은 수학적 확률을 나타냅니다. 실제 실험 결과에 따라 그래프 모양은 달라집니다."
        )

        st.subheader("주요 시행 횟수에서 결과 비교하기")
        checkpoint_df = make_checkpoint_table(results, selected_event)
        if not checkpoint_df.empty:
            st.dataframe(checkpoint_df, hide_index=True)

        st.markdown("#### 질문")
        st.write(
            "1. 시행 횟수가 증가함에 따라 사건 발생 비율은 어떤 경향을 보이나요?\n\n"
            "2. 사건 발생 비율이 수학적 확률에서 멀어지는 구간도 나타나는 이유는 무엇일까요?\n\n"
            "3. 수학적 확률과 통계적 확률의 관계를 설명해 보세요."
        )
        st.text_area(
            "나의 생각을 정리해 보세요.",
            key=f"reflection_{st.session_state.experiment_version}",
            placeholder="시행 횟수가 증가하면 실험에서 구한 비율은 ...",
        )
    else:
        st.warning("먼저 장면 2에서 주사위 실험을 실행해 주세요. 실험 결과가 이 화면에 이어서 표시됩니다.")

    st.info(
        "교사 : 시행 횟수가 증가하면 실험에서 얻은 확률은 매번 수학적 확률에 가까워질까요? "
        "그래프를 근거로 설명해 봅시다."
    )
    st.text_area(
        "나의 생각을 작성해 보세요.",
        key="scene3_teacher_reflection",
        placeholder="시행 횟수가 증가하면 실험에서 얻은 확률은 전체적으로 수학적 확률에 가까워지는 경향이 있지만, 매번 반드시 가까워지는 것은 아닙니다. 그래프를 보면 ...",
        height=110,
    )


# -----------------------------------------------------------------------------
# 마무리 안내
# -----------------------------------------------------------------------------
st.divider()
st.markdown("### 오늘의 핵심 정리")
st.markdown(
    "- **수학적 확률:** 모든 경우가 일어날 가능성이 같을 때, 사건에 해당하는 경우의 수를 "
    "전체 경우의 수로 나누어 구합니다.\n"
    "- **통계적 확률:** 실제 실험에서 사건이 발생한 횟수를 전체 시행 횟수로 나누어 구합니다.\n"
    "- 시행 횟수가 충분히 커지면 실험에서 얻은 비율은 수학적 확률에 가까워지는 경향을 보입니다. "
    "다만 매 시행마다 반드시 가까워지는 것은 아닙니다."
)
