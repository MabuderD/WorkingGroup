
st.markdown("""
<style>

/* Main page background */
.stApp {
    background-color: #F4F7FB;
    color: #172B4D;
}

/* Main headings */
h1, h2, h3, h4 {
    color: #17365D !important;
    font-weight: 700 !important;
}

/* Normal text */
p, label {
    color: #344563;
}

/* Dashboard metric cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #DCE3ED;
    box-shadow: 0 3px 10px rgba(0,0,0,0.04);
}

/* Metric labels */
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #52647A !important;
    font-size: 15px !important;
    font-weight: 600 !important;
}

/* Metric values */
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #17365D !important;
    font-size: 30px !important;
    font-weight: 700 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #E8EEF6;
}

/* Buttons */
.stButton > button {
    background-color: #17365D;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
}

/* Button hover */
.stButton > button:hover {
    background-color: #24558A;
    color: #FFFFFF !important;
}

/* Input fields */
input, textarea {
    color: #17365D !important;
}

/* Tables */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)
