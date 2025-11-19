#######################
# Import libraries
import streamlit as st
import pandas as pd
import altair as alt
import plotly.express as px

#######################
# Page configuration
st.set_page_config(
    page_title="research_count",
    page_icon="🏂",
    layout="wide",
    initial_sidebar_state="expanded")

alt.themes.enable("default")

#######################
# CSS styling
st.markdown("""
<style>

[data-testid="block-container"] {
    padding-left: 2rem;
    padding-right: 2rem;
    padding-top: 1rem;
    padding-bottom: 0rem;
    margin-bottom: -7rem;
}

[data-testid="stVerticalBlock"] {
    padding-left: 0rem;
    padding-right: 0rem;
}

[data-testid="stMetric"] {
    background-color: #ffffff !important;
    color: #000 !important;
    padding: 16px;
    border-radius: 12px;
    text-align: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    border: 1px solid #eee;
}


[data-testid="stMetricLabel"] {
  display: flex;
  justify-content: center;
  align-items: center;
}

[data-testid="stMetricDeltaIcon-Up"] {
    position: relative;
    left: 38%;
    -webkit-transform: translateX(-50%);
    -ms-transform: translateX(-50%);
    transform: translateX(-50%);
}

[data-testid="stMetricDeltaIcon-Down"] {
    position: relative;
    left: 38%;
    -webkit-transform: translateX(-50%);
    -ms-transform: translateX(-50%);
    transform: translateX(-50%);
}

</style>
""", unsafe_allow_html=True)


#######################
# Load data
df_reshaped = pd.read_csv('research_count.csv', encoding='cp949') ## 분석 데이터 넣기


#######################
# Sidebar
with st.sidebar:

    st.title("🔧 분석 설정 패널")
    st.markdown("데이터 필터와 머신러닝 분석 옵션을 설정하세요.")

    # 1) 컬럼 자동 매핑 함수
    def find_col(df, keywords):
        for col in df.columns:
            for kw in keywords:
                if kw.lower() in col.lower():
                    return col
        return None

    # 2) 컬럼 자동 탐색
    year_col = find_col(df_reshaped, ["연도", "년도", "year"])
    budget_col = find_col(df_reshaped, ["예산"])
    total_col = find_col(df_reshaped, ["총계", "전체", "합계"])
    new_col = find_col(df_reshaped, ["신규"])
    cont_col = find_col(df_reshaped, ["계속"])
    done_col = find_col(df_reshaped, ["완료"])

    # 3) 연도 슬라이더
    st.subheader("📅 분석 연도 설정")
    if year_col:
        years = sorted(df_reshaped[year_col].dropna().unique())
        selected_years = st.slider(
            "연도 범위 선택",
            min_value=int(min(years)),
            max_value=int(max(years)),
            value=(int(min(years)), int(max(years)))
        )
    else:
        st.warning("⚠️ 연도 컬럼이 없습니다.")
        selected_years = None

    # 4) 분석 지표 선택
    st.subheader("📊 분석 지표 선택")
    metric_options = []

    if budget_col: metric_options.append("예산(억원)")
    if total_col: metric_options.append("과제 총계")
    if budget_col and total_col: metric_options.append("과제당 평균 예산")
    if new_col: metric_options.append("신규 과제")
    if cont_col: metric_options.append("계속 과제")
    if done_col: metric_options.append("완료 과제")

    selected_metric = st.selectbox("지표 선택", metric_options)

    # 5) 색상 테마 선택
    st.subheader("🎨 색상 테마")
    color_theme = st.selectbox(
        "색상 스케일 선택",
        ["blues", "greens", "reds", "viridis", "plasma", "cividis"]
    )

    # 6) 머신러닝 분석 설정
    st.subheader("🤖 머신러닝 분석 유형")
    ml_mode = st.radio(
        "분석 방식",
        ["회귀 분석 (예산/과제 예측)", "군집 분석 (패턴 그룹화)", "분류 분석 (증감 예측)", "없음"]
    )

    # 회귀 옵션
    if "회귀" in ml_mode:
        target_var = st.selectbox(
            "예측할 대상 변수",
            [x for x in ["예산(억원)", "과제 총계"] if x in metric_options]
        )
        forecast_years = st.slider("예측 연도 수", 1, 5, 3)

    # 군집 옵션
    if "군집" in ml_mode:
        cluster_features = st.multiselect(
            "군집 분석에 사용할 피처 선택",
            [x for x in ["신규 과제", "계속 과제", "완료 과제", "예산(억원)"] if x in metric_options]
        )
        k_clusters = st.slider("클러스터 개수", 2, 6, 3)

    # 분류 옵션
    if "분류" in ml_mode:
        threshold = st.slider(
            "증감률 분류 기준 (%)",
            min_value=0, max_value=20, value=5
        )

    # 7) 실행 버튼
    st.markdown("---")
    run_analysis = st.button("🚀 분석 업데이트", type="primary")

    # 세션 상태 저장
    st.session_state["selected_years"] = selected_years
    st.session_state["selected_metric"] = selected_metric
    st.session_state["color_theme"] = color_theme
    st.session_state["ml_mode"] = ml_mode
    st.session_state["run_analysis"] = run_analysis

