import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# =========================================================
# 1. 페이지 설정 및 디자인
# =========================================================
st.set_page_config(
    page_title="E-commerce 물류 운영 대시보드",
    page_icon="📦",
    layout="wide"
)

# 차트 공통 디자인
CHART_TEMPLATE = "plotly_white"
BLUE = "#3979C3"
NAVY = "#203A5F"
TEAL = "#2A9D8F"
ORANGE = "#E09F3E"
RED = "#D95D5D"
PURPLE = "#8064A2"
GRAY = "#8492A6"

st.markdown("""
<style>
    .block-container {
        padding-top: 1.7rem;
        padding-bottom: 2.5rem;
        max-width: 1500px;
    }
    [data-testid="stMetric"] {
        background: #F5F7FA;
        border: 1px solid #E6EAF0;
        padding: 16px 18px;
        border-radius: 12px;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.88rem;
        color: #596579;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.75rem;
        color: #203A5F;
    }
    div[data-testid="stTabs"] button {
        font-weight: 600;
        padding-top: 12px;
        padding-bottom: 12px;
    }
    .section-note {
        color: #687386;
        font-size: 0.82rem;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# 2. 데이터 불러오기
# =========================================================
@st.cache_data
def load_data():
    data = pd.read_csv(
        "E-commerce_Delivery_Shipping_Data_2026_cleaned_4th.csv"
    )
    data["order_date"] = pd.to_datetime(data["order_date"])
    return data


df = load_data()


# =========================================================
# 3. 공통 차트 함수
# =========================================================
def polish_chart(fig, height=360, show_legend=False):
    fig.update_layout(
        template=CHART_TEMPLATE,
        height=height,
        margin=dict(l=15, r=20, t=35, b=15),
        font=dict(family="Arial, sans-serif", size=12, color="#344054"),
        paper_bgcolor="white",
        plot_bgcolor="white",
        showlegend=show_legend,
        hoverlabel=dict(
            bgcolor="white",
            font_size=12,
            font_family="Arial"
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#E6EAF0",
        tickfont=dict(color="#596579"),
        tickformat=",.0f"
    )
    fig.update_yaxes(
        gridcolor="#EDF0F4",
        zeroline=False,
        tickfont=dict(color="#596579"),
        tickformat=",.0f"
    )
    return fig


def make_bar(data, x, y, color=BLUE, horizontal=False,
             text_format=None, height=350, x_title=None, y_title=None):
    if horizontal:
        fig = px.bar(
            data,
            x=x,
            y=y,
            orientation="h",
            text=x,
            color_discrete_sequence=[color]
        )
        fig.update_traces(
            texttemplate=text_format or "%{x:,.1f}",
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0
        )
    else:
        fig = px.bar(
            data,
            x=x,
            y=y,
            text=y,
            color_discrete_sequence=[color]
        )
        fig.update_traces(
            texttemplate=text_format or "%{y:,.1f}",
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0
        )
    fig.update_layout(
        xaxis_title=x_title,
        yaxis_title=y_title,
        uniformtext_minsize=9,
        uniformtext_mode="hide"
    )
    return polish_chart(fig, height=height)


def make_line(data, x, y, name, color=BLUE, y_title=None,
              percent=False, height=350):
    fig = px.line(
        data,
        x=x,
        y=y,
        markers=True,
        color_discrete_sequence=[color]
    )
    fig.update_traces(
        name=name,
        line=dict(width=3),
        marker=dict(size=7),
        hovertemplate="%{x}<br>" + name + ": %{y:,.1f}<extra></extra>"
    )
    fig.update_layout(yaxis_title=y_title)
    if percent:
        fig.update_yaxes(ticksuffix="%", tickformat=".1f", rangemode="tozero")
    return polish_chart(fig, height=height)


def format_table(data, percent_cols=None, money_cols=None,
                 number_cols=None, decimals=1):
    """표의 숫자 서식을 일괄 적용: 건수는 쉼표, 비율은 %, 금액은 USD."""
    styled = data.style
    formats = {}

    for col in data.columns:
        if col in (percent_cols or []):
            formats[col] = "{:,.1f}%"
        elif col in (money_cols or []):
            formats[col] = "${:,.2f}"
        elif col in (number_cols or []):
            formats[col] = "{:,.0f}"
        elif pd.api.types.is_integer_dtype(data[col]):
            formats[col] = "{:,.0f}"
        elif pd.api.types.is_float_dtype(data[col]):
            formats[col] = "{:,.2f}"

    if formats:
        styled = styled.format(formats, na_rep="-")
    return styled


def add_empty_message(data, message):
    if data.empty:
        st.info(message)
        return True
    return False


# =========================================================
# 4. 제목 및 공통 필터
# =========================================================
st.title("📦 E-commerce 물류 운영 대시보드")
st.caption("배송 운영 성과 · 비용 효율 · 배송 리스크 · 고객 영향 분석")

st.sidebar.header("분석 조건 설정")

min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()

start_date = st.sidebar.date_input(
    "주문 시작일",
    value=min_date,
    min_value=min_date,
    max_value=max_date
)
end_date = st.sidebar.date_input(
    "주문 종료일",
    value=max_date,
    min_value=min_date,
    max_value=max_date
)

warehouses = ["전체"] + sorted(df["warehouse_id"].dropna().unique().tolist())
selected_warehouse = st.sidebar.selectbox("창고 선택", warehouses)

carriers = ["전체"] + sorted(df["carrier"].dropna().unique().tolist())
selected_carrier = st.sidebar.selectbox("운송사 선택", carriers)

methods = ["전체"] + sorted(df["shipping_method"].dropna().unique().tolist())
selected_method = st.sidebar.selectbox("배송 방식 선택", methods)

weather_conditions = ["전체"] + sorted(
    df["weather_condition"].dropna().unique().tolist()
)
selected_weather = st.sidebar.selectbox("기상 조건 선택", weather_conditions)

if start_date > end_date:
    st.error("시작일은 종료일보다 늦을 수 없습니다.")
    st.stop()

filtered = df[
    (df["order_date"].dt.date >= start_date) &
    (df["order_date"].dt.date <= end_date)
].copy()

if selected_warehouse != "전체":
    filtered = filtered[filtered["warehouse_id"] == selected_warehouse]
if selected_carrier != "전체":
    filtered = filtered[filtered["carrier"] == selected_carrier]
if selected_method != "전체":
    filtered = filtered[filtered["shipping_method"] == selected_method]
if selected_weather != "전체":
    filtered = filtered[filtered["weather_condition"] == selected_weather]

delivered = filtered[filtered["delivery_completed"] == "Yes"].copy()
completed_count = len(delivered)
total_orders = len(filtered)

completion_rate = completed_count / total_orders * 100 if total_orders else 0
on_time_count = delivered["on_time_delivery"].eq("Yes").sum()
otd = on_time_count / completed_count * 100 if completed_count else 0
avg_shipping_cost = filtered["shipping_cost_usd"].mean()
not_completed = total_orders - completed_count

# 공통 기간 및 필터 요약
with st.expander("현재 적용된 분석 조건", expanded=False):
    st.write(
        f"**기간:** {start_date} ~ {end_date}　|　"
        f"**창고:** {selected_warehouse}　|　"
        f"**운송사:** {selected_carrier}　|　"
        f"**배송 방식:** {selected_method}　|　"
        f"**기상 조건:** {selected_weather}"
    )
    st.caption(f"현재 조건의 분석 대상은 총 {total_orders:,}건입니다.")

# 탭
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "① 운영 현황",
    "② 배송 성과",
    "③ 비용 효율",
    "④ 배송 리스크·고객 영향",
    "⑤ 종합 인사이트"
])


# =========================================================
# TAB 1. 운영 현황
# =========================================================
with tab1:
    st.subheader("운영 현황 요약")
    st.caption("전체 주문 규모와 배송 완료·정시 배송 현황을 확인합니다.")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("전체 주문", f"{total_orders:,}건")
    k2.metric("배송 완료율", f"{completion_rate:.1f}%")
    k3.metric("정시 배송률 (OTD)", f"{otd:.1f}%")
    k4.metric(
        "평균 운송비",
        f"${avg_shipping_cost:,.2f}" if pd.notna(avg_shipping_cost) else "-"
    )

    st.divider()

    left, right = st.columns([1.05, 1])

    with left:
        st.markdown("#### 주문 처리 현황")
        status_data = pd.DataFrame({
            "배송 상태": ["배송 완료", "미완료"],
            "주문 수": [completed_count, not_completed]
        })
        fig = px.pie(
            status_data,
            names="배송 상태",
            values="주문 수",
            hole=0.68,
            color="배송 상태",
            color_discrete_map={"배송 완료": TEAL, "미완료": ORANGE}
        )
        fig.update_traces(
            textposition="outside",
            texttemplate="%{label}<br>%{value:,}건",
            hovertemplate="%{label}: %{value:,}건 (%{percent})<extra></extra>"
        )
        fig.add_annotation(
            text=f"<b>{total_orders:,}</b><br><span style='font-size:12px'>전체 주문</span>",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=22, color=NAVY)
        )
        st.plotly_chart(polish_chart(fig, 330), use_container_width=True)

    with right:
        st.markdown("#### 월별 주문량 추이")
        if not add_empty_message(filtered, "선택한 조건에 주문 데이터가 없습니다."):
            monthly = filtered.copy()
            monthly["월"] = monthly["order_date"].dt.to_period("M").astype(str)
            monthly_orders = (
                monthly.groupby("월", as_index=False)["order_id"]
                .count().rename(columns={"order_id": "주문 수"})
            )
            fig = px.bar(
                monthly_orders, x="월", y="주문 수",
                text="주문 수", color_discrete_sequence=[BLUE]
            )
            fig.update_traces(
                texttemplate="%{text:,.0f}",
                textposition="outside",
                cliponaxis=False
            )
            st.plotly_chart(polish_chart(fig, 330), use_container_width=True)

    st.divider()
    st.markdown("#### 월별 운영 지표 추이")

    if not filtered.empty:
        monthly = filtered.copy()
        monthly["월"] = monthly["order_date"].dt.to_period("M").astype(str)

        monthly_summary = monthly.groupby("월").agg(
            주문수=("order_id", "count"),
            배송완료율=("delivery_completed", lambda x: x.eq("Yes").mean() * 100),
            평균배송비=("shipping_cost_usd", "mean")
        ).reset_index()

        monthly_delivered = delivered.copy()
        if not monthly_delivered.empty:
            monthly_delivered["월"] = (
                monthly_delivered["order_date"].dt.to_period("M").astype(str)
            )
            monthly_otd = (
                monthly_delivered.assign(
                    정시=monthly_delivered["on_time_delivery"].eq("Yes")
                )
                .groupby("월")["정시"].mean().mul(100)
                .rename("정시배송률")
                .reset_index()
            )
            monthly_summary = monthly_summary.merge(
                monthly_otd, on="월", how="left"
            )
        else:
            monthly_summary["정시배송률"] = pd.NA

        col1, col2 = st.columns(2)
        with col1:
            fig = px.line(
                monthly_summary, x="월", y="배송완료율",
                markers=True, color_discrete_sequence=[TEAL]
            )
            fig.update_traces(line=dict(width=3), marker=dict(size=8))
            fig.update_layout(yaxis_title="배송 완료율", xaxis_title="")
            fig.update_yaxes(ticksuffix="%", tickformat=".1f", rangemode="tozero")
            st.plotly_chart(polish_chart(fig, 320), use_container_width=True)

        with col2:
            fig = px.line(
                monthly_summary, x="월", y="평균배송비",
                markers=True, color_discrete_sequence=[ORANGE]
            )
            fig.update_traces(line=dict(width=3), marker=dict(size=8))
            fig.update_layout(yaxis_title="평균 배송비 (USD)", xaxis_title="")
            fig.update_yaxes(tickprefix="$", rangemode="tozero")
            st.plotly_chart(polish_chart(fig, 320), use_container_width=True)

        st.caption(
            "※ 배송 완료율은 전체 주문 기준이며, 월별 정시 배송률은 배송 완료 주문 기준입니다."
        )
    else:
        st.info("월별 운영 추이를 분석할 데이터가 없습니다.")


# =========================================================
# TAB 2. 배송 성과
# =========================================================
with tab2:
    st.subheader("배송 성과 비교")
    st.caption("운송사·배송 방식·창고별 배송 성과를 비교합니다.")

    if not delivered.empty:
        monthly = delivered.copy()
        monthly["월"] = monthly["order_date"].dt.to_period("M").astype(str)
        monthly_otd = (
            monthly.assign(정시=monthly["on_time_delivery"].eq("Yes"))
            .groupby("월")["정시"].mean().mul(100)
            .rename("정시 배송률").reset_index()
        )

        st.markdown("#### 월별 정시 배송률")
        fig = px.line(
            monthly_otd, x="월", y="정시 배송률",
            markers=True, color_discrete_sequence=[BLUE]
        )
        fig.update_traces(line=dict(width=3), marker=dict(size=8))
        fig.update_layout(xaxis_title="", yaxis_title="정시 배송률")
        fig.update_yaxes(ticksuffix="%", tickformat=".1f", rangemode="tozero")
        st.plotly_chart(polish_chart(fig, 330), use_container_width=True)

        # 운송사별 OTD
        carrier_otd = (
            delivered.assign(정시=delivered["on_time_delivery"].eq("Yes"))
            .groupby("carrier")
            .agg(정시배송률=("정시", "mean"), 배송완료건수=("order_id", "count"))
            .reset_index()
        )
        carrier_otd["정시배송률"] *= 100
        carrier_otd = carrier_otd.sort_values("정시배송률", ascending=True)

        # 배송 방식별 OTD
        method_otd = (
            delivered.assign(정시=delivered["on_time_delivery"].eq("Yes"))
            .groupby("shipping_method")
            .agg(정시배송률=("정시", "mean"), 배송완료건수=("order_id", "count"))
            .reset_index()
        )
        method_otd["정시배송률"] *= 100
        method_otd = method_otd.sort_values("정시배송률", ascending=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 운송사별 정시 배송률")
            fig = px.bar(
                carrier_otd, x="정시배송률", y="carrier",
                orientation="h", text="정시배송률",
                color="정시배송률",
                color_continuous_scale=["#F2B66D", "#3979C3"]
            )
            fig.update_traces(
                texttemplate="%{text:.1f}%",
                textposition="outside",
                cliponaxis=False
            )
            fig.update_layout(
                xaxis_title="정시 배송률 (%)",
                yaxis_title="",
                coloraxis_showscale=False
            )
            fig.update_xaxes(ticksuffix="%", tickformat=".1f", range=[0, 110])
            st.plotly_chart(polish_chart(fig, 350), use_container_width=True)

        with c2:
            st.markdown("#### 배송 방식별 정시 배송률")
            fig = px.bar(
                method_otd, x="정시배송률", y="shipping_method",
                orientation="h", text="정시배송률",
                color="정시배송률",
                color_continuous_scale=["#F2B66D", "#3979C3"]
            )
            fig.update_traces(
                texttemplate="%{text:.1f}%",
                textposition="outside",
                cliponaxis=False
            )
            fig.update_layout(
                xaxis_title="정시 배송률 (%)",
                yaxis_title="",
                coloraxis_showscale=False
            )
            fig.update_xaxes(ticksuffix="%", tickformat=".1f", range=[0, 110])
            st.plotly_chart(polish_chart(fig, 350), use_container_width=True)

    else:
        st.info("배송 성과를 비교할 배송 완료 데이터가 없습니다.")

    st.divider()
    st.markdown("#### 창고별 운영 성과")

    if not filtered.empty:
        warehouse_summary = (
            filtered.groupby("warehouse_id")
            .agg(
                전체주문=("order_id", "count"),
                배송완료=("delivery_completed", lambda x: x.eq("Yes").sum()),
                평균배송비=("shipping_cost_usd", "mean")
            )
        )

        warehouse_delivery = (
            delivered.groupby("warehouse_id")
            .agg(
                정시배송=("on_time_delivery", lambda x: x.eq("Yes").sum()),
                배송완료건수=("order_id", "count")
            )
        )

        warehouse_summary = warehouse_summary.join(
            warehouse_delivery, how="left"
        ).fillna({"정시배송": 0, "배송완료건수": 0})

        warehouse_summary["배송완료율(%)"] = (
            warehouse_summary["배송완료"] /
            warehouse_summary["전체주문"] * 100
        )
        warehouse_summary["정시배송률(%)"] = (
            warehouse_summary["정시배송"] /
            warehouse_summary["배송완료건수"].replace(0, pd.NA) * 100
        )

        warehouse_chart = (
            warehouse_summary.reset_index()
            .sort_values("정시배송률(%)", ascending=True)
        )

        fig = px.bar(
            warehouse_chart, x="정시배송률(%)", y="warehouse_id",
            orientation="h", text="정시배송률(%)",
            color="정시배송률(%)",
            color_continuous_scale=["#F2B66D", "#3979C3"]
        )
        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False
        )
        fig.update_layout(
            xaxis_title="정시 배송률 (%)",
            yaxis_title="",
            coloraxis_showscale=False
        )
        fig.update_xaxes(ticksuffix="%", tickformat=".1f", range=[0, 110])
        st.plotly_chart(polish_chart(fig, 330), use_container_width=True)

        warehouse_table = warehouse_summary[
            ["전체주문", "배송완료", "배송완료율(%)", "정시배송률(%)", "평균배송비"]
        ].rename(columns={
            "전체주문": "전체 주문(건)",
            "배송완료": "배송 완료(건)",
            "배송완료율(%)": "배송 완료율(%)",
            "정시배송률(%)": "정시 배송률(%)",
            "평균배송비": "평균 배송비(USD)"
        }).sort_values("정시 배송률(%)", ascending=False)

        st.dataframe(
            format_table(
                warehouse_table,
                percent_cols=["배송 완료율(%)", "정시 배송률(%)"],
                money_cols=["평균 배송비(USD)"],
                number_cols=["전체 주문(건)", "배송 완료(건)"]
            ),
            use_container_width=True
        )
    else:
        st.info("창고별 비교를 위한 데이터가 없습니다.")

    st.divider()
    st.markdown("#### 배송 방식별 상세 성과")

    if not filtered.empty:
        method_summary = (
            filtered.groupby("shipping_method")
            .agg(
                전체주문=("order_id", "count"),
                배송완료=("delivery_completed", lambda x: x.eq("Yes").sum()),
                평균배송비=("shipping_cost_usd", "mean")
            )
        )
        method_delivery = (
            delivered.groupby("shipping_method")
            .agg(
                정시배송=("on_time_delivery", lambda x: x.eq("Yes").sum()),
                배송완료건수=("order_id", "count")
            )
        )
        method_summary = method_summary.join(method_delivery, how="left")
        method_summary[["정시배송", "배송완료건수"]] = (
            method_summary[["정시배송", "배송완료건수"]].fillna(0)
        )
        method_summary["배송완료율(%)"] = (
            method_summary["배송완료"] / method_summary["전체주문"] * 100
        )
        method_summary["정시배송률(%)"] = (
            method_summary["정시배송"] /
            method_summary["배송완료건수"].replace(0, pd.NA) * 100
        )

        method_table = method_summary[
            ["전체주문", "배송완료", "배송완료율(%)", "정시배송률(%)", "평균배송비"]
        ].rename(columns={
            "전체주문": "전체 주문(건)",
            "배송완료": "배송 완료(건)",
            "배송완료율(%)": "배송 완료율(%)",
            "정시배송률(%)": "정시 배송률(%)",
            "평균배송비": "평균 배송비(USD)"
        }).sort_values("정시 배송률(%)", ascending=False)

        st.dataframe(
            format_table(
                method_table,
                percent_cols=["배송 완료율(%)", "정시 배송률(%)"],
                money_cols=["평균 배송비(USD)"],
                number_cols=["전체 주문(건)", "배송 완료(건)"]
            ),
            use_container_width=True
        )
    else:
        st.info("배송 방식별 비교를 위한 데이터가 없습니다.")


# =========================================================
# TAB 3. 비용 효율
# =========================================================
with tab3:
    st.subheader("배송 비용 효율 분석")
    st.caption("배송 방식과 운송사별 평균 비용을 비교하고, 비용과 정시 배송률을 함께 살펴봅니다.")

    if not filtered.empty:
        method_cost = (
            filtered.groupby("shipping_method", as_index=False)
            .agg(평균배송비=("shipping_cost_usd", "mean"),
                 주문건수=("order_id", "count"))
            .sort_values("평균배송비", ascending=True)
        )
        carrier_cost = (
            filtered.groupby("carrier", as_index=False)
            .agg(평균배송비=("shipping_cost_usd", "mean"),
                 주문건수=("order_id", "count"))
            .sort_values("평균배송비", ascending=True)
        )

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 배송 방식별 평균 배송비")
            fig = px.bar(
                method_cost, x="평균배송비", y="shipping_method",
                orientation="h", text="평균배송비",
                color_discrete_sequence=[ORANGE]
            )
            fig.update_traces(
                texttemplate="$%{text:,.2f}",
                textposition="outside",
                cliponaxis=False
            )
            fig.update_layout(xaxis_title="평균 배송비 (USD)", yaxis_title="")
            fig.update_xaxes(tickprefix="$")
            st.plotly_chart(polish_chart(fig, 350), use_container_width=True)

        with c2:
            st.markdown("#### 운송사별 평균 배송비")
            fig = px.bar(
                carrier_cost, x="평균배송비", y="carrier",
                orientation="h", text="평균배송비",
                color_discrete_sequence=[PURPLE]
            )
            fig.update_traces(
                texttemplate="$%{text:,.2f}",
                textposition="outside",
                cliponaxis=False
            )
            fig.update_layout(xaxis_title="평균 배송비 (USD)", yaxis_title="")
            fig.update_xaxes(tickprefix="$")
            st.plotly_chart(polish_chart(fig, 350), use_container_width=True)

        st.divider()
        st.markdown("#### 운송사별 비용 대비 배송 성과")
        st.caption(
            "각 점은 운송사를 의미합니다. 오른쪽일수록 평균 배송비가 높고, "
            "위쪽일수록 정시 배송률이 높습니다."
        )

        if not delivered.empty:
            carrier_perf = (
                delivered.assign(
                    정시=delivered["on_time_delivery"].eq("Yes")
                )
                .groupby("carrier")
                .agg(
                    정시배송률=("정시", "mean"),
                    배송완료건수=("order_id", "count")
                )
                .reset_index()
            )
            carrier_perf["정시배송률"] *= 100
            carrier_perf = carrier_perf.merge(
                carrier_cost, on="carrier", how="left"
            )

            fig = px.scatter(
                carrier_perf,
                x="평균배송비",
                y="정시배송률",
                size="배송완료건수",
                color="carrier",
                text="carrier",
                hover_data={
                    "평균배송비": ":.2f",
                    "정시배송률": ":.1f",
                    "배송완료건수": ":,.0f"
                },
                size_max=32
            )
            fig.update_traces(
                textposition="top center",
                marker=dict(line=dict(width=1, color="white"))
            )
            fig.update_layout(
                xaxis_title="평균 배송비 (USD)",
                yaxis_title="정시 배송률 (%)"
            )
            fig.update_xaxes(tickprefix="$")
            fig.update_yaxes(ticksuffix="%", tickformat=".1f")
            st.plotly_chart(
                polish_chart(fig, 440, show_legend=True),
                use_container_width=True
            )

        else:
            st.info("운송사별 배송 성과를 비교할 완료 주문이 없습니다.")

        st.divider()
        st.markdown("#### 운송사별 비용 및 배송 성과 상세")

        carrier_summary = (
            filtered.groupby("carrier")
            .agg(
                전체주문=("order_id", "count"),
                평균배송비=("shipping_cost_usd", "mean")
            )
        )

        if not delivered.empty:
            carrier_delivery = (
                delivered.groupby("carrier")
                .agg(
                    배송완료=("order_id", "count"),
                    정시배송=("on_time_delivery", lambda x: x.eq("Yes").sum())
                )
            )
            carrier_summary = carrier_summary.join(
                carrier_delivery, how="left"
            )
        else:
            carrier_summary["배송완료"] = 0
            carrier_summary["정시배송"] = 0

        carrier_summary[["배송완료", "정시배송"]] = (
            carrier_summary[["배송완료", "정시배송"]].fillna(0)
        )
        carrier_summary["정시배송률(%)"] = (
            carrier_summary["정시배송"] /
            carrier_summary["배송완료"].replace(0, pd.NA) * 100
        )

        carrier_table = carrier_summary[
            ["전체주문", "배송완료", "평균배송비", "정시배송률(%)"]
        ].rename(columns={
            "전체주문": "전체 주문(건)",
            "배송완료": "배송 완료(건)",
            "평균배송비": "평균 배송비(USD)",
            "정시배송률(%)": "정시 배송률(%)"
        }).sort_values("정시 배송률(%)", ascending=False)

        st.dataframe(
            format_table(
                carrier_table,
                percent_cols=["정시 배송률(%)"],
                money_cols=["평균 배송비(USD)"],
                number_cols=["전체 주문(건)", "배송 완료(건)"]
            ),
            use_container_width=True
        )
        st.caption(
            "※ 평균 배송비는 전체 주문 기준이며, 정시 배송률은 배송 완료 주문 기준입니다."
        )

    else:
        st.info("비용 효율을 분석할 주문 데이터가 없습니다.")


# =========================================================
# TAB 4. 배송 리스크 및 고객 영향
# =========================================================
with tab4:
    st.subheader("배송 리스크 및 고객 영향")
    st.caption("기상 조건에 따른 배송 성과 차이와 배송 지연 이후의 고객 영향을 확인합니다.")

    if not filtered.empty:
        weather_summary = (
            filtered.groupby("weather_condition")
            .agg(전체주문=("order_id", "count"))
        )

        if not delivered.empty:
            weather_delivery = (
                delivered.groupby("weather_condition")
                .agg(
                    배송완료=("order_id", "count"),
                    정시배송=("on_time_delivery", lambda x: x.eq("Yes").sum())
                )
            )
            weather_summary = weather_summary.join(
                weather_delivery, how="left"
            )
        else:
            weather_summary["배송완료"] = 0
            weather_summary["정시배송"] = 0

        weather_summary[["배송완료", "정시배송"]] = (
            weather_summary[["배송완료", "정시배송"]].fillna(0)
        )
        weather_summary["정시배송률(%)"] = (
            weather_summary["정시배송"] /
            weather_summary["배송완료"].replace(0, pd.NA) * 100
        )

        late_delivered = delivered[
            delivered["on_time_delivery"] == "No"
        ].copy()

        if not late_delivered.empty:
            weather_delay = (
                late_delivered.groupby("weather_condition")[
                    "delivery_delay_days"
                ].mean().rename("평균지연일수")
            )
            weather_summary = weather_summary.join(
                weather_delay, how="left"
            )
        else:
            weather_summary["평균지연일수"] = pd.NA

        st.markdown("#### 기상 조건별 배송 리스크")

        weather_chart = (
            weather_summary.reset_index()
            .sort_values("정시배송률(%)", ascending=True)
        )

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("##### 기상 조건별 정시 배송률")
            fig = px.bar(
                weather_chart,
                x="정시배송률(%)",
                y="weather_condition",
                orientation="h",
                text="정시배송률(%)",
                color="정시배송률(%)",
                color_continuous_scale=["#D95D5D", "#E9B44C", "#2A9D8F"]
            )
            fig.update_traces(
                texttemplate="%{text:.1f}%",
                textposition="outside",
                cliponaxis=False
            )
            fig.update_layout(
                xaxis_title="정시 배송률 (%)",
                yaxis_title="",
                coloraxis_showscale=False
            )
            fig.update_xaxes(ticksuffix="%", tickformat=".1f", range=[0, 110])
            st.plotly_chart(polish_chart(fig, 350), use_container_width=True)

        with c2:
            st.markdown("##### 기상 조건별 평균 지연 일수")
            delay_chart = weather_chart.dropna(subset=["평균지연일수"])
            if not delay_chart.empty:
                fig = px.bar(
                    delay_chart,
                    x="평균지연일수",
                    y="weather_condition",
                    orientation="h",
                    text="평균지연일수",
                    color_discrete_sequence=[RED]
                )
                fig.update_traces(
                    texttemplate="%{text:.2f}일",
                    textposition="outside",
                    cliponaxis=False
                )
                fig.update_layout(
                    xaxis_title="평균 지연 일수",
                    yaxis_title=""
                )
                st.plotly_chart(polish_chart(fig, 350), use_container_width=True)
            else:
                st.info("비교할 지연 배송 데이터가 없습니다.")

        weather_table = weather_summary[
            ["전체주문", "배송완료", "정시배송률(%)", "평균지연일수"]
        ].rename(columns={
            "전체주문": "전체 주문(건)",
            "배송완료": "배송 완료(건)",
            "정시배송률(%)": "정시 배송률(%)",
            "평균지연일수": "평균 지연 일수"
        })
        st.dataframe(
            format_table(
                weather_table,
                percent_cols=["정시 배송률(%)"],
                number_cols=["전체 주문(건)", "배송 완료(건)"]
            ).format({"평균 지연 일수": "{:,.2f}일"}, subset=["평균 지연 일수"], na_rep="-"),
            use_container_width=True
        )
        st.caption(
            "※ 정시 배송률은 배송 완료 주문 기준이며, 평균 지연 일수는 지연 배송이 완료된 주문만을 기준으로 합니다."
        )

    else:
        st.info("기상 조건별 분석을 위한 데이터가 없습니다.")

    st.divider()
    st.markdown("#### 배송 상태별 반품률")

    if not filtered.empty:
        status_return = (
            filtered.groupby("delivery_status")
            .agg(
                전체주문=("order_id", "count"),
                반품요청=("return_requested", lambda x: x.eq("Yes").sum())
            )
        )
        status_return["반품률(%)"] = (
            status_return["반품요청"] / status_return["전체주문"] * 100
        )
        status_chart = (
            status_return.reset_index()
            .sort_values("반품률(%)", ascending=True)
        )

        fig = px.bar(
            status_chart,
            x="반품률(%)",
            y="delivery_status",
            orientation="h",
            text="반품률(%)",
            color_discrete_sequence=[PURPLE]
        )
        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False
        )
        fig.update_layout(xaxis_title="반품률 (%)", yaxis_title="")
        fig.update_xaxes(ticksuffix="%", tickformat=".1f")
        st.plotly_chart(polish_chart(fig, 330), use_container_width=True)

        status_table = status_return.rename(columns={
            "전체주문": "전체 주문(건)",
            "반품요청": "반품 요청(건)",
            "반품률(%)": "반품률(%)"
        })
        st.dataframe(
            format_table(
                status_table,
                percent_cols=["반품률(%)"],
                number_cols=["전체 주문(건)", "반품 요청(건)"]
            ),
            use_container_width=True
        )

    st.divider()
    st.markdown("#### 정시 배송 여부별 고객 영향")

    completed_orders = filtered[
        filtered["on_time_delivery"].isin(["Yes", "No"])
    ].copy()

    if not completed_orders.empty:
        delivery_return = (
            completed_orders.groupby("on_time_delivery")
            .agg(
                전체주문=("order_id", "count"),
                반품요청=("return_requested", lambda x: x.eq("Yes").sum()),
                반품률=("return_requested", lambda x: x.eq("Yes").mean() * 100),
                평균평점=("customer_rating", "mean")
            )
            .reindex(["Yes", "No"])
        )
        delivery_return.index = ["정시 배송", "지연 배송"]

        c1, c2 = st.columns(2)

        with c1:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=delivery_return.index,
                y=delivery_return["반품률"],
                name="반품률",
                marker_color=[TEAL, RED],
                text=delivery_return["반품률"],
                texttemplate="%{text:.1f}%",
                textposition="outside"
            ))
            fig.update_layout(
                yaxis_title="반품률 (%)",
                xaxis_title="",
                showlegend=False
            )
            fig.update_yaxes(ticksuffix="%", tickformat=".1f")
            st.plotly_chart(polish_chart(fig, 320), use_container_width=True)

        with c2:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=delivery_return.index,
                y=delivery_return["평균평점"],
                marker_color=[TEAL, RED],
                text=delivery_return["평균평점"],
                texttemplate="%{text:.2f}점",
                textposition="outside"
            ))
            fig.update_layout(
                yaxis_title="평균 고객 평점",
                xaxis_title="",
                showlegend=False
            )
            fig.update_yaxes(range=[0, 5.5])
            st.plotly_chart(polish_chart(fig, 320), use_container_width=True)

        impact_table = delivery_return.rename(columns={
            "전체주문": "주문 수(건)",
            "반품요청": "반품 요청(건)",
            "반품률": "반품률(%)",
            "평균평점": "평균 고객 평점"
        })
        st.dataframe(
            format_table(
                impact_table,
                percent_cols=["반품률(%)"],
                number_cols=["주문 수(건)", "반품 요청(건)"]
            ).format({"평균 고객 평점": "{:,.2f}점"}, subset=["평균 고객 평점"], na_rep="-"),
            use_container_width=True
        )

        st.caption(
            "※ 배송 지연과 반품 및 평점의 관계는 통계적 연관성을 확인하는 것이며, 인과관계를 의미하지 않습니다."
        )
    else:
        st.info("비교할 배송 완료 데이터가 없습니다.")

    st.divider()
    st.markdown("#### 반품 사유별 건수")

    returned_orders = filtered[filtered["return_requested"] == "Yes"].copy()

    if not returned_orders.empty:
        reason_counts = (
            returned_orders["return_reason"]
            .value_counts()
            .rename_axis("반품 사유")
            .reset_index(name="반품 건수")
            .sort_values("반품 건수", ascending=True)
        )

        fig = px.bar(
            reason_counts,
            x="반품 건수",
            y="반품 사유",
            orientation="h",
            text="반품 건수",
            color_discrete_sequence=[ORANGE]
        )
        fig.update_traces(
            texttemplate="%{text:,}건",
            textposition="outside",
            cliponaxis=False
        )
        fig.update_layout(xaxis_title="반품 건수", yaxis_title="")
        st.plotly_chart(polish_chart(fig, 350), use_container_width=True)

        reason_table = reason_counts.sort_values(
            "반품 건수", ascending=False
        )
        st.dataframe(
            format_table(reason_table, number_cols=["반품 건수"]),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("선택한 조건에 반품 요청 데이터가 없습니다.")


# =========================================================
# TAB 5. 종합 인사이트
# =========================================================
with tab5:
    st.subheader("종합 인사이트 및 운영 개선 방향")
    st.caption(
        "현재 필터 조건의 데이터를 바탕으로 주요 문제와 실행 과제를 정리합니다. "
        "수치는 관찰 결과이며, 원인 판단은 추가 검증이 필요합니다."
    )

    if not filtered.empty:
        completed_data = filtered[
            filtered["delivery_completed"] == "Yes"
        ].copy()
        total_count = len(filtered)
        completed_count = len(completed_data)
        completion_rate_insight = completed_count / total_count * 100 if total_count else 0
        on_time_rate = (
            completed_data["on_time_delivery"].eq("Yes").mean() * 100
            if completed_count else 0
        )
        return_rate = filtered["return_requested"].eq("Yes").mean() * 100
        avg_cost = filtered["shipping_cost_usd"].mean()

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("전체 주문", f"{total_count:,}건")
        k2.metric("배송 완료율", f"{completion_rate_insight:.1f}%")
        k3.metric("정시 배송률", f"{on_time_rate:.1f}%")
        k4.metric("반품 요청률", f"{return_rate:.1f}%")

        st.caption(
            f"분석 대상 {total_count:,}건 · 배송 완료 {completed_count:,}건 · "
            f"평균 배송비 ${avg_cost:,.2f}"
        )
        st.divider()

        # 핵심 관찰 결과
        st.markdown("#### 핵심 관찰 결과")
        obs1, obs2, obs3 = st.columns(3)

        if not completed_data.empty:
            weather_obs = (
                completed_data.assign(
                    정시=completed_data["on_time_delivery"].eq("Yes")
                )
                .groupby("weather_condition")
                .agg(정시배송률=("정시", "mean"), 완료건수=("order_id", "count"))
            )
            weather_obs = weather_obs[weather_obs["완료건수"] > 0]
        else:
            weather_obs = pd.DataFrame()

        with obs1:
            if not weather_obs.empty:
                worst_weather = weather_obs["정시배송률"].idxmin()
                worst_weather_rate = weather_obs.loc[worst_weather, "정시배송률"] * 100
                st.metric(
                    "정시 배송률 최저 기상 조건",
                    str(worst_weather),
                    f"{worst_weather_rate:.1f}%"
                )
            else:
                st.metric("기상별 배송 성과", "데이터 부족")

        with obs2:
            if not completed_data.empty:
                carrier_obs = (
                    completed_data.assign(
                        정시=completed_data["on_time_delivery"].eq("Yes")
                    )
                    .groupby("carrier")
                    .agg(정시배송률=("정시", "mean"), 완료건수=("order_id", "count"))
                )
                carrier_obs = carrier_obs[carrier_obs["완료건수"] > 0]
                if not carrier_obs.empty:
                    best_name = carrier_obs["정시배송률"].idxmax()
                    st.metric(
                        "단순 집계 기준 OTD 최고 운송사",
                        str(best_name),
                        f"{carrier_obs.loc[best_name, '정시배송률'] * 100:.1f}%"
                    )
                else:
                    st.metric("운송사별 배송 성과", "데이터 부족")
            else:
                st.metric("운송사별 배송 성과", "데이터 부족")

        with obs3:
            completed_customer = completed_data[
                completed_data["on_time_delivery"].isin(["Yes", "No"])
            ]
            if not completed_customer.empty:
                impact_obs = completed_customer.groupby("on_time_delivery").agg(
                    반품률=("return_requested", lambda x: x.eq("Yes").mean() * 100),
                    평균평점=("customer_rating", "mean")
                )
                if {"Yes", "No"}.issubset(impact_obs.index):
                    gap = impact_obs.loc["No", "반품률"] - impact_obs.loc["Yes", "반품률"]
                    st.metric("지연·정시 배송 반품률 차이", f"{gap:+.1f}%p")
                else:
                    st.metric("배송별 반품률 비교", "그룹 부족")
            else:
                st.metric("배송별 반품률 비교", "데이터 부족")

        st.caption(
            "운송사 최고 OTD는 배송 조건을 통제하지 않은 단순 집계입니다. "
            "운송사 우열이나 배정 권고로 직접 해석하지 않습니다."
        )
        st.divider()

        # 고객 영향 요약 테이블
        st.markdown("#### 배송 지연과 고객 영향")
        completed_customer = completed_data[
            completed_data["on_time_delivery"].isin(["Yes", "No"])
        ].copy()
        if not completed_customer.empty:
            customer_impact = (
                completed_customer.groupby("on_time_delivery")
                .agg(
                    주문건수=("order_id", "count"),
                    반품률=("return_requested", lambda x: x.eq("Yes").mean() * 100),
                    평균평점=("customer_rating", "mean")
                )
                .reindex(["Yes", "No"])
            )
            customer_impact.index = ["정시 배송", "지연 배송"]
            impact_display = customer_impact.rename(columns={
                "주문건수": "주문 수(건)",
                "반품률": "반품률(%)",
                "평균평점": "평균 고객 평점"
            })
            st.dataframe(
                format_table(
                    impact_display,
                    percent_cols=["반품률(%)"],
                    number_cols=["주문 수(건)"]
                ).format({"평균 고객 평점": "{:,.2f}점"}, subset=["평균 고객 평점"], na_rep="-"),
                use_container_width=True
            )
            if {"정시 배송", "지연 배송"}.issubset(customer_impact.index):
                ontime_return = customer_impact.loc["정시 배송", "반품률"]
                delayed_return = customer_impact.loc["지연 배송", "반품률"]
                ontime_rating = customer_impact.loc["정시 배송", "평균평점"]
                delayed_rating = customer_impact.loc["지연 배송", "평균평점"]
                if pd.notna(ontime_return) and pd.notna(delayed_return):
                    st.info(
                        f"지연 배송 그룹의 반품률은 {delayed_return:.1f}%, "
                        f"정시 배송 그룹은 {ontime_return:.1f}%입니다. "
                        f"차이는 {delayed_return - ontime_return:+.1f}%p입니다. "
                        "이는 관찰된 연관성이며 지연이 반품을 유발했다고 단정할 수 없습니다."
                    )
                if pd.notna(ontime_rating) and pd.notna(delayed_rating):
                    st.caption(
                        f"고객 평점: 정시 배송 {ontime_rating:.2f}점 / "
                        f"지연 배송 {delayed_rating:.2f}점"
                    )
        else:
            st.info("배송 완료 주문이 없어 고객 영향 비교가 어렵습니다.")

        st.divider()
        st.markdown("#### 운송사 비용·성과 비교")
        st.caption(
            "단순 평균만으로 운송사를 선정하지 않도록 배송 방식·창고·기상 조건이 "
            "같은 그룹 안에서 운송사별 결과를 비교합니다."
        )

        # 조건 조합별 운송사 비교: 같은 배송 방식/창고/기상 조건 내에서만 비교
        matched_source = filtered[
            ["carrier", "shipping_method", "warehouse_id", "weather_condition",
             "shipping_cost_usd", "order_id"]
        ].copy()
        matched_source = matched_source.merge(
            completed_data[["order_id", "on_time_delivery"]],
            on="order_id", how="left"
        )
        matched_rows = []
        group_cols = ["shipping_method", "warehouse_id", "weather_condition"]
        for keys, group in matched_source.groupby(group_cols, dropna=False):
            carriers_in_group = group["carrier"].dropna().nunique()
            if carriers_in_group < 2:
                continue
            for carrier_name, cg in group.groupby("carrier", dropna=False):
                delivered_group = cg[cg["on_time_delivery"].isin(["Yes", "No"])]
                if len(cg) < 5 or delivered_group.empty:
                    continue
                matched_rows.append({
                    "배송 방식": keys[0],
                    "창고": keys[1],
                    "기상 조건": keys[2],
                    "운송사": carrier_name,
                    "주문 수(건)": len(cg),
                    "배송 완료(건)": len(delivered_group),
                    "평균 배송비(USD)": cg["shipping_cost_usd"].mean(),
                    "정시 배송률(%)": delivered_group["on_time_delivery"].eq("Yes").mean() * 100
                })

        matched_df = pd.DataFrame(matched_rows)
        if not matched_df.empty:
            st.dataframe(
                format_table(
                    matched_df,
                    percent_cols=["정시 배송률(%)"],
                    money_cols=["평균 배송비(USD)"],
                    number_cols=["주문 수(건)", "배송 완료(건)"]
                ),
                use_container_width=True,
                hide_index=True
            )
            st.caption(
                f"비교 가능한 조건 조합에서 {len(matched_df):,}개 운송사-조건 행을 확인했습니다. "
                "각 조합은 주문 5건 이상인 운송사만 표시했습니다. 표본 수가 작거나 "
                "조건 조합이 제한적일 수 있으므로 실제 배정 전 추가 검증이 필요합니다."
            )
        else:
            st.info(
                "동일한 배송 방식·창고·기상 조건 안에서 비교 가능한 운송사 조합이 "
                "충분하지 않습니다. 필터를 넓히거나 더 많은 기간의 데이터를 확보해 주세요."
            )

        st.divider()

        # 실행 중심 카드
        st.markdown("#### 운영 개선 방향")
        st.caption(
            "각 과제는 데이터에서 확인된 현상, 실행할 조치, 이후 관리할 KPI 순서로 구성했습니다. "
            "우선순위는 분석 결과를 바탕으로 한 운영 제안입니다."
        )

        # 1. 지연 주문 고객 영향
        if not completed_customer.empty and {"Yes", "No"}.issubset(
            set(completed_customer["on_time_delivery"].dropna().unique())
        ):
            impact_groups = completed_customer.groupby("on_time_delivery").agg(
                반품률=("return_requested", lambda x: x.eq("Yes").mean() * 100),
                평점=("customer_rating", "mean"),
                건수=("order_id", "count")
            )
            ontime_rr = impact_groups.loc["Yes", "반품률"]
            delayed_rr = impact_groups.loc["No", "반품률"]
            ontime_score = impact_groups.loc["Yes", "평점"]
            delayed_score = impact_groups.loc["No", "평점"]
            evidence1 = (
                f"지연 배송 반품률 {delayed_rr:.1f}% vs 정시 배송 {ontime_rr:.1f}% "
                f"({delayed_rr - ontime_rr:+.1f}%p). "
                f"평점은 지연 {delayed_score:.2f}점, 정시 {ontime_score:.2f}점."
            )
        else:
            evidence1 = "현재 필터 조건에서는 정시·지연 배송 그룹을 모두 비교할 수 없습니다."

        with st.container(border=True):
            c1, c2 = st.columns([1, 5])
            with c1:
                st.markdown("### 01")
                st.markdown("**최우선**")
            with c2:
                st.markdown("**지연 주문의 고객 영향 관리**")
                st.markdown(f"**데이터 근거**  \n{evidence1}")
                st.markdown(
                    "**실행 과제**  \n"
                    "지연 예상·확정 주문을 별도 관리 대상으로 분류하고, 고객 안내 시점과 "
                    "배송 상태 갱신 기준을 정합니다. 지연 주문의 반품 사유를 확인해 "
                    "배송 문제와 상품·포장 문제를 구분합니다."
                )
                st.caption("관리 KPI: 지연 배송률 · 지연 그룹 반품률 · 지연 그룹 고객 평점")

        # 2. 운송사 비용/OTD 및 조건 일치 비교
        if not matched_df.empty:
            best_matched = (
                matched_df.sort_values(
                    ["정시 배송률(%)", "평균 배송비(USD)"],
                    ascending=[False, True]
                ).iloc[0]
            )
            evidence2 = (
                f"조건 일치 비교에서 가장 높은 정시 배송률을 보인 행은 "
                f"{best_matched['운송사']} / {best_matched['배송 방식']} / "
                f"{best_matched['창고']} / {best_matched['기상 조건']}이며, "
                f"정시 배송률 {best_matched['정시 배송률(%)']:.1f}%, "
                f"평균 배송비 ${best_matched['평균 배송비(USD)']:,.2f}입니다."
            )
        else:
            evidence2 = "동일 배송 조건에서 운송사 간 비교 가능한 조합이 충분하지 않습니다."

        with st.container(border=True):
            c1, c2 = st.columns([1, 5])
            with c1:
                st.markdown("### 02")
                st.markdown("**높음**")
            with c2:
                st.markdown("**운송사 배정 최적화**")
                st.markdown(f"**데이터 근거**  \n{evidence2}")
                st.markdown(
                    "**실행 과제**  \n"
                    "동일한 배송 방식·창고·기상 조건에서 운송사별 비용과 정시 배송률을 "
                    "비교합니다. 성과가 양호한 운송사는 소규모 물량으로 시범 배정한 뒤 "
                    "결과를 확인하고 배정 비중을 조정합니다. 최저가만으로 선정하지 않습니다."
                )
                st.caption("관리 KPI: 조건별 평균 배송비 · 조건별 정시 배송률 · 운송사별 지연률")

        # 3. 기상 대응
        if not weather_obs.empty:
            w_name = weather_obs["정시배송률"].idxmin()
            w_rate = weather_obs.loc[w_name, "정시배송률"] * 100
            w_count = int(weather_obs.loc[w_name, "완료건수"])
            evidence3 = (
                f"정시 배송률이 가장 낮은 조건은 {w_name}({w_rate:.1f}%)이며, "
                f"배송 완료 {w_count:,}건 기준입니다."
            )
        else:
            evidence3 = "기상 조건별 배송 완료 성과를 비교할 데이터가 부족합니다."

        with st.container(border=True):
            c1, c2 = st.columns([1, 5])
            with c1:
                st.markdown("### 03")
                st.markdown("**높음**")
            with c2:
                st.markdown("**기상 악화 사전 대응**")
                st.markdown(f"**데이터 근거**  \n{evidence3}")
                st.markdown(
                    "**실행 과제**  \n"
                    "기상 악화 예보 시 배송사별 운행 가능 여부와 예정 물량을 사전에 확인합니다. "
                    "지연 가능성이 높은 주문은 출고 전 안내하고, 실제 지연 발생 시 고객 안내 "
                    "시점을 표준화합니다."
                )
                st.caption("관리 KPI: 기상 조건별 정시 배송률 · 평균 지연 일수 · 사전 안내 대상 비율")

        # 4. 배송 방식 비용과 서비스 수준
        method_stats = (
            filtered.groupby("shipping_method")
            .agg(주문건수=("order_id", "count"), 평균배송비=("shipping_cost_usd", "mean"))
        )
        method_completed_stats = (
            completed_data.assign(정시=completed_data["on_time_delivery"].eq("Yes"))
            .groupby("shipping_method")
            .agg(정시배송률=("정시", "mean"), 완료건수=("order_id", "count"))
        )
        method_stats = method_stats.join(method_completed_stats, how="left")
        if not method_stats.empty:
            low_method = method_stats["평균배송비"].idxmin()
            high_method = method_stats["평균배송비"].idxmax()
            low_cost = method_stats.loc[low_method, "평균배송비"]
            high_cost = method_stats.loc[high_method, "평균배송비"]
            evidence4 = (
                f"평균 배송비 최저 방식은 {low_method}(${low_cost:,.2f}), "
                f"최고 방식은 {high_method}(${high_cost:,.2f})입니다."
            )
        else:
            evidence4 = "배송 방식별 비교 데이터가 없습니다."

        with st.container(border=True):
            c1, c2 = st.columns([1, 5])
            with c1:
                st.markdown("### 04")
                st.markdown("**관리**")
            with c2:
                st.markdown("**배송 방식별 비용·서비스 수준 관리**")
                st.markdown(f"**데이터 근거**  \n{evidence4}")
                st.markdown(
                    "**실행 과제**  \n"
                    "모든 주문을 저비용 배송으로 전환하지 않고, 약속 납기와 주문 긴급도에 "
                    "따라 배송 방식을 구분합니다. 여유 납기 주문과 납기 민감 주문을 나눠 "
                    "각 그룹의 배송비와 정시 배송률을 함께 추적합니다."
                )
                st.caption("관리 KPI: 배송 방식별 평균 배송비 · 정시 배송률 · 약속 납기 준수율")

        # 5. 반품 상위 사유 기반 점검
        returned_orders = filtered[filtered["return_requested"] == "Yes"].copy()
        if not returned_orders.empty:
            reasons = returned_orders["return_reason"].dropna().value_counts()
            if not reasons.empty:
                top_reason = reasons.index[0]
                top_count = int(reasons.iloc[0])
                top_share = top_count / len(returned_orders) * 100
                reason_actions = {
                    "Damaged Package": "포장 자재·완충재와 운송 중 파손 발생 구간을 점검합니다.",
                    "Product Defect": "출고 전 검수 불량 유형과 공급처·상품군별 집중 여부를 확인합니다.",
                    "Late Delivery": "배송 약속일 산정, 운송사 인계 구간, 고객 안내 시점을 점검합니다.",
                    "Wrong Item": "피킹·패킹 단계의 상품 코드와 주문 정보 대조 절차를 점검합니다.",
                    "Not as Described": "상품 상세 정보와 실제 출고 상품의 사양·이미지 일치 여부를 확인합니다.",
                    "Changed Mind": "구매 전 정보 제공과 상품 기대치 관리가 필요한지 확인합니다."
                }
                reason_action = reason_actions.get(
                    top_reason,
                    "해당 사유가 특정 상품군·창고·배송 방식에 집중되는지 추가 확인합니다."
                )
                with st.container(border=True):
                    c1, c2 = st.columns([1, 5])
                    with c1:
                        st.markdown("### 05")
                        st.markdown("**점검**")
                    with c2:
                        st.markdown("**주요 반품 사유에 따른 프로세스 점검**")
                        st.markdown(
                            f"**데이터 근거**  \n가장 많은 반품 사유는 {top_reason} "
                            f"({top_count:,}건, 전체 반품의 {top_share:.1f}%)입니다."
                        )
                        st.markdown(f"**실행 과제**  \n{reason_action}")
                        st.caption("관리 KPI: 주요 반품 사유별 건수·비중 · 상품군/창고별 반품률")

        st.divider()
        st.caption(
            "해석 유의사항: 모든 결과는 현재 필터 조건의 기술통계입니다. "
            "운송사 비교는 배송 방식·창고·기상 조건을 맞춘 그룹별 비교를 우선 참고하되, "
            "표본 규모와 약속 납기 등 추가 조건에 따라 결과가 달라질 수 있습니다. "
            "관찰된 차이를 인과관계로 단정하지 않습니다."
        )
    else:
        st.info("종합 인사이트를 도출할 데이터가 없습니다.")


# =========================================================
# 8. 분석 기준 안내
# =========================================================
st.divider()
st.caption("분석 기준")
st.caption("• OTD는 배송 완료 주문 중 정시에 배송된 주문의 비율입니다.")
st.caption("• 배송비 분석은 현재 선택한 조건의 전체 주문을 기준으로 계산합니다.")
st.caption("• 모든 KPI와 차트는 현재 선택한 분석 조건을 기준으로 계산됩니다.")
