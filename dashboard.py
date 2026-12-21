import streamlit as st
import json
import pandas as pd
from collections import Counter

st.set_page_config(page_title="Cehpoint - AI Eval Dashboard", layout="wide")
st.title("📊 Cehpoint - AI Agent Eval Dashboard")

# Load data
try:
    with open("results/results.json") as f:
        results = json.load(f)
    with open("scenarios.json") as f:
        scenarios = json.load(f)
except:
    st.error("Run `python runner.py` first - results.json not found")
    st.stop()

df = pd.DataFrame(results)

# --- TOP METRICS ---
total = len(df)
passed = len(df[df['passed'] == True])
st.metric("Total Runs", total)
st.metric("Passed", f"{passed} / {total} = {passed/total*100:.1f}%")
st.metric("Flaky Scenarios", len(df.groupby('scenario_id').filter(lambda x: 0 < x['passed'].sum() < 3)) )

# --- 1. PER-CATEGORY ---
st.header("1. Per-Category Pass Rate")
cat = df.groupby('category')['passed'].mean() * 100
st.bar_chart(cat)

# --- 2. RUN LIST ---
st.header("2. Run List")
st.dataframe(df[['scenario_id','category','trial','passed','tool_called','expected_tool']])

# --- 3. PER-SCENARIO VIEW ---
st.header("3. Per-Scenario View")
scenario_id = st.selectbox("Select Scenario", sorted(df['scenario_id'].unique()))
s_df = df[df['scenario_id'] == scenario_id]
st.write(f"Pass rate: {s_df['passed'].mean()*100:.0f}% - {s_df['passed'].sum()}/3 trials")
st.dataframe(s_df)

# --- 4. TRANSCRIPT VIEWER ---
st.header("4. Transcript Viewer")
for _, row in s_df.iterrows():
    with st.expander(f"Trial {row['trial']} - {'PASS' if row['passed'] else 'FAIL'}"):
        st.write(f"**Prompt:** {row.get('prompt','')}")
        st.write(f"**Model Output:** {row.get('transcript','')}")
        st.write(f"**Tool Called:** {row.get('tool_called','')}")
        st.write(f"**Expected:** {row.get('expected_tool','')}")

# --- 5. FAILURE CLUSTERS ---
st.header("5. Failure Clusters")
fails = df[df['passed'] == False]
if len(fails) > 0:
    st.write("Failures by Category:")
    st.bar_chart(fails['category'].value_counts())
    st.write("Failures by Tool Called:")
    st.bar_chart(fails['tool_called'].value_counts())
    st.dataframe(fails)
else:
    st.success("No failures!")

# --- 6. RUN COMPARISON ---
st.header("6. Run Comparison")
st.write("Trial 1 vs Trial 2 vs Trial 3 pass rate:")
trial_comp = df.groupby('trial')['passed'].mean() * 100
st.bar_chart(trial_comp)
st.write("If Trial 1 = 98% and Trial 3 = 95%, that is variance. Model is not stable.")