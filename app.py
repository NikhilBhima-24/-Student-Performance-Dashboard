import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="openSIS Student Performance Dashboard", layout="wide", initial_sidebar_state="expanded")

# --- Custom Styling for Premium openSIS Feel ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    
    .stApp, .main {
        background-color: #f8fafc;
        font-family: 'Inter', sans-serif;
    }
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        text-align: center;
        border-top: 4px solid #3b82f6;
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
    }
    .metric-value {
        font-size: 3rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #1e3a8a, #3b82f6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-value-alert {
        font-size: 3rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #991b1b, #ef4444);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-label {
        color: #64748b;
        font-size: 1.1rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 8px;
    }
    h1, h2, h3 {
        color: #0f172a !important;
        font-family: 'Inter', sans-serif !important;
    }
    .at-risk-badge {
        background-color: #fee2e2;
        color: #b91c1c;
        padding: 6px 16px;
        border-radius: 9999px;
        font-size: 0.9rem;
        font-weight: 700;
        display: inline-block;
        box-shadow: 0 2px 4px rgba(220,38,38,0.2);
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    try:
        return pd.read_csv('data/processed/cleaned_master_dataset.csv')
    except Exception:
        return pd.DataFrame()

df = load_data()

st.title("🎓 Student Performance & Analytics Dashboard")
st.markdown("*Modeled after openSIS - Empowering Educational Insights*")

if df.empty:
    st.error("Data not found! Please run `data_pipeline.py` first.")
    st.stop()

# --- Predictive Analytics Logic (Task 4.1) ---
# Early warning system logic: Student is flagged At-Risk if their academic Class is Low ('L'), 
# or if they are absent more than 7 days.
# Note: This is now pre-computed in data_pipeline.py, but we ensure it exists.
if 'At_Risk' not in df.columns:
    df['At_Risk'] = (df['Class'] == 'L') | (df['StudentAbsenceDays'] == 'Above-7')

# SIDEBAR FILTERS
st.sidebar.header("🎯 Filter Options")
selected_dept = st.sidebar.selectbox("Department", ["All"] + list(df['Department'].unique()))
selected_semester = st.sidebar.selectbox("Semester", ["All"] + list(df['Semester'].unique()))

filtered_df = df.copy()
if selected_dept != "All":
    filtered_df = filtered_df[filtered_df['Department'] == selected_dept]
if selected_semester != "All":
    filtered_df = filtered_df[filtered_df['Semester'] == selected_semester]

# TOP METRICS
total_students = filtered_df['StudentID'].nunique()
# High-Performing Students
high_performers_count = filtered_df[filtered_df['Class'] == 'H']['StudentID'].nunique()

# Calculate Unique At-Risk Students
at_risk_students_df = filtered_df[filtered_df['At_Risk'] == True]
at_risk_count = at_risk_students_df['StudentID'].nunique()

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>Total Students</div><div class='metric-value'>{total_students}</div></div>", unsafe_allow_html=True)
with c2:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>High Performers</div><div class='metric-value' style='background: -webkit-linear-gradient(45deg, #10b981, #34d399); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>{high_performers_count}</div></div>", unsafe_allow_html=True)
with c3:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>At-Risk Students</div><div class='metric-value-alert'>{at_risk_count}</div></div>", unsafe_allow_html=True)

st.divider()

# PHASE 3: ADVANCED VISUALS
c1, c2 = st.columns(2)

with c1:
    st.subheader("📊 Engagement Heatmap (Task 3.2)")
    # Heatmap of Visited Resources vs Raised Hands
    fig_heat = px.density_heatmap(filtered_df, x="VisITedResources", y="raisedhands", 
                                  nbinsx=15, nbinsy=15, color_continuous_scale="Plasma",
                                  labels={"VisITedResources":"Visited Resources", "raisedhands":"Raised Hands"})
    fig_heat.update_layout(plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_heat, use_container_width=True)

with c2:
    st.subheader("🔄 Student Journey Flow (Task 3.2)")
    # Sankey Diagram: Department -> Semester -> Class
    nodes_dept = list(filtered_df['Department'].unique())
    nodes_sem = list(filtered_df['Semester'].unique())
    nodes_class = list(filtered_df['Class'].unique())
    # Sort class H -> M -> L
    order_map = {'H': 0, 'M': 1, 'L': 2}
    nodes_class.sort(key=lambda x: order_map.get(x, 3))
    
    all_nodes = nodes_dept + nodes_sem + nodes_class
    node_indices = {node: i for i, node in enumerate(all_nodes)}
    
    source = []
    target = []
    value = []
    
    # Links: Department -> Semester
    dept_sem = filtered_df.groupby(['Department', 'Semester']).size().reset_index(name='count')
    for _, row in dept_sem.iterrows():
        source.append(node_indices[row['Department']])
        target.append(node_indices[row['Semester']])
        value.append(row['count'])
        
    # Links: Semester -> Class
    sem_class = filtered_df.groupby(['Semester', 'Class']).size().reset_index(name='count')
    for _, row in sem_class.iterrows():
        source.append(node_indices[row['Semester']])
        target.append(node_indices[row['Class']])
        value.append(row['count'])
        
    fig_sankey = go.Figure(data=[go.Sankey(
        node = dict(
          pad = 15,
          thickness = 20,
          line = dict(color = "black", width = 0.5),
          label = all_nodes,
          color = "#1e3a8a"
        ),
        link = dict(
          source = source,
          target = target,
          value = value,
          color = "rgba(59, 130, 246, 0.3)"
      ))])
      
    fig_sankey.update_layout(margin=dict(t=30, l=0, r=0, b=0), plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_sankey, use_container_width=True)

st.divider()

c3, c4 = st.columns(2)

with c3:
    st.subheader("📈 Engagement vs Class Performance")
    fig_scatter = px.scatter(filtered_df, x="Total_Engagement", y="raisedhands", color="Class",
                             color_discrete_map={'H': '#10b981', 'M': '#3b82f6', 'L': '#ef4444'},
                             hover_name="StudentID", hover_data=["Department"],
                             trendline="ols", title="Total Interaction vs Raised Hands",
                             labels={"Total_Engagement": "Total Engagement Score", "raisedhands": "Raised Hands"})
    fig_scatter.update_layout(plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_scatter, use_container_width=True)

with c4:
    st.subheader("📦 Engagement Outliers by Subject")
    fig_box = px.box(filtered_df, x="Department", y="Total_Engagement", color="Department",
                     color_discrete_sequence=px.colors.qualitative.Pastel,
                     title="Engagement Distribution by Subject", points="all",
                     hover_data=["StudentID", "Name"])
    fig_box.update_layout(plot_bgcolor='rgba(0,0,0,0)', showlegend=False)
    st.plotly_chart(fig_box, use_container_width=True)

st.divider()

# PHASE 3: INTERACTIVE DRILL-DOWN (Task 3.1)
st.subheader("🔍 Student Profile Details (Course-Level Analysis)")
st.markdown("Search for any student below to view their detailed performance and attendance history across all enrolled courses.")

# Allow searching ANY student, not just At-Risk
student_list = filtered_df['Name'].unique()
student_list.sort()

if len(student_list) > 0:
    selected_student = st.selectbox("Search Student Name:", student_list)
    
    # Get all records for the selected student
    student_records = filtered_df[filtered_df['Name'] == selected_student]
    student_info = student_records.iloc[0]
    
    st.markdown(f"#### Profile: **{student_info['Name']}** ({student_info['StudentID']}) | Department: **{student_info['Department']}**")
    
    # Calculate aggregate stats for the student
    avg_engagement = student_records['Total_Engagement'].mean()
    avg_raised_hands = student_records['raisedhands'].mean()
    avg_visited_res = student_records['VisITedResources'].mean()
    
    sc1, sc2, sc3 = st.columns(3)
    sc1.metric("Avg. Total Engagement", f"{avg_engagement:.1f}")
    sc2.metric("Avg. Raised Hands", f"{avg_raised_hands:.1f}")
    sc3.metric("Avg. Visited Resources", f"{avg_visited_res:.1f}")
    
    st.markdown("##### 📚 Course Enrollment & Performance")
    
    # Formatting the table for display
    display_cols = ['Department', 'Semester', 'raisedhands', 'VisITedResources', 'AnnouncementsView', 'Discussion', 'StudentAbsenceDays', 'Class', 'At_Risk']
    display_df = student_records[display_cols].copy()
    
    # Rename for cleaner UI
    display_df.rename(columns={
        'Department': 'Subject',
        'raisedhands': 'Raised Hands',
        'VisITedResources': 'Visited Res.',
        'AnnouncementsView': 'Announcements',
        'StudentAbsenceDays': 'Absence Days',
        'At_Risk': 'Warning'
    }, inplace=True)
    
    # Use Streamlit's dataframe for an interactive table
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    # Show warning if any course is At-Risk
    if student_records['At_Risk'].any():
        st.error("⚠️ This student is flagged as 'At-Risk' in one or more courses due to significant grade drops or poor attendance. Early intervention recommended.")
    else:
        st.success("✅ This student is currently on track across all enrolled courses.")

else:
    st.info("No students found for the current filters.")

