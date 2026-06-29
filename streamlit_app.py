"""Streamlit frontend for the KALASHALA TS EAPCET College Predictor."""

from __future__ import annotations

import os
from io import StringIO
from typing import Any

import pandas as pd
import requests
import streamlit as st

API_BASE_URL = os.environ.get("API_BASE_URL", "http://127.0.0.1:5000")
REQUEST_TIMEOUT = 30

DISPLAY_COLUMNS = [
    "college_name",
    "college_code",
    "branch_name",
    "branch_code",
    "place",
    "district",
    "cutoff_rank",
    "fee",
    "gender",
    "category",
    "phase",
]

SORT_OPTIONS = {
    "Cutoff Rank (Low to High)": ("cutoff_rank", True),
    "Cutoff Rank (High to Low)": ("cutoff_rank", False),
    "College Name (A–Z)": ("college_name", True),
    "College Name (Z–A)": ("college_name", False),
    "Fee (Low to High)": ("fee", True),
    "Fee (High to Low)": ("fee", False),
}


def configure_page() -> None:
    st.set_page_config(
        page_title="Kalashala – TS EAPCET College Predictor",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def fetch_options() -> dict[str, list[str]] | None:
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/options",
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Unable to load form options from the API: {exc}")
        return None


def fetch_health() -> bool:
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/health",
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        return response.json().get("status") == "UP"
    except requests.RequestException:
        return False


def call_predict(payload: dict[str, Any]) -> tuple[pd.DataFrame | None, list[str]]:
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/predict",
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )
        data = response.json()
        if response.status_code != 200 or not data.get("success"):
            return None, data.get("errors", ["Prediction request failed."])
        colleges = data.get("colleges", [])
        if not colleges:
            return pd.DataFrame(columns=DISPLAY_COLUMNS), []
        return pd.DataFrame(colleges), []
    except requests.RequestException as exc:
        return None, [f"API request failed: {exc}"]
    except ValueError as exc:
        return None, [f"Invalid API response: {exc}"]


def apply_search_filter(df: pd.DataFrame, query: str) -> pd.DataFrame:
    if not query.strip():
        return df
    mask = df.astype(str).apply(
        lambda row: row.str.contains(query.strip(), case=False, na=False).any(),
        axis=1,
    )
    return df[mask]


def apply_sort(df: pd.DataFrame, sort_label: str) -> pd.DataFrame:
    column, ascending = SORT_OPTIONS[sort_label]
    if column not in df.columns:
        return df
    return df.sort_values(by=column, ascending=ascending, ignore_index=True)


def render_metric_cards(df: pd.DataFrame) -> None:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Matching Colleges", len(df))
    with col2:
        st.metric("Unique Colleges", df["college_name"].nunique() if not df.empty else 0)
    with col3:
        best_rank = int(df["cutoff_rank"].max()) if not df.empty else "—"
        st.metric("Best Cutoff Rank", best_rank)
    with col4:
        avg_fee = int(df["fee"].mean()) if not df.empty else "—"
        st.metric("Average Fee (₹)", avg_fee)


def render_college_cards(df: pd.DataFrame) -> None:
    if df.empty:
        st.info("No colleges match your search criteria.")
        return

    for _, row in df.iterrows():
        with st.container(border=True):
            header_col, rank_col = st.columns([4, 1])
            with header_col:
                st.markdown(f"**{row['college_name']}** ({row['college_code']})")
                st.caption(
                    f"{row['branch_name']} ({row['branch_code']}) · "
                    f"{row['place']}, {row['district']}"
                )
            with rank_col:
                st.metric("Cutoff", int(row["cutoff_rank"]))

            detail_col1, detail_col2, detail_col3 = st.columns(3)
            detail_col1.write(f"**Fee:** ₹{int(row['fee']):,}")
            detail_col2.write(f"**Category:** {row['category']}")
            detail_col3.write(f"**Phase:** {row['phase']}")


def render_sidebar(options: dict[str, list[str]]) -> dict[str, Any] | None:
    st.sidebar.header("Your Details")
    st.sidebar.caption("Enter your EAPCET rank and counselling preferences.")

    rank = st.sidebar.number_input(
        "Rank",
        min_value=1,
        max_value=999_999,
        value=10_000,
        step=1,
        help="Your TS EAPCET rank.",
    )
    gender = st.sidebar.selectbox("Gender", options["genders"])
    category = st.sidebar.selectbox("Category", options["categories"])
    phase = st.sidebar.selectbox("Counselling Phase", options["phases"])

    st.sidebar.divider()
    st.sidebar.subheader("Branch Selection")
    branches = st.sidebar.multiselect(
        "Select branches",
        options=options["branches"],
        default=["CSE", "ECE"],
        help="Choose one or more branch codes.",
    )

    predict_clicked = st.sidebar.button("Predict Colleges", type="primary", use_container_width=True)

    if predict_clicked:
        return {
            "rank": int(rank),
            "gender": gender,
            "category": category,
            "phase": phase,
            "branches": branches,
        }
    return None


def main() -> None:
    configure_page()

    st.title("Kalashala - TS EAPCET College Predictor")
    st.markdown(
        "Predict eligible engineering colleges based on your **TS EAPCET rank**, "
        "**category**, **gender**, **counselling phase**, and **branch preferences**."
    )

    api_online = fetch_health()
    if api_online:
        st.success("Backend API is online.")
    else:
        st.error(
            f"Backend API is unreachable at `{API_BASE_URL}`. "
            "Start the Flask server with `python app.py` before using this app."
        )
        st.stop()

    with st.spinner("Loading form options..."):
        options = fetch_options()

    if options is None:
        st.stop()

    payload = render_sidebar(options)

    if "results_df" not in st.session_state:
        st.session_state.results_df = pd.DataFrame(columns=DISPLAY_COLUMNS)

    if payload is not None:
        with st.spinner("Fetching predictions..."):
            results_df, errors = call_predict(payload)

        if errors:
            st.error(" ".join(errors))
        elif results_df is not None:
            st.session_state.results_df = results_df
            st.session_state.last_payload = payload
            st.success(f"Found {len(results_df)} matching college options.")

    results_df: pd.DataFrame = st.session_state.results_df

    if results_df.empty:
        st.info("Configure your details in the sidebar and click **Predict Colleges** to see results.")
        return

    st.divider()
    st.subheader("Prediction Results")

    render_metric_cards(results_df)

    filter_col, sort_col = st.columns([3, 1])
    with filter_col:
        search_query = st.text_input(
            "Search colleges",
            placeholder="Search by college name, branch, place, district...",
        )
    with sort_col:
        sort_label = st.selectbox("Sort by", options=list(SORT_OPTIONS.keys()))

    filtered_df = apply_sort(apply_search_filter(results_df, search_query), sort_label)

    tab_table, tab_cards = st.tabs(["Table View", "College Cards"])

    with tab_table:
        st.dataframe(
            filtered_df[DISPLAY_COLUMNS],
            use_container_width=True,
            hide_index=True,
        )

        csv_buffer = StringIO()
        filtered_df.to_csv(csv_buffer, index=False)
        st.download_button(
            label="Download Results as CSV",
            data=csv_buffer.getvalue(),
            file_name="kalashala_predictions.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with tab_cards:
        with st.expander("View as college cards", expanded=True):
            render_college_cards(filtered_df)

    if "last_payload" in st.session_state:
        with st.expander("Last prediction request"):
            st.json(st.session_state.last_payload)


if __name__ == "__main__":
    main()
