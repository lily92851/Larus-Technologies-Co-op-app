import streamlit as st
import pandas as pd

if 'triage_clicked' not in st.session_state:
    st.session_state.triage_clicked = False

# applicants data
applicants = pd.DataFrame({
    'Name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
    'Target Trade': ['Infantry', 'Pilot', 'Logistics', 'Medical', 'Intelligence'],
    'Age': [25, 30, 22, 28, 27],
    'International Residency': [True, False, True, False, True],
    'Criminal Record Check': [False, True, False, False, True],
    'Current Agency': ['Agency A', 'Agency B', 'None', 'None', 'Agency E'],
    'email': ['alice@example.com', 'bob@example.com', 'charlie@example.com', 'david@example.com', 'eve@example.com']
})

#UI config 
st.title("Military Trade Application Prioritization")
st.write("Application to the Data Science Intern at Larus Technologies Corporation Co-op ")
st.write('The main problem in CAF right now are the long application processes due to severe understaffing ' \
'and reliance on other agencies for background and medical clearances, so I created a prototype to directly tackle that problem')
st.subheader('Rank Based off Priority')
st.write('Try ranking Infantry a 10')

#ranking target trades 
infantry_score = st.slider('Infantry Trade Urgency',0, 10, 5,1)
pilot_score = st.slider('Pilot Trade Urgency', 0, 10, 5,1)
logistics_score = st.slider('Logistics Trade Urgency', 0, 10, 5,1)
medical_score = st.slider('Medical Trade Urgency',0, 10, 5,1)
intelligence_score = st.slider('Intelligence Trade Urgency',0, 10, 5,1)

#create a new column in database for trade scores 
applicants['Trade Urgency'] = applicants['Target Trade'].map({
    'Infantry': infantry_score,
    'Pilot': pilot_score,
    'Logistics': logistics_score,
    'Medical': medical_score,
    'Intelligence': intelligence_score
})

#Penalties
#residency penality
applicants['Residency_Penalty'] = applicants['International Residency'].map({True: 5, False: 0})
#criminal check penalty
applicants['Criminal_Penalty'] = applicants['Criminal Record Check'].map({True: 10, False: 0})
#current agency penalty
applicants['Agency_Penalty'] = applicants['Current Agency'].apply(lambda x: 0 if x == 'None' else 5)
#algorithm to determine priority 
applicants['Total Score'] = (applicants['Trade Urgency'] * 10) - (
    applicants['Residency_Penalty'] + applicants['Criminal_Penalty'] + applicants['Agency_Penalty']
)

#display applicants
show = st.button('Show Applicants')
if show:
    st.session_state.triage_clicked = True

if st.session_state.triage_clicked:  
    threshold = 70
    applicants_sorted = applicants.sort_values(by='Total Score', ascending=False)
    urgent_app = applicants_sorted[applicants_sorted['Total Score'] >= threshold]
    standard_app = applicants_sorted[applicants_sorted['Total Score'] < threshold]
    st.subheader('Action required: High Priorty Applicants')
    if not urgent_app.empty:
        st.dataframe(urgent_app[['Name', 'Target Trade', 'Total Score', 'Current Agency', 'email']])
    else:
        st.info("No candidates currently meet the Fast-Track priority threshold.")
    st.subheader("Standard Processing Queue")
    st.dataframe(standard_app[['Name', 'Target Trade', 'Total Score', 'Current Agency', 'email']]) 
    
    #bar chart of how many applicants are trapped at each external clearing agency
    st.subheader('Cross-Agency Queues')
    st.subheader('Number of applicants waiting for clearance at each agency')
    agency_counts = applicants_sorted['Current Agency'].value_counts()
    st.bar_chart(agency_counts)

    #explain results 
    st.subheader("Audit Trail")
    selected_name = st.selectbox("Select an applicant to inspect triage logic:", applicants_sorted['Name'])

    audit_data = applicants_sorted[applicants_sorted['Name'] == selected_name].iloc[0]

    st.info(
        f"### Triage Report: {selected_name}\n"
        f"* **Base Trade Weight:** +{audit_data['Trade Urgency'] * 10} points (Target: {audit_data['Target Trade']})\n"
        f"* **International Residency Drag:** -{audit_data['Residency_Penalty']} points\n"
        f"* **Background Check Flag Drag:** -{audit_data['Criminal_Penalty']} points\n"
        f"* **External Agency Hold:** -{audit_data['Agency_Penalty']} points (Currently at: {audit_data['Current Agency']})\n\n"
        f"**Final Computed Prioritization Score: {audit_data['Total Score']}**")
