import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio
import os

def run_eda():
    os.makedirs('data/reports', exist_ok=True)
    os.makedirs('data/visualizations', exist_ok=True)
    
    try:
        df = pd.read_csv('data/processed/cleaned_master_dataset.csv')
    except FileNotFoundError:
        print("Cleaned data not found. Please run data_pipeline.py first.")
        return
        
    print("--- Phase 2: Exploratory Data Analysis (EDA) ---")
    
    # Task 2.1: Descriptive Statistics
    print("Calculating descriptive statistics...")
    
    # Grades across different cohorts (Departments)
    cohort_stats = df.groupby('Department', dropna=False)['Total_Engagement'].agg(['mean', 'median', 'std', 'count']).reset_index()
    
    # Save text report
    with open('data/reports/eda_summary_report.txt', 'w') as f:
        f.write("EDA Summary Report\n")
        f.write("==================\n\n")
        f.write(f"Total Student Enrollments Analyzed: {len(df)}\n\n")
        f.write("Total Engagement Statistics by Department:\n")
        f.write(cohort_stats.to_string(index=False) + "\n\n")
        
        # Outlier detection (using 2 standard deviations)
        mean_eng = df['Total_Engagement'].mean()
        std_eng = df['Total_Engagement'].std()
        outliers = df[(df['Total_Engagement'] > mean_eng + 2*std_eng) | (df['Total_Engagement'] < mean_eng - 2*std_eng)]
        f.write(f"Identified {len(outliers)} engagement outliers (>2 std dev from mean).\n")
    print("Descriptive statistics saved to data/reports/eda_summary_report.txt")
    
    # Distribution histograms
    fig_hist = px.histogram(df, x="Total_Engagement", color="Department", 
                            title="Distribution of Total Engagement by Department",
                            nbins=20, marginal="box")
    fig_hist.write_html("data/visualizations/engagement_distribution.html")
    print("Engagement distribution histogram saved.")
    
    # Box Plot for Outliers
    fig_box = px.box(df, x="Department", y="Total_Engagement", color="Department",
                     title="Engagement Outliers by Department", points="all",
                     hover_data=["StudentID", "Name"])
    fig_box.write_html("data/visualizations/engagement_outliers_box.html")
    print("Engagement outliers box plot saved.")
    
    # Task 2.2: Correlation and Comparative Analysis
    print("\nRunning correlation tests...")
    
    # Correlation between quantitative variables
    vars_to_correlate = ['raisedhands', 'VisITedResources', 'AnnouncementsView', 'Discussion', 'Total_Engagement']
    corr_matrix = df[vars_to_correlate].corr(method='pearson')
    
    with open('data/reports/eda_summary_report.txt', 'a') as f:
        f.write("\nCorrelation Matrix (Pearson's r):\n")
        f.write(corr_matrix.to_string() + "\n\n")
        
        r_visit_hands = corr_matrix.loc['VisITedResources', 'raisedhands']
        f.write(f"Correlation between Visited Resources and Raised Hands: {r_visit_hands:.3f}\n")
        
    # Scatter Plot Analysis
    fig_scatter = px.scatter(df, x="VisITedResources", y="raisedhands", color="Class", 
                             trendline="ols", hover_data=["StudentID", "Department"],
                             title="Visited Resources vs Raised Hands")
    fig_scatter.write_html("data/visualizations/visit_vs_hands_scatter.html")
    print("Correlation scatter plot saved.")
    
    print("\nEDA COMPLETE. Check data/reports/ and data/visualizations/")

if __name__ == "__main__":
    run_eda()