#######################
# Plots



#######################
# Dashboard Main Panel
col = st.columns((1.5, 4.5, 2), gap='medium')

with col[0]:
 
    st.subheader("📌 핵심 지표 (KPI)")

    # -------------------------------
    # 1) 세션에서 설정값 불러오기
    # -------------------------------
    selected_years = st.session_state.get("selected_years", None)
    selected_metric = st.session_state.get("selected_metric", None)
    ml_mode = st.session_state.get("ml_mode", None)

    year_col = find_col(df_reshaped, ["연도", "년도", "year"])
    budget_col = find_col(df_reshaped, ["예산"])
    total_col = find_col(df_reshaped, ["총계", "전체", "합계"])
    new_col = find_col(df_reshaped, ["신규"])
    cont_col = find_col(df_reshaped, ["계속"])
    done_col = find_col(df_reshaped, ["완료"])

    # -------------------------------
    # 2) 선택된 연도 필터링
    # -------------------------------
    if selected_years and year_col:
        df_filtered = df_reshaped[
            (df_reshaped[year_col] >= selected_years[0]) &
            (df_reshaped[year_col] <= selected_years[1])
        ]
    else:
        df_filtered = df_reshaped.copy()

    # -------------------------------
    # 3) KPI 계산
    # -------------------------------
    # 총 예산
    total_budget = df_filtered[budget_col].sum() if budget_col else None

    # 총 과제수
    total_projects = df_filtered[total_col].sum() if total_col else None

    # 과제당 평균 예산
    avg_budget_per_project = None
    if budget_col and total_col:
        if total_projects > 0:
            avg_budget_per_project = total_budget / total_projects

    # 전년 대비 증감 계산
    delta_value = None
    if year_col and budget_col:
        years_sorted = sorted(df_filtered[year_col].unique())
        if len(years_sorted) >= 2:
            last_year = years_sorted[-1]
            prev_year = years_sorted[-2]

            this_year_budget = df_reshaped[df_reshaped[year_col] == last_year][budget_col].sum()
            prev_year_budget = df_reshaped[df_reshaped[year_col] == prev_year][budget_col].sum()

            if prev_year_budget != 0:
                delta_value = ((this_year_budget - prev_year_budget) / prev_year_budget) * 100

    # -------------------------------
    # 4) KPI 카드 표시
    # -------------------------------
    st.write("")

    st.metric(
        label="💰 총 예산 (억원)",
        value=f"{total_budget:,.0f}" if total_budget is not None else "N/A"
    )

    st.metric(
        label="🧩 총 과제 수",
        value=f"{int(total_projects):,}" if total_projects is not None else "N/A"
    )

    st.metric(
        label="📊 과제당 평균 예산",
        value=f"{avg_budget_per_project:,.1f} 억원" if avg_budget_per_project else "N/A"
    )

    if delta_value is not None:
        st.metric(
            label="📈 전년 대비 예산 증감률",
            value=f"{delta_value:+.1f}%"
        )
    else:
        st.metric(
            label="📈 전년 대비 예산 증감률",
            value="N/A"
        )

    # -------------------------------
    # 5) 추가 정보 표시
    # -------------------------------
    st.markdown("---")
    st.markdown("### 📍 상세 구성")
    st.write(
        f"- 분석 연도 범위: **{selected_years[0]} ~ {selected_years[1]}년**" 
        if selected_years else "- 연도 필터 없음"
    )
    st.write(f"- 선택 지표: **{selected_metric}**")
    st.write(f"- 머신러닝 모드: **{ml_mode}**")


