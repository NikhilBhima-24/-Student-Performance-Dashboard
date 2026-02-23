import pandas as pd
import numpy as np
import os
from faker import Faker

def run_pipeline():
    print("Loading raw xAPI dataset...")
    # Load data
    try:
        raw_df = pd.read_csv('xAPI-Edu-Data.csv')
    except FileNotFoundError as e:
        print(f"Error: {e}. Dataset missing.")
        return
        
    print("Cleaning and engineering features...")
    cleaned_df = raw_df.copy()
    
    # Generate Fake Names & IDs for Dashboard Compatibility
    fake = Faker()
    # Ensure consistent names for each run
    Faker.seed(42)
    np.random.seed(42)
    
    # We need a unique ID for each row or grouped by student?
    # Actually, the dataset doesn't have student IDs, just rows.
    # Let's create an ID for each row assuming 1 row = 1 student to maintain dashboard's "search student" functionality.
    cleaned_df['StudentID'] = [f"STU{str(i).zfill(4)}" for i in range(1, len(cleaned_df) + 1)]
    cleaned_df['Name'] = [fake.name() for _ in range(len(cleaned_df))]
    
    # Rename Topic to Department for dropdown compatibility in Streamlit
    cleaned_df.rename(columns={'Topic': 'Department'}, inplace=True)
    
    # Create an aggregate 'Total Engagement' metric
    cleaned_df['Total_Engagement'] = (cleaned_df['raisedhands'] + 
                                       cleaned_df['VisITedResources'] + 
                                       cleaned_df['AnnouncementsView'] + 
                                       cleaned_df['Discussion'])
                                       
    # Standardize 'StudentAbsenceDays' (Under-7 -> <= 7, Above-7 -> > 7)
    # We can create a boolean At_Risk flag
    # A student is at risk if they are in academic class 'L' (Low), or missing many days.
    cleaned_df['At_Risk'] = (cleaned_df['Class'] == 'L') | (cleaned_df['StudentAbsenceDays'] == 'Above-7')
    
    # To keep some legacy compatibility for simple plots
    # Final_Grade (mock representation based on Class: H=90, M=75, L=50)
    def map_class_to_grade(c):
        if c == 'H': return 90.0
        elif c == 'M': return 75.0
        else: return 50.0
        
    def map_class_to_letter(c):
        if c == 'H': return 'A'
        elif c == 'M': return 'C'
        else: return 'F'
        
    cleaned_df['Final_Grade'] = cleaned_df['Class'].apply(map_class_to_grade)
    cleaned_df['Letter_Grade'] = cleaned_df['Class'].apply(map_class_to_letter)

    os.makedirs('data/processed', exist_ok=True)
    cleaned_df.to_csv('data/processed/cleaned_master_dataset.csv', index=False)
    print("Cleaned Master Dataset saved to data/processed/cleaned_master_dataset.csv")
    
if __name__ == "__main__":
    run_pipeline()
