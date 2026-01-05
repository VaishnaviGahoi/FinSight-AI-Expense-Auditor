import streamlit as st
import google.generativeai as genai
from PIL import Image
import pandas as pd
import json
import time

# 1. Page Config
st.set_page_config(page_title="FinSight | Smart Batch Reporter", page_icon="📑", layout="wide")
st.markdown("""
<style>
    .metric-card {background-color: #f0f2f6; border-radius: 10px; padding: 20px;}
    .stAlert {border-radius: 10px;}
</style>
""", unsafe_allow_html=True)

st.title("📑 FinSight: Smart Batch Reporter")
st.markdown("Upload multiple receipts. AI will identify **only** the specific items that violate policy.")

# 2. Setup Gemini
if "GEMINI_API_KEY" in st.secrets:
    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
else:
    st.error("API Key not found.")

# 3. UPDATED PROMPT: Flag items individually!
sys_instruction = """
You are a Senior Financial Analyst. 
Your Job: Extract line items from receipts.

Rules:
1. Extract: Store, Date.
2. Line Items: Extract description, qty, price, category.
3. Fraud Check: Check EVERY item individually.
   - If item is Alcohol or Tobacco -> set "suspicious": true.
   - If item is Food/Office/Other -> set "suspicious": false.

Output JSON Structure:
{
  "store": "...",
  "date": "...",
  "items": [
    {"desc": "Vodka", "qty": 1, "price": 10.00, "category": "Alcohol", "suspicious": true},
    {"desc": "Salad", "qty": 1, "price": 5.00, "category": "Food", "suspicious": false}
  ]
}
"""

model = genai.GenerativeModel(
    model_name="gemini-flash-latest", 
    system_instruction=sys_instruction
)

# 4. Session State
if "master_data" not in st.session_state:
    st.session_state.master_data = []

# 5. UI Layout
st.sidebar.header("📁 Upload Pile")
uploaded_files = st.sidebar.file_uploader("Select receipts", type=["jpg", "png", "jpeg"], accept_multiple_files=True)

if uploaded_files and st.sidebar.button("Process All Receipts 🚀"):
    st.session_state.master_data = [] 
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for idx, file in enumerate(uploaded_files):
        status_text.text(f"Scanning Receipt {idx+1}...")
        try:
            image = Image.open(file)
            
            response = model.generate_content(["Extract data.", image])
            clean_text = response.text.strip().replace("```json", "").replace("```", "")
            data = json.loads(clean_text)
            
            # --- FIX IS HERE ---
            # We now check the 'suspicious' flag on the ITEM level, not the receipt level
            for item in data.get("items", []):
                is_bad = item.get("suspicious", False)
                
                row = {
                    "File": file.name,
                    "Date": data.get("date", "N/A"),
                    "Store": data.get("store", "Unknown"),
                    "Description": item.get("desc"),
                    "Category": item.get("category"),
                    "Price": float(str(item.get("price", 0)).replace('$', '').replace(',', '')),
                    "Flagged": "🚩 CHECK" if is_bad else "OK"  # Only bad items get the flag
                }
                st.session_state.master_data.append(row)
                
        except Exception as e:
            st.error(f"Error reading {file.name}: {e}")
        
        progress_bar.progress((idx + 1) / len(uploaded_files))
    
    status_text.text("✅ Done!")
    time.sleep(1)
    status_text.empty()

# 6. Dashboard
if len(st.session_state.master_data) > 0:
    df = pd.DataFrame(st.session_state.master_data)
    
    st.divider()
    m1, m2, m3 = st.columns(3)
    
    total_spend = df["Price"].sum()
    # Count only the rows that are actually flagged
    flagged_count = df[df["Flagged"] == "🚩 CHECK"].shape[0]
    
    m1.metric("Total Reimbursement", f"${total_spend:,.2f}")
    m2.metric("Receipts", len(uploaded_files))
    m3.metric("Suspicious Items", flagged_count, delta_color="inverse")
    
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("📊 Spending by Category")
        if not df.empty:
            st.bar_chart(df.groupby("Category")["Price"].sum(), color="#ff4b4b")
        
    with c2:
        if flagged_count > 0:
            st.error(f"Found {flagged_count} violations")
            # Show ONLY the bad items in this small table
            bad_items = df[df["Flagged"] == "🚩 CHECK"][["Description", "Price"]]
            st.dataframe(bad_items, use_container_width=True)
        else:
            st.success("All items are safe!")
    
    st.subheader("📝 Master Report")
    st.data_editor(df, num_rows="dynamic", use_container_width=True)

else:
    st.info("👈 Upload receipts to start.")