with col[1]:

    st.subheader("📊 주요 시각화 패널")

    # --------------------------
    # 1) 세션 상태 불러오기
    # --------------------------
    selected_years = st.session_state.get("selected_years", None)
    selected_metric = st.session_state.get("selected_metric", None)
    color_theme = st.session_state.get("color_theme", "blues")
    ml_mode = st.session_state.get("ml_mode", None)

    year_col = find_col(df_reshaped, ["연도", "년도", "year"])
    budget_col = find_col(df_reshaped, ["예산"])
    total_col = find_col(df_reshaped, ["총계"])
    new_col = find_col(df_reshaped, ["신규"])
    cont_col = find_col(df_reshaped, ["계속"])
    done_col = find_col(df_reshaped, ["완료"])

    # --------------------------
    # 2) 연도 범위 필터링
    # --------------------------
    if selected_years and year_col:
        df_filtered = df_reshaped[
            (df_reshaped[year_col] >= selected_years[0]) &
            (df_reshaped[year_col] <= selected_years[1])
        ]
    else:
        df_filtered = df_reshaped.copy()

    # --------------------------
    # 3) 선택된 지표 매핑
    # --------------------------
    metric_map = {
        "예산(억원)": budget_col,
        "과제 총계": total_col,
        "과제당 평균 예산": None,   # 공식을 별도로 계산
        "신규 과제": new_col,
        "계속 과제": cont_col,
        "완료 과제": done_col
    }

    metric_col = metric_map.get(selected_metric, None)

    # --------------------------
    # 4) 라인차트 데이터 준비
    # --------------------------
    df_line = df_filtered.copy()

    # 과제당 평균 예산 계산
    if selected_metric == "과제당 평균 예산" and budget_col and total_col:
        df_line["avg_budget"] = df_line[budget_col] / df_line[total_col]
        metric_col = "avg_budget"

    # --------------------------
    # 5) 라인 차트 표시
    # --------------------------
    st.markdown("### 📈 선택 지표 연도별 추세")

    if metric_col:
        line_chart = alt.Chart(df_line).mark_line(point=True).encode(
            x=alt.X(f"{year_col}:O", title="연도"),
            y=alt.Y(metric_col, title=selected_metric),
            color=alt.value("#4CC9F0")
        )

        st.altair_chart(line_chart, use_container_width=True)
    else:
        st.info("해당 지표를 위한 데이터가 없습니다.")

    st.markdown("---")

    # --------------------------
    # 6) 히트맵 (신규/계속/완료)
    # --------------------------
    st.markdown("### 🔥 신규·계속·완료 과제 분포 히트맵")

    heat_cols = [new_col, cont_col, done_col]
    heat_cols = [c for c in heat_cols if c]

    if heat_cols:
        df_heat = df_filtered[[year_col] + heat_cols].melt(
            id_vars=[year_col],
            var_name="과제유형",
            value_name="값"
        )

        heatmap_chart = alt.Chart(df_heat).mark_rect().encode(
            x=alt.X(f"{year_col}:O", title="연도"),
            y=alt.Y("과제유형:N"),
            color=alt.Color("값:Q", scale=alt.Scale(scheme=color_theme)),
            tooltip=[year_col, "과제유형", "값"]
        )

        st.altair_chart(heatmap_chart, use_container_width=True)
    else:
        st.info("히트맵을 만들 수 있는 과제 데이터가 없습니다.")

    st.markdown("---")

    # ================================================================
    # 7) 회귀 분석(Regression) — 머신러닝 모드 선택 시만 표시
    # ================================================================
    if "회귀" in ml_mode:
        st.markdown("### 🤖 회귀 기반 예측 결과")

        # 회귀 설정 가져오기
        target_var = st.session_state.get("target_var", None)
        forecast_years = st.session_state.get("forecast_years", 3)

        if target_var:
            target_col = metric_map[target_var]

            # 학습 데이터 준비
            df_reg = df_filtered[[year_col, target_col]].dropna()

            import numpy as np
            from sklearn.linear_model import LinearRegression

            X = df_reg[[year_col]]
            y = df_reg[target_col]

            model = LinearRegression()
            model.fit(X, y)

            # 미래 예측 범위 생성
            last_year = df_reg[year_col].max()
            future_years = np.arange(last_year + 1, last_year + forecast_years + 1)
            forecast_values = model.predict(future_years.reshape(-1, 1))

            df_forecast = pd.DataFrame({
                year_col: future_years,
                "예측값": forecast_values
            })

            # 예측 라인 차트 표시
            forecast_chart = alt.Chart(df_forecast).mark_line(color="orange").encode(
                x=f"{year_col}:O",
                y="예측값:Q",
                tooltip=[year_col, "예측값"]
            )

            combined = (
                line_chart +
                forecast_chart
            )

            st.altair_chart(combined, use_container_width=True)

            st.success(f"📌 {forecast_years}년 후까지 회귀 모델(Linear Regression)로 예측했습니다.")
        else:
            st.info("회귀 분석을 위해 예측 대상 지표를 선택하세요.")


with col[2]:

    st.subheader("🧠 고급 분석 패널")

    ml_mode = st.session_state.get("ml_mode", "없음")
    selected_years = st.session_state.get("selected_years", None)

    year_col = find_col(df_reshaped, ["연도", "년도", "year"])
    budget_col = find_col(df_reshaped, ["예산"])
    total_col = find_col(df_reshaped, ["총계"])
    new_col = find_col(df_reshaped, ["신규"])
    cont_col = find_col(df_reshaped, ["계속"])
    done_col = find_col(df_reshaped, ["완료"])

    # -----------------------------
    # 1) 연도 필터링
    # -----------------------------
    if selected_years and year_col:
        df_filtered = df_reshaped[
            (df_reshaped[year_col] >= selected_years[0]) &
            (df_reshaped[year_col] <= selected_years[1])
        ]
    else:
        df_filtered = df_reshaped.copy()

    st.markdown("### ⚙️ 선택된 ML 분석: **" + ml_mode + "**")
    st.markdown("---")

    # =====================================================================
    # 2) 군집 분석 (Clustering)
    # =====================================================================
    if "군집" in ml_mode:
        st.markdown("### 🔢 군집 분석 (K-means)")

        cluster_features = st.session_state.get("cluster_features", [])
        k_clusters = st.session_state.get("k_clusters", 3)
        normalization = st.session_state.get("normalization", "StandardScaler")

        if not cluster_features:
            st.info("군집 분석에 사용할 피처를 선택하세요.")
        else:
            # 컬럼 이름 데이터프레임 매핑
            col_map = {
                "신규 과제": new_col,
                "계속 과제": cont_col,
                "완료 과제": done_col,
                "예산(억원)": budget_col
            }
            selected_cols = [col_map[feat] for feat in cluster_features]

            df_cluster = df_filtered[[year_col] + selected_cols].dropna()

            from sklearn.preprocessing import StandardScaler, MinMaxScaler
            from sklearn.cluster import KMeans

            # ---- 정규화
            if normalization == "StandardScaler":
                scaler = StandardScaler()
            elif normalization == "MinMaxScaler":
                scaler = MinMaxScaler()
            else:
                scaler = None

            if scaler:
                scaled_values = scaler.fit_transform(df_cluster[selected_cols])
            else:
                scaled_values = df_cluster[selected_cols].values

            # ---- 군집 모델 훈련
            kmeans = KMeans(n_clusters=k_clusters, random_state=42)
            clusters = kmeans.fit_predict(scaled_values)

            df_cluster["cluster"] = clusters

            # ---- 결과 시각화
            st.markdown("#### 🎨 클러스터별 분포")

            plot_df = df_cluster.copy()
            plot_df["cluster"] = plot_df["cluster"].astype(str)

            cluster_chart = alt.Chart(plot_df).mark_circle(size=90).encode(
                x=alt.X(f"{year_col}:O", title="연도"),
                y=alt.Y(selected_cols[0], title=cluster_features[0]),
                color="cluster:N",
                tooltip=[year_col] + selected_cols + ["cluster"]
            )

            st.altair_chart(cluster_chart, use_container_width=True)

            st.success("✔ 군집 분석이 완료되었습니다.")

            st.markdown("---")

    # =====================================================================
    # 3) 분류 분석 (전년 대비 증감 예측)
    # =====================================================================
    if "분류" in ml_mode:
        st.markdown("### 🧩 분류 분석 (증가/감소 예측)")

        threshold = st.session_state.get("threshold", 5)

        if not (year_col and budget_col):
            st.info("분류 분석을 위해 연도/예산 데이터가 필요합니다.")
        else:
            df_cls = df_filtered[[year_col, budget_col]].dropna().sort_values(year_col)

            # 전년 대비 증감률 계산
            df_cls["prev"] = df_cls[budget_col].shift(1)
            df_cls = df_cls.dropna()

            df_cls["증감률"] = (df_cls[budget_col] - df_cls["prev"]) / df_cls["prev"] * 100
            df_cls["label"] = df_cls["증감률"].apply(
                lambda x: 1 if x >= threshold else 0
            )

            from sklearn.linear_model import LogisticRegression

            X = df_cls[[year_col]]
            y = df_cls["label"]

            model = LogisticRegression()
            model.fit(X, y)

            df_cls["예측"] = model.predict(X)

            # 시각화
            st.markdown("#### 🔍 실제값 vs 예측값")

            cls_chart = alt.Chart(df_cls).mark_circle(size=90).encode(
                x=alt.X(f"{year_col}:O", title="연도"),
                y=alt.Y("증감률:Q"),
                color=alt.Color("label:N", scale=alt.Scale(range=["red", "green"])),
                tooltip=[year_col, "증감률", "label", "예측"]
            )

            st.altair_chart(cls_chart, use_container_width=True)

            st.success(f"✔ 분류 분석 완료 — 기준 {threshold}% 이상이면 증가로 분류")

            st.markdown("---")

    # =====================================================================
    # 4) AI 인사이트 요약
    # =====================================================================
    # =====================================================================
# 4) AI 인사이트 요약
# =====================================================================
st.markdown("### 💡 AI 자동 인사이트")

insight = []

# 예산 증가 여부
if budget_col:
    last_year = df_filtered[year_col].max()
    prev_year = df_filtered[year_col].nlargest(2).iloc[1]

    last_budget = df_reshaped[df_reshaped[year_col] == last_year][budget_col].sum()
    prev_budget = df_reshaped[df_reshaped[year_col] == prev_year][budget_col].sum()

    if last_budget > prev_budget:
        insight.append(f"- 최근 **예산이 증가**하고 있습니다. (+{last_budget-prev_budget:,.1f} 억원)")
    else:
        insight.append(f"- 최근 **예산이 감소**하고 있습니다. ({last_budget-prev_budget:,.1f} 억원)")

# 과제당 평균 예산
if total_col:
    avg = df_filtered[budget_col].sum() / df_filtered[total_col].sum()
    insight.append(f"- 현재 **과제당 평균 예산은 약 {avg:,.1f} 억원**입니다.")

# 군집 분석 인사이트
if "군집" in ml_mode:
    insight.append("- 군집 분석 결과, 선택된 피처들의 패턴에 따라 연도가 군집별로 뚜렷하게 나뉩니다.")

# 분류 분석 인사이트
if "분류" in ml_mode:
    insight.append("- 분류 분석 모델은 최근 증감 패턴을 기반으로 증가/감소 여부를 예측합니다.")

if insight:
    st.write("\n".join(insight))
else:
    st.info("현재 표시할 인사이트가 없습니다.")

 