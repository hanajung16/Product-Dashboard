import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from io import StringIO
import re
from datetime import datetime
import calendar

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & CUSTOM CSS
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Product Performance Dashboard", page_icon="📊", layout="wide")

# Custom CSS เพื่อจำลองหน้าตา Card, Font และ Table ให้สวยงามระดับ Enterprise
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sarabun:wght@300;400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Arimo:wght@400;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Sarabun', sans-serif;
    }
    
    /* สไตล์สำหรับ Tabs ให้เป็นปุ่มเหมือนในตัวอย่างภาพ */
    button[data-baseweb="tab"] {
        background-color: #e2e8f0 !important;
        border-radius: 8px 8px 0 0 !important;
        padding: 12px 24px !important;
        margin-right: 6px !important;
        border: none !important;
        border-bottom: 4px solid transparent !important;
    }
    button[data-baseweb="tab"] p {
        font-family: 'Sarabun', sans-serif !important;
        font-size: 16px !important;
        font-weight: 600 !important;
        color: #4b5563 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #2e3a5f !important;
        border-bottom: 4px solid #ef4444 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: white !important;
    }
    
    .kpi-card {
        background-color: white;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 24px;
        text-align: center;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
        font-family: 'Arimo', sans-serif;
        margin-bottom: 20px;
    }
    
    .kpi-badge {
        background-color: #f3efff;
        color: #5b21b6;
        font-size: 13px;
        font-weight: bold;
        padding: 4px 16px;
        border-radius: 9999px;
        display: inline-block;
        margin-bottom: 24px;
        font-family: 'Sarabun', sans-serif;
    }
    
    .text-success { color: #00b85c !important; }
    .text-danger { color: #e60000 !important; }
    
    .divider {
        border-top: 1px solid #e5e7eb;
        margin: 24px 0;
    }
    
    .kpi-col { 
        border-right: 1px solid #e5e7eb; 
        padding: 0 8px; 
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .kpi-col:last-child { border-right: none; }
    
    /* Custom style for Group Performance Table */
    .perf-table-wrapper {
        overflow-x: auto;
        margin-top: 32px;
        background: white;
        border-radius: 8px;
        box-shadow: 0 1px 2px 0 rgba(0,0,0,0.05);
        border: 1px solid #e5e7eb;
    }
    .perf-table {
        width: 100%;
        border-collapse: collapse;
        font-family: 'Sarabun', sans-serif;
        font-size: 16px;
    }
    .perf-table th, .perf-table td {
        border: 1px solid #e5e7eb;
        padding: 6px 8px;
        white-space: nowrap;
    }
    .perf-table th:first-child, .perf-table td:first-child {
        width: 150px; 
        min-width: 150px;
        white-space: normal;
    }
    .perf-table thead th {
        background-color: #f9fafb;
        text-align: center;
        color: #374151;
        font-weight: 600;
    }
    .perf-table .sub-header th {
        font-size: 13px;
        text-transform: uppercase;
        color: #6b7280;
        background-color: #ffffff;
    }
    .perf-table tbody td { text-align: right; }
    .perf-table tbody td:first-child { 
        text-align: left; 
        font-weight: 600; 
        color: #374151; 
        background-color: #f9fafb;
    }
    .perf-table .val-plan { color: #4b5563; font-family: 'Arimo', sans-serif; }
    .perf-table .val-actual { color: #2e1065; font-weight: bold; font-family: 'Arimo', sans-serif; }
    .perf-table .val-pct { color: #374151; font-weight: 600; font-family: 'Arimo', sans-serif;}
    .perf-table .val-need { color: #dc2626; font-weight: bold; font-family: 'Arimo', sans-serif; }
    .perf-table .total-row td { 
        background-color: #f3f4f6 !important; 
        font-weight: 700; 
        font-size: 17px; 
    }
    
    .section-title {
        font-size: 16px;
        font-weight: 700;
        color: #4b5563;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    /* Custom style for PO Tables & Summary (Unified Theme) */
    .po-table { width: 100%; border-collapse: collapse; font-size: 14px; font-family: 'Sarabun', sans-serif; }
    .po-table th { border-bottom: 2px solid #e5e7eb; background-color: #f9fafb; color: #4b5563; font-weight: 600; padding: 10px 12px; text-transform: uppercase; font-size: 12px; text-align: left; white-space: nowrap; }
    .po-table th.text-right { text-align: right; }
    .po-table th.text-center { text-align: center; }
    .po-table td { border-bottom: 1px solid #f3f4f6; padding: 8px 12px; color: #374151; font-size: 14px; }
    .po-table tr:hover td { background-color: #f9fafb; }
    .po-badge { background-color: #f3f4f6; color: #6b7280; padding: 4px 8px; border-radius: 6px; font-size: 11px; font-family: 'Arimo', sans-serif; font-weight: 600; }
    .po-link { color: #4f46e5; text-decoration: none; font-weight: 600; font-family: 'Arimo', sans-serif; }
    .po-num { font-family: 'Arimo', sans-serif; font-weight: 600; }
    
    .summary-table { width: 100%; border-collapse: collapse; font-size: 14px; font-family: 'Sarabun', sans-serif; }
    .summary-table th, .summary-table td { padding: 12px 16px; border-bottom: 1px solid #e5e7eb; border-right: 1px solid #f3f4f6; }
    .summary-table th:last-child, .summary-table td:last-child { border-right: none; }
    .summary-table thead th { background-color: #f9fafb; color: #4b5563; font-weight: 600; font-size: 13px; text-transform: uppercase; }
    .summary-table tbody tr:hover td { background-color: #f9fafb; }
    .summary-num { font-family: 'Arimo', sans-serif; }
    
    /* จัดระเบียบ Radio Button ใน Sidebar ให้เป็น Grid 2 คอลัมน์ แถวตรงกัน */
    [data-testid="stSidebar"] div[role="radiogroup"] {
        display: grid !important;
        grid-template-columns: repeat(2, 1fr) !important;
        row-gap: 8px !important;
        column-gap: 4px !important;
        align-items: center;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] label {
        margin-right: 0 !important;
    }
    
    /* Month Grid: 3 columns */
    div.element-container:has(#month-radio-marker) + div.element-container div[role="radiogroup"] {
        grid-template-columns: repeat(3, 1fr) !important;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 2. BULLET-PROOF DATA SANITIZATION (ป้องกัน Error จาก Excel ข้อมูลแหว่ง)
# -----------------------------------------------------------------------------
def parse_num(val):
    if pd.isna(val): return 0.0
    val_str = str(val).replace(',', '').strip()
    if not val_str or val_str.lower() in ['-', 'nan', 'null', '']: return 0.0
    try:
        # สกัดเฉพาะตัวเลขและจุดทศนิยม ป้องกัน ValueError
        clean_str = re.sub(r'[^\d\.\-]', '', val_str)
        if not clean_str or clean_str == '-': return 0.0
        return float(clean_str)
    except ValueError:
        return 0.0

def safe_int(val, default=0):
    try:
        num = pd.to_numeric(val, errors='coerce')
        return int(num) if pd.notna(num) else default
    except Exception:
        return default

def get_col(r, idx, default=None):
    """ฟังก์ชันผู้ช่วยสำหรับดึงข้อมูล ป้องกัน IndexError หากคอลัมน์ขาดหาย"""
    try:
        if idx < len(r):
            val = r.iloc[idx]
            return val if pd.notna(val) else default
        return default
    except Exception:
        return default

@st.cache_data(ttl=3600)
def download_gdrive_csv(file_id_or_url):
    if not file_id_or_url or len(file_id_or_url) < 10:
        raise ValueError("Invalid ID")
        
    match = re.search(r'[-\w]{25,}', file_id_or_url)
    actual_id = match.group(0) if match else file_id_or_url
    
    session = requests.Session()
    url = f"https://drive.google.com/uc?id={actual_id}&export=download"
    response = session.get(url, stream=True)
    
    token = None
    for key, value in response.cookies.items():
        if key.startswith('download_warning'):
            token = value
            break
    if token:
        params = {'id': actual_id, 'confirm': token}
        response = session.get(url, params=params, stream=True)
        
    # หาก Google Drive คืนค่าเป็น HTML (มักเกิดกับ Native Google Sheet) ให้สลับไปใช้ Export URL แทน
    if 'text/html' in response.headers.get('Content-Type', ''):
        url_sheet = f"https://docs.google.com/spreadsheets/d/{actual_id}/export?format=csv"
        response = session.get(url_sheet, stream=True)
        
    response.encoding = 'utf-8-sig'
    return pd.read_csv(StringIO(response.text), header=None, low_memory=False)

def transform_product(p):
    if pd.isna(p): return 'N/A'
    p = str(p).upper().strip()
    
    # รวมเฉพาะ OT และ OT/PIGGING ให้เป็น OT ตามที่ผู้ใช้ระบุ
    if p in ['OT', 'OT/PIGGING', 'OT / PIGGING', 'OT-PIGGING']: 
        return 'OT'
        
    return p

def transform_group(g):
    if pd.isna(g): return 'N/A'
    g = str(g).strip().upper()
    g = re.sub(r'^(GROUP|TEAM|ทีมขายกรุ๊ป|กรุ๊ป|ทีม|-)\s*', '', g).strip()
    return g if g else 'N/A'

@st.cache_data(ttl=3600)
def load_and_process_data(po_id_override=""):
    PLAN_ID = '1GAg_GW4KiswMGEq_TmUSGTiqZjZHRvKw'
    SO_ID = '1OwmZ7tGlBV_saZoPUdNnusy-N1G4kqC5'
    FACTORY_PLAN_ID = '1ZhvXDHqEMXRebId6B90IPeMi_X7nr2x1'
    
    # อัปเดต ID ไฟล์ Overseas PO จากผู้ใช้โดยตรง
    DEFAULT_PO_ID = '1t2PjdMVk5ykzjO4_PeUN1jqOkNiih9W9' 
    
    PO_ID = po_id_override if po_id_override else DEFAULT_PO_ID
    
    df_plan, df_so, df_po, df_factory_plan = pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    # --- 1. LOAD PLAN ---
    plan_data = []
    try:
        raw_plan = download_gdrive_csv(PLAN_ID)
        for i, row in raw_plan.iterrows():
            if i == 0: continue
            try:
                year_val = get_col(row, 5)
                month_val = get_col(row, 6)
                if year_val is None and month_val is None: continue
                
                year = safe_int(year_val)
                month = safe_int(month_val)
                if year == 0: continue
                
                val = parse_num(get_col(row, 4, 0))
                prod = str(get_col(row, 8, 'N/A')).strip()
                trans_prod = transform_product(prod)
                
                plan_data.append({
                    'Year': year,
                    'Month': month,
                    'Product': trans_prod,
                    'Group': trans_prod, 
                    'SalesGroup': transform_group(get_col(row, 9, 'N/A')),
                    'PlanValue': val
                })
            except Exception:
                pass
    except Exception as e:
        pass
    df_plan = pd.DataFrame(plan_data)

    # --- 2. LOAD SO ---
    so_data = []
    try:
        raw_so = download_gdrive_csv(SO_ID)
        for i, row in raw_so.iterrows():
            if i == 0: continue
            try:
                year_val = get_col(row, 28)
                if year_val is None: continue
                year = safe_int(year_val)
                if year == 0: continue
                
                val = parse_num(get_col(row, 20, 0))
                margin = parse_num(get_col(row, 22, 0))
                month = safe_int(get_col(row, 29, 0))
                prod = str(get_col(row, 6, 'N/A')).strip()
                trans_prod = transform_product(prod)
                
                # ดึงวันที่ดิบจากคอลัมน์ C (Index 2)
                raw_date = str(get_col(row, 2, '')).strip()
                
                so_data.append({
                    'SONo': str(get_col(row, 4, '')).strip(),
                    'RawDate': raw_date,
                    'Product': trans_prod,
                    'Group': trans_prod,
                    'SalesGroup': transform_group(get_col(row, 16, 'N/A')),
                    'Customer': str(get_col(row, 10, '')).strip(),
                    'INDS': str(get_col(row, 13, '')).strip().upper(),
                    'ActualValue': val,
                    'Margin': margin,
                    'Year': year,
                    'Month': month
                })
            except Exception:
                pass
    except Exception as e:
        pass
    df_so = pd.DataFrame(so_data)
    
    # Map Products to Group
    prod_to_group_map = {}
    for _, r in df_so.iterrows():
        if r['Product'] != 'N/A' and pd.notna(r['SalesGroup']):
            prod_to_group_map[r['Product']] = r['SalesGroup']
            
    for _, r in df_plan.iterrows():
        if r['Product'] != 'N/A' and pd.notna(r['SalesGroup']) and r['Product'] not in prod_to_group_map:
            prod_to_group_map[r['Product']] = r['SalesGroup']

    # --- 3. LOAD PO ---
    po_data = []
    if PO_ID:
        try:
            raw_po = download_gdrive_csv(PO_ID)
            for i, row in raw_po.iterrows():
                if i == 0: continue
                try:
                    year_val = get_col(row, 20)
                    if year_val is None: continue
                    year = safe_int(year_val)
                    if year == 0: continue
                    
                    month = safe_int(get_col(row, 21, 0))
                    foreign_val = parse_num(get_col(row, 17, 0))
                    thb_val = parse_num(get_col(row, 14, 0))
                    prod = str(get_col(row, 2, 'N/A')).strip()
                    trans_prod = transform_product(prod)
                    
                    # ดึงวันที่จากคอลัมน์ D (Index 3) ของไฟล์ PO (แก้ไขจากเดิมที่ดึงผิดคอลัมน์)
                    raw_date_po = str(get_col(row, 3, '')).strip()
                    
                    # ตรวจสอบและบังคับสกุลเงินเป็น THB สำหรับผลิตภัณฑ์ KB/KSB
                    curr = str(get_col(row, 15, '')).strip().upper()
                    if trans_prod in ['KB', 'KSB']:
                        curr = 'THB'
                    elif not curr or curr == 'NAN':
                        curr = 'USD'
                    
                    # หากคอลัมน์ Date มีข้อมูล ให้แสดงวันที่จริง ถ้าไม่มีให้แสดงเป็นเดือน/ปีแบบเดิม
                    display_date = raw_date_po if raw_date_po else (f"{month}/{year}" if month > 0 else '-')
                    
                    po_data.append({
                        'Date': display_date,
                        'RawDate': raw_date_po,
                        'PONo': str(get_col(row, 1, '')).strip(),
                        'SO': str(get_col(row, 5, '')).strip(),
                        'Owner': str(get_col(row, 18, '')).strip(),
                        'Product': trans_prod,
                        'Supplier': str(get_col(row, 8, '')).strip(),
                        'ForeignAmount': foreign_val,
                        'Currency': curr,
                        'THBAmount': thb_val,
                        'Year': year,
                        'Month': month,
                        'SalesGroup': prod_to_group_map.get(trans_prod, 'N/A')
                    })
                except Exception:
                    pass
        except Exception:
            pass 
            
    df_po = pd.DataFrame(po_data)
    if df_po.empty:
        df_po = pd.DataFrame(columns=['Date', 'RawDate', 'PONo', 'SO', 'Owner', 'Product', 'Supplier', 'ForeignAmount', 'Currency', 'THBAmount', 'Year', 'Month', 'SalesGroup'])
    
    # --- 4. LOAD FACTORY PLAN ---
    fplan_data = []
    try:
        raw_fplan = download_gdrive_csv(FACTORY_PLAN_ID)
        headers = [str(x).lower().strip() for x in raw_fplan.iloc[0].tolist()]
        y_col = next((i for i, h in enumerate(headers) if any(k in h for k in ['year', 'ปี', 'date', 'วันที่'])), 0)
        m_col = next((i for i, h in enumerate(headers) if any(k in h for k in ['month', 'เดือน'])), 1)
        p_col = next((i for i, h in enumerate(headers) if any(k in h for k in ['product', 'สินค้า', 'รุ่น', 'brand', 'ยี่ห้อ', 'prod'])), 2)
        v_col = next((i for i, h in enumerate(headers) if any(k in h for k in ['amount', 'value', 'ยอด', 'plan', 'เป้า', 'target', 'fc', 'forecast', 'factory'])), 3)
        c_col = next((i for i, h in enumerate(headers) if any(k in h for k in ['curr', 'สกุล', 'เงิน'])), 4)

        for i, row in raw_fplan.iterrows():
            if i == 0: continue
            try:
                y_val = str(get_col(row, y_col, '')).strip()
                m_val_parsed = 0
                
                # ตัวเช็คและจัดการข้อมูลวันที่ (รองรับทั้ง / และ -)
                if '/' in y_val or '-' in y_val:
                    sep = '/' if '/' in y_val else '-'
                    parts = y_val.split(sep)
                    if len(parts) >= 3:
                        if len(parts[0]) == 4:
                            y = safe_int(parts[0])
                            m_val_parsed = safe_int(parts[1])
                        else:
                            y = safe_int(parts[2][:4])
                            m_val_parsed = safe_int(parts[1])
                    else:
                        y = safe_int(y_val)
                else:
                    y = safe_int(y_val)
                
                # ตรวจสอบและดึงข้อมูลเดือน (รองรับเดือนที่เป็นตัวหนังสือและตัวเลข)
                if m_val_parsed > 0:
                    m = m_val_parsed
                else:
                    m_raw = str(get_col(row, m_col, '')).strip().lower()
                    m = safe_int(m_raw)
                    if m == 0:
                        thai_m = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค.", "มค", "กพ", "มีค", "เมย", "พค", "มิย", "กค", "สค", "กย", "ตค", "พย", "ธค"]
                        eng_m = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec", "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
                        for mi, (tm, em) in enumerate(zip(thai_m, eng_m)):
                            if tm in m_raw or em in m_raw:
                                m = (mi % 12) + 1
                                break
                
                # จัดการปี พ.ศ. ให้เป็น ค.ศ. และจัดการปี 2 หลักให้เป็น 4 หลัก
                if y > 2500:
                    y -= 543
                elif 0 < y < 100:
                    if y > 50: y += (2500 - 543)
                    else: y += 2000
                
                if y == 0 or m == 0: continue
                
                prod = str(get_col(row, p_col, 'N/A')).strip()
                trans_prod = transform_product(prod)
                val = parse_num(get_col(row, v_col, 0))
                
                # ตรวจสอบและบังคับสกุลเงินเป็น THB สำหรับผลิตภัณฑ์ KB/KSB
                curr = str(get_col(row, c_col, '')).strip().upper()
                if trans_prod in ['KB', 'KSB']:
                    curr = 'THB'
                elif not curr or curr == 'NAN':
                    curr = 'USD'
                
                fplan_data.append({
                    'Year': y,
                    'Month': m,
                    'Product': trans_prod,
                    'Amount': val,
                    'Currency': curr
                })
            except Exception:
                pass
    except Exception as e:
        pass
    
    df_factory_plan = pd.DataFrame(fplan_data)
    if df_factory_plan.empty:
        df_factory_plan = pd.DataFrame(columns=['Year', 'Month', 'Product', 'Amount', 'Currency'])
        
    return df_plan, df_so, df_po, df_factory_plan


# -----------------------------------------------------------------------------
# 3. SIDEBAR FILTERS & DATA INITIALIZATION
# -----------------------------------------------------------------------------
df_plan, df_so, df_po, df_factory_plan = load_and_process_data()

if df_plan.empty or df_so.empty:
    st.warning("กำลังรอข้อมูลจาก Google Drive หรือลิงก์มีปัญหา")
    st.stop()

# คำนวณวันที่ปัจจุบันเพื่อเป็นค่าเริ่มต้น
current_year = datetime.now().year
current_month = datetime.now().month

# Year Filter
available_years = sorted(list(set(df_plan['Year'].unique()) | set(df_so['Year'].unique()) | set(df_po['Year'].unique()) | set(df_factory_plan['Year'].unique() if not df_factory_plan.empty else [])), reverse=True)
available_years = [y for y in available_years if y > 2000]
year_options = ["All Years"] + [str(y) for y in available_years]
try:
    default_year_idx = year_options.index(str(current_year))
except ValueError:
    default_year_idx = 0

selected_year_str = st.sidebar.selectbox("ปี (Year)", year_options, index=default_year_idx)
selected_year = "ALL" if selected_year_str == "All Years" else int(selected_year_str)

# Month Filter
thai_months = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
month_labels = ["ALL"] + thai_months
month_val_map = {"ALL": "ALL"}
for i, m in enumerate(thai_months):
    month_val_map[m] = i + 1

default_month_idx = current_month if current_month <= 12 else 0

st.sidebar.markdown("---")
st.sidebar.markdown('<div id="month-radio-marker"></div>', unsafe_allow_html=True)
selected_month_label = st.sidebar.radio("📅 เดือน (Month)", month_labels, index=default_month_idx, horizontal=True)
selected_month = month_val_map[selected_month_label]

# Product Filter (แสดงเฉพาะสินค้าที่มีตัวเลขในปีที่เลือก)
if selected_year != "ALL":
    p_df = df_plan[(df_plan['Year'] == selected_year) & (df_plan['PlanValue'] > 0)]
    s_df = df_so[(df_so['Year'] == selected_year) & (df_so['ActualValue'] > 0)]
    po_df = df_po[(df_po['Year'] == selected_year) & (df_po['ForeignAmount'] > 0)]
else:
    p_df = df_plan[df_plan['PlanValue'] > 0]
    s_df = df_so[df_so['ActualValue'] > 0]
    po_df = df_po[df_po['ForeignAmount'] > 0]
    
active_prods_set = set(p_df['Product'].dropna().unique()) | set(s_df['Product'].dropna().unique()) | set(po_df['Product'].dropna().unique())

# กรองเอา 'N/A', ค่าว่าง ออกไปจากตัวเลือก
valid_prods = [p for p in active_prods_set if str(p).strip() not in ['N/A', '']]

# คำนวณยอด Plan รวมของแต่ละ Product เพื่อนำมาใช้จัดเรียง
plan_sums = p_df.groupby('Product')['PlanValue'].sum().to_dict()

# จัดเรียงลำดับ: 1. ยอด Plan มากไปน้อย, 2. เรียงตามตัวอักษร (กรณี Plan เท่ากัน หรือไม่มี Plan)
valid_prods.sort(key=lambda x: (-plan_sums.get(x, 0), x))

# คัดแยก Flowmeter / MD Pump ไปไว้ล่างสุด
flowmeter_prods = [p for p in valid_prods if 'flowmeter' in p.lower() or 'md pump' in p.lower()]
normal_prods = [p for p in valid_prods if p not in flowmeter_prods]
final_active_prods = normal_prods + flowmeter_prods

# ตั้งค่าให้ค่าเริ่มต้น (Default) เป็น VK
product_options = ["ALL"] + final_active_prods
try:
    default_product_idx = product_options.index("VK")
except ValueError:
    default_product_idx = 0

st.sidebar.markdown("---")
st.sidebar.markdown('<div id="product-radio-marker"></div>', unsafe_allow_html=True)
selected_product = st.sidebar.radio("📦 สินค้า (Product)", product_options, index=default_product_idx, horizontal=True)

# ค่าเริ่มต้นสำหรับ selected_group (เนื่องจาก UI ส่วนนี้ถูกนำออกไปแล้ว เพื่อป้องกัน NameError)
selected_group = "ALL"

# Dynamic CSS สำหรับขยายปุ่ม Flowmeter ให้เต็มบรรทัด (ลบกรอบออกเพื่อให้กลมกลืนกับปุ่มอื่น)
if flowmeter_prods:
    st.sidebar.markdown("""
    <style>
        div.element-container:has(#product-radio-marker) + div.element-container div[role="radiogroup"] label:last-child {
            grid-column: 1 / -1 !important;
        }
    </style>
    """, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 4. DATA CALCULATION LOGIC
# -----------------------------------------------------------------------------
def filter_data(df, scope):
    if selected_year != "ALL":
        df = df[df['Year'] == selected_year]
    if selected_product != "ALL":
        df = df[df['Product'] == selected_product]
        
    if selected_month != "ALL":
        if scope == 'period':
            df = df[df['Month'] == selected_month]
        elif scope == 'ytd':
            df = df[df['Month'] <= selected_month]
            
    return df

def calculate_kpi(scope):
    f_plan = filter_data(df_plan, scope)
    f_so = filter_data(df_so, scope)
    
    plan_val = f_plan['PlanValue'].sum() if not f_plan.empty else 0.0
    act_val = f_so['ActualValue'].sum() if not f_so.empty else 0.0
    margin_val = f_so['Margin'].sum() if not f_so.empty else 0.0
    
    so_count = f_so['SONo'].nunique() if not f_so.empty else 0
    cust_count = f_so['Customer'].nunique() if not f_so.empty else 0
    
    var_val = act_val - plan_val
    ach_pct = (act_val / plan_val * 100) if plan_val > 0 else 0.0
    margin_pct = (margin_val / act_val * 100) if act_val > 0 else 0.0
    
    return {
        'plan': plan_val, 'act_val': act_val, 'variance': var_val,
        'ach_pct': ach_pct, 'margin': margin_val, 'margin_pct': margin_pct,
        'so': so_count, 'cust': cust_count
    }

kpi_period = calculate_kpi('period')
kpi_ytd = calculate_kpi('ytd')
kpi_annual = calculate_kpi('annual')


# -----------------------------------------------------------------------------
# 5. UI RENDER (MAIN DASHBOARD)
# -----------------------------------------------------------------------------
# การคำนวณหาวันที่ล่าสุดจากข้อมูล SO และ PO (สำหรับแจ้งเตือน Latest Data Entry)
def get_latest_so_date(df):
    if df.empty or 'RawDate' not in df.columns:
        return "ไม่มีข้อมูล"
    try:
        # แปลงวันที่จากคอลัมน์ C ให้เป็นรูปแบบวันที่
        valid_dates = pd.to_datetime(df['RawDate'], errors='coerce')
        max_date = valid_dates.max()
        if pd.notna(max_date):
            thai_months_short = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
            return f"{max_date.day} {thai_months_short[max_date.month-1]} {max_date.year+543}"
    except:
        pass
    return "ไม่มีข้อมูล"

def get_latest_po_date(df):
    if df.empty or 'RawDate' not in df.columns:
        return "ไม่มีข้อมูล"
    try:
        # ค้นหาวันที่ล่าสุดจากคอลัมน์ Date โดยตรงแบบเดียวกับฝั่ง SO
        valid_dates = pd.to_datetime(df['RawDate'], errors='coerce')
        max_date = valid_dates.max()
        if pd.notna(max_date):
            thai_months_short = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
            return f"{max_date.day} {thai_months_short[max_date.month-1]} {max_date.year+543}"
    except:
        pass
    return "ไม่มีข้อมูล"

latest_so_date = get_latest_so_date(df_so)
latest_po_date = get_latest_po_date(df_po)

# ปรับขนาดและสีของชื่อ Dashboard หลัก พร้อมนำวันที่อัปเดตล่าสุดมาต่อท้ายในวงเล็บ
st.markdown(f"<h2 style='font-family: Arimo, sans-serif; font-weight: 700; color: #2e3a5f; margin-bottom: 16px; font-size: 28px;'>📊 Product Performance Dashboard <span style='font-size: 14px; font-weight: 400; color: #6b7280; font-family: Sarabun, sans-serif;'>(สถานะอัปเดตข้อมูล (Latest Data Entry): รายการ SO ล่าสุด: {latest_so_date} | รายการ PO ล่าสุด: {latest_po_date})</span></h2>", unsafe_allow_html=True)

# เพิ่มแท็บ Overseas PO
tab1, tab2, tab3 = st.tabs(["Performance Summary", "Trend & Breakdown", "Overseas PO"])

def format_num(val):
    return f"{val:,.0f}"

# *** เพิ่ม Alias เพื่อให้สอดคล้องกับโค้ดที่แปลงมาจาก HTML/JS ป้องกัน NameError ***
formatCurrency = format_num

def format_var(val):
    sign = "+" if val >= 0 else ""
    color = "#00b85c" if val >= 0 else "#e60000"
    return f'<div style="font-size: 23px; font-weight: bold; line-height: 1; margin-bottom: 8px; color: {color};">{sign}{val:,.0f}</div>'

def render_kpi_card(title_badge, data):
    html = f"""<div class="kpi-card">
<div class="kpi-badge">{title_badge}</div>
<div style="font-size: 32px; font-weight: bold; line-height: 1; margin-bottom: 8px;">{format_num(data['plan'])}</div>
<div style="font-size: 14px; color: #6b7280; font-style: italic; margin-bottom: 24px;">Plan</div>
<div class="divider"></div>
<div style="display: flex; align-items: stretch;">
<div class="kpi-col" style="width: 38%;">
<div style="margin-bottom: 16px;">
<div style="font-size: 23px; font-weight: bold; line-height: 1; margin-bottom: 8px;">{format_num(data['act_val'])}</div>
<div style="font-size: 13px; color: #6b7280; font-style: italic;">SaleActual</div>
</div>
<div>
<div style="display: flex; justify-content: space-between; padding: 0 8px; line-height: 1;">
<span style="font-size: 19px; font-weight: bold;">{format_num(data['cust'])}</span>
<span style="font-size: 19px; font-weight: bold;">{format_num(data['so'])}</span>
</div>
<div style="display: flex; justify-content: space-between; font-size: 12px; color: #6b7280; font-style: italic; margin-top: 8px; line-height: 1;">
<span>Customers</span>
<span>SO Count:</span>
</div>
</div>
</div>
<div class="kpi-col" style="width: 24%;">
<div style="margin-bottom: 16px;">
<div style="font-size: 23px; font-weight: bold; line-height: 1; margin-bottom: 8px;">{data['ach_pct']:.1f}%</div>
<div style="font-size: 13px; color: #6b7280; font-style: italic;">Achievement</div>
</div>
<div>
<div style="font-size: 19px; font-weight: bold; line-height: 1;">{data['margin_pct']:.1f}%</div>
<div style="font-size: 12px; color: #6b7280; font-style: italic; margin-top: 8px; line-height: 1;">Margin</div>
</div>
</div>
<div class="kpi-col" style="width: 38%;">
<div style="margin-bottom: 16px;">
{format_var(data['variance'])}
<div style="font-size: 13px; color: #6b7280; font-style: italic;">Keep Focust</div>
</div>
<div>
<div style="font-size: 19px; font-weight: bold; line-height: 1;">{format_num(data['margin'])}</div>
<div style="font-size: 12px; color: #6b7280; font-style: italic; margin-top: 8px; line-height: 1;">Profit</div>
</div>
</div>
</div>
</div>"""
    return html

def generate_top10_html(df, col_name_data, col_name_display):
    if df.empty: return "<p style='color:#6b7280; font-size:14px;'>ไม่มีข้อมูล</p>"
    html = f'<table class="top10-table"><thead><tr>'
    html += f'<th style="text-align: left;">{col_name_display}</th>'
    html += f'<th style="text-align: right;">ACTUAL</th>'
    html += '</tr></thead><tbody>'
    
    for _, row in df.iterrows():
        # แสดงชื่อเต็ม 100% ไม่มีการตัดคำ
        name = str(row[col_name_data])
        html += f'''<tr>
            <td>{name}</td>
            <td class="top10-val">{row['ActualValue']:,.0f}</td>
        </tr>'''
    html += '</tbody></table>'
    return html

def generate_combined_top10_html(df_cust, df_ind):
    cust_records = df_cust.to_dict('records') if not df_cust.empty else []
    ind_records = df_ind.to_dict('records') if not df_ind.empty else []
    
    max_len = max(len(cust_records), len(ind_records), 1)
    if max_len > 10: max_len = 10
    
    html = f'<table class="top10-table" style="width: 100%; border-collapse: collapse;">'
    html += '<thead><tr>'
    html += '<th style="text-align: left; width: 45%;">CUSTOMER</th>'
    html += '<th style="text-align: right; width: 15%;">ACTUAL</th>'
    html += '<th style="text-align: left; width: 25%; padding-left: 16px;">INDUSTRY</th>'
    html += '<th style="text-align: right; width: 15%;">ACTUAL</th>'
    html += '</tr></thead><tbody>'
    
    if len(cust_records) == 0 and len(ind_records) == 0:
        html += '<tr><td colspan="4" style="text-align: center; color: #6b7280; padding: 20px;">ไม่มีข้อมูล</td></tr>'
    else:
        for i in range(max_len):
            c_name, c_val = "", ""
            if i < len(cust_records):
                # แสดงชื่อเต็ม 100% ไม่มีการตัดคำ
                c_name = str(cust_records[i]['Customer'])
                c_val = f"{cust_records[i]['ActualValue']:,.0f}"
            
            i_name, i_val = "", ""
            if i < len(ind_records):
                # แสดงชื่อเต็ม 100% ไม่มีการตัดคำ
                i_name = str(ind_records[i]['INDS'])
                i_val = f"{ind_records[i]['ActualValue']:,.0f}"
            
            html += f'''<tr>
                <td style="color: #374151;">{c_name}</td>
                <td class="top10-val">{c_val}</td>
                <td style="color: #374151; padding-left: 16px;">{i_name}</td>
                <td class="top10-val">{i_val}</td>
            </tr>'''
            
    html += '</tbody></table>'
    return html

with tab1:
    prod_title = selected_product if selected_product != 'ALL' else 'Total Company (All Products)'
    tab1_header = (
        '<div style="margin-bottom: 24px; padding-bottom: 12px; border-bottom: 1px solid #e5e7eb; font-family: Sarabun, sans-serif;">'
        f'<h2 style="font-size: 24px; font-weight: 700; color: #111827; margin: 0; font-family: Arimo, sans-serif;">{prod_title}</h2>'
        '</div>'
    )
    st.markdown(tab1_header, unsafe_allow_html=True)
    
    th_month_full = "ทุกเดือน" if selected_month == "ALL" else f"เดือน{thai_months[selected_month-1]}"
    th_month_short = "ม.ค. - ธ.ค." if selected_month == "ALL" else f"ม.ค. - {thai_months[selected_month-1]}"
    group_str = "ทุกกลุ่ม" if selected_group == "ALL" else f"กลุ่ม {selected_group}"
    year_str = "ทุกปี" if selected_year == "ALL" else f"ปี {selected_year}"
    
    badge_period = f"{th_month_full} | {group_str} | {year_str}"
    badge_ytd = f"สะสม {th_month_short} | {group_str} | {year_str}"
    badge_annual = f"รวมทั้งปี | {group_str} | {year_str}"

    col1, col2, col3 = st.columns(3)
    with col1: st.markdown(render_kpi_card(badge_period, kpi_period), unsafe_allow_html=True)
    with col2: st.markdown(render_kpi_card(badge_ytd, kpi_ytd), unsafe_allow_html=True)
    with col3: st.markdown(render_kpi_card(badge_annual, kpi_annual), unsafe_allow_html=True)

    thai_months_full = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
    
    period_title = f"เดือน{thai_months_full[selected_month-1]}" if selected_month != "ALL" else "รวมทุกเดือน"
    ytd_title = f"สะสม (ม.ค. - {thai_months[selected_month-1]})" if selected_month != "ALL" else "สะสมทั้งปี"
    annual_title = f"ปี {selected_year}" if selected_year != "ALL" else "ทุกปีรวมกัน"
    
    df_p_base = df_plan.copy()
    df_s_base = df_so.copy()
    if selected_year != "ALL":
        df_p_base = df_p_base[df_p_base['Year'] == selected_year]
        df_s_base = df_s_base[df_s_base['Year'] == selected_year]
    if selected_product != "ALL":
        df_p_base = df_p_base[df_p_base['Product'] == selected_product]
        df_s_base = df_s_base[df_s_base['Product'] == selected_product]
        
    all_grp_set = set(df_p_base['SalesGroup'].dropna().unique()) | set(df_s_base['SalesGroup'].dropna().unique())
    custom_sort_order = {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'R': 5, 'COM': 6, 'PD': 7}
    
    def get_sort_weight(grp_val):
        return custom_sort_order.get(str(grp_val).strip().upper(), 99)
        
    all_grp = sorted(list(all_grp_set), key=get_sort_weight)
    
    def get_pa(p_df, s_df, grp, scope):
        p = p_df[p_df['SalesGroup'] == grp]
        s = s_df[s_df['SalesGroup'] == grp]
        if selected_month != "ALL":
            if scope == 'period':
                p = p[p['Month'] == selected_month]
                s = s[s['Month'] == selected_month]
            elif scope == 'ytd':
                p = p[p['Month'] <= selected_month]
                s = s[s['Month'] <= selected_month]
        return p['PlanValue'].sum(), s['ActualValue'].sum()

    def fmt_v(v): return f"{v:,.0f}" if v else "0"
    def fmt_p(p, a):
        if p == 0: return "0%"
        pct = round((a/p)*100)
        if pct < 100:
            arrow = " <span style='color:#dc2626; font-size:18px; line-height:0;'>▼</span>"
        else:
            arrow = " <span style='color:#00b85c; font-size:18px; line-height:0;'>▲</span>"
        return f"{pct:.0f}%{arrow}"
        
    def fmt_n(p, a):
        need = p - a
        return f"{need:,.0f}" if need > 0 else "0"

    tbody = ""
    tot = {'p_p':0, 'p_a':0, 'y_p':0, 'y_a':0, 'a_p':0, 'a_a':0}
    
    for grp in all_grp:
        if pd.isna(grp) or grp == 'N/A' or not str(grp).strip(): continue
        
        pp, pa = get_pa(df_p_base, df_s_base, grp, 'period')
        yp, ya = get_pa(df_p_base, df_s_base, grp, 'ytd')
        ap, aa = get_pa(df_p_base, df_s_base, grp, 'annual')
        
        if ap == 0 and aa == 0 and pp == 0 and pa == 0 and yp == 0 and ya == 0: 
            continue
        
        tot['p_p'] += pp; tot['p_a'] += pa
        tot['y_p'] += yp; tot['y_a'] += ya
        tot['a_p'] += ap; tot['a_a'] += aa
        
        clean_grp = str(grp).strip().upper()
        if clean_grp in custom_sort_order:
            grp_name = f"ทีมขายกรุ๊ป {clean_grp}"
        else:
            grp_name = str(grp) 
        
        tbody += "<tr>"
        tbody += f"<td style='text-align: left; padding-left: 16px;'>{grp_name}</td>"
        tbody += f"<td class='val-plan'>{fmt_v(pp)}</td><td class='val-actual'>{fmt_v(pa)}</td><td class='val-pct'>{fmt_p(pp, pa)}</td><td class='val-need'>{fmt_n(pp, pa)}</td>"
        tbody += f"<td class='val-plan'>{fmt_v(yp)}</td><td class='val-actual'>{fmt_v(ya)}</td><td class='val-pct'>{fmt_p(yp, ya)}</td><td class='val-need'>{fmt_n(yp, ya)}</td>"
        tbody += f"<td class='val-plan'>{fmt_v(ap)}</td><td class='val-actual'>{fmt_v(aa)}</td><td class='val-pct'>{fmt_p(ap, aa)}</td><td class='val-need'>{fmt_n(ap, aa)}</td>"
        tbody += "</tr>"

    tbody += "<tr class='total-row'>"
    tbody += "<td style='text-align: left; padding-left: 16px;'>TOTAL</td>"
    tbody += f"<td class='val-plan'>{fmt_v(tot['p_p'])}</td><td class='val-actual'>{fmt_v(tot['p_a'])}</td><td class='val-pct'>{fmt_p(tot['p_p'], tot['p_a'])}</td><td class='val-need'>{fmt_n(tot['p_p'], tot['p_a'])}</td>"
    tbody += f"<td class='val-plan'>{fmt_v(tot['y_p'])}</td><td class='val-actual'>{fmt_v(tot['y_a'])}</td><td class='val-pct'>{fmt_p(tot['y_p'], tot['y_a'])}</td><td class='val-need'>{fmt_n(tot['y_p'], tot['y_a'])}</td>"
    tbody += f"<td class='val-plan'>{fmt_v(tot['a_p'])}</td><td class='val-actual'>{fmt_v(tot['a_a'])}</td><td class='val-pct'>{fmt_p(tot['a_p'], tot['a_a'])}</td><td class='val-need'>{fmt_n(tot['a_p'], tot['a_a'])}</td>"
    tbody += "</tr>"

    # จัดรูปแบบ string html ให้อยู่ในบรรทัดเดียวกันเพื่อป้องกันปัญหา Streamlit แตกโค้ดเป็น block
    tbl_html = (
        '<div class="perf-table-wrapper">'
        '<table class="perf-table">'
        '<thead>'
        '<tr>'
        '<th rowspan="2" style="text-align:left; padding-left:16px;">SALES GROUP</th>'
        f'<th colspan="4">{period_title}</th>'
        f'<th colspan="4">{ytd_title}</th>'
        f'<th colspan="4">{annual_title}</th>'
        '</tr>'
        '<tr class="sub-header">'
        '<th>PLAN</th><th>ACTUAL</th><th>%</th><th style="color:#dc2626;">NEED</th>'
        '<th>PLAN</th><th>ACTUAL</th><th>%</th><th style="color:#dc2626;">NEED</th>'
        '<th>PLAN</th><th>ACTUAL</th><th>%</th><th style="color:#dc2626;">NEED</th>'
        '</tr>'
        '</thead>'
        '<tbody>'
        f'{tbody}'
        '</tbody>'
        '</table>'
        '</div>'
    )
    st.markdown(tbl_html, unsafe_allow_html=True)

    # ---------------------------------------------------------
    # ตารางสรุปรายไตรมาส (QUARTERLY PERFORMANCE)
    # ---------------------------------------------------------
    st.markdown("<br>", unsafe_allow_html=True)
    year_disp = str(selected_year) if selected_year != "ALL" else "All Years"
    
    def get_q_pa(p_df, s_df, grp, q):
        months = {1: [1,2,3], 2: [4,5,6], 3: [7,8,9], 4: [10,11,12]}[q]
        p = p_df[(p_df['SalesGroup'] == grp) & (p_df['Month'].isin(months))]
        s = s_df[(s_df['SalesGroup'] == grp) & (s_df['Month'].isin(months))]
        return p['PlanValue'].sum(), s['ActualValue'].sum()

    q_tbody = ""
    q_tot = {f'q{i}_p': 0 for i in range(1, 5)}
    q_tot.update({f'q{i}_a': 0 for i in range(1, 5)})
    
    for grp in all_grp:
        if pd.isna(grp) or grp == 'N/A' or not str(grp).strip(): continue
        
        # Check if group has any data in annual scope before showing it
        ap, aa = get_pa(df_p_base, df_s_base, grp, 'annual')
        if ap == 0 and aa == 0: continue
            
        clean_grp = str(grp).strip().upper()
        if clean_grp in custom_sort_order:
            grp_name = f"ทีมขายกรุ๊ป {clean_grp}"
        else:
            grp_name = str(grp) 
            
        q_tbody += "<tr>"
        q_tbody += f"<td style='text-align: left; padding-left: 16px;'>{grp_name}</td>"
        
        for q in range(1, 5):
            qp, qa = get_q_pa(df_p_base, df_s_base, grp, q)
            q_tot[f'q{q}_p'] += qp
            q_tot[f'q{q}_a'] += qa
            
            q_tbody += f"<td class='val-plan'>{fmt_v(qp)}</td><td class='val-actual'>{fmt_v(qa)}</td><td class='val-pct'>{fmt_p(qp, qa)}</td><td class='val-need'>{fmt_n(qp, qa)}</td>"
            
        q_tbody += "</tr>"

    q_tbody += "<tr class='total-row'>"
    q_tbody += "<td style='text-align: left; padding-left: 16px;'>TOTAL</td>"
    for q in range(1, 5):
        qp = q_tot[f'q{q}_p']
        qa = q_tot[f'q{q}_a']
        q_tbody += f"<td class='val-plan'>{fmt_v(qp)}</td><td class='val-actual'>{fmt_v(qa)}</td><td class='val-pct'>{fmt_p(qp, qa)}</td><td class='val-need'>{fmt_n(qp, qa)}</td>"
    q_tbody += "</tr>"

    q_tbl_html = (
        '<div class="perf-table-wrapper" style="margin-top: 16px; margin-bottom: 32px;">'
        '<table class="perf-table">'
        '<thead>'
        '<tr>'
        '<th rowspan="2" style="text-align:left; padding-left:16px; vertical-align: middle;">SALES GROUP</th>'
        f'<th colspan="4" style="font-style: italic; font-weight: 700; color: #111827;">Q1 | {year_disp}</th>'
        f'<th colspan="4" style="font-style: italic; font-weight: 700; color: #111827;">Q2 | {year_disp}</th>'
        f'<th colspan="4" style="font-style: italic; font-weight: 700; color: #111827;">Q3 | {year_disp}</th>'
        f'<th colspan="4" style="font-style: italic; font-weight: 700; color: #111827;">Q4 | {year_disp}</th>'
        '</tr>'
        '<tr class="sub-header">'
        + ('<th>PLAN</th><th>ACTUAL</th><th>%</th><th style="color:#dc2626;">NEED</th>' * 4) +
        '</tr>'
        '</thead>'
        '<tbody>'
        f'{q_tbody}'
        '</tbody>'
        '</table>'
        '</div>'
    )
    st.markdown(q_tbl_html, unsafe_allow_html=True)


with tab2:
    # เพิ่มชื่อผลิตภัณฑ์ที่แสดงอยู่ด้านบนสุด เหมือน Tab 1
    prod_title = selected_product if selected_product != 'ALL' else 'Total Company (All Products)'
    tab2_header = (
        '<div style="margin-bottom: 24px; padding-bottom: 12px; border-bottom: 1px solid #e5e7eb; font-family: Sarabun, sans-serif;">'
        f'<h2 style="font-size: 24px; font-weight: 700; color: #111827; margin: 0; font-family: Arimo, sans-serif;">{prod_title}</h2>'
        '</div>'
    )
    st.markdown(tab2_header, unsafe_allow_html=True)
    
    # ---------------------------------------------------------
    # ROW 1: Monthly Chart (Full Width)
    # ---------------------------------------------------------
    year_title = f"ปี {selected_year}" if selected_year != "ALL" else "ทุกปี"
    st.markdown(f'<div class="section-title">📊 PLAN & SO {year_title} (MONTHLY)</div>', unsafe_allow_html=True)
    
    df_chart_so = filter_data(df_so, 'annual').groupby('Month')['ActualValue'].sum().reset_index()
    df_chart_plan = filter_data(df_plan, 'annual').groupby('Month')['PlanValue'].sum().reset_index()
    
    all_months_df = pd.DataFrame({'Month': range(1, 13)})
    merged = pd.merge(all_months_df, df_chart_plan, on='Month', how='left').fillna(0)
    merged = pd.merge(merged, df_chart_so, on='Month', how='left').fillna(0)
    
    eng_months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    merged['MonthName'] = merged['Month'].apply(lambda x: eng_months[int(x)-1])
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=merged['MonthName'], y=merged['PlanValue'],
        name='Plan/Target', marker_color='#474492',
        hovertemplate='<b>%{x}</b><br>Plan: %{y:,.0f}<extra></extra>'
    ))
    fig.add_trace(go.Bar(
        x=merged['MonthName'], y=merged['ActualValue'],
        name='Actual', marker_color='#eb995b',
        hovertemplate='<b>%{x}</b><br>Actual: %{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        barmode='group',
        plot_bgcolor='white',
        paper_bgcolor='white',
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(family="Arimo")),
        xaxis=dict(showgrid=False, linecolor='#e5e7eb', tickfont=dict(color='#6b7280', family="Arimo")),
        yaxis=dict(
            showgrid=True, gridcolor='#e5e7eb', linecolor='white',
            tickfont=dict(color='#6b7280', family="Arimo"),
            tickformat='.2s'
        ),
        height=400,
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    # --- เพิ่มตารางเปรียบเทียบตัวเลขใต้กราฟ (Monthly Summary) ---
    months_labels = merged['MonthName'].tolist()
    plan_vals = merged['PlanValue'].tolist()
    act_vals = merged['ActualValue'].tolist()
    
    th_html = '<th style="padding: 10px 12px; text-align: right; font-weight: bold; color: #374151; background-color: #f9fafb; font-family: Sarabun, sans-serif; border-right: 1px solid #e5e7eb; font-size: 13px;"></th>'
    for m in months_labels:
        th_html += f'<th style="padding: 10px 4px; text-align: center; color: #6b7280; font-weight: 600; min-width: 60px; border-right: 1px solid #e5e7eb; font-size: 13px;">{m}</th>'
    
    td_plan = '<td style="padding: 10px 12px; text-align: right; font-weight: bold; color: #1f2937; background-color: #f9fafb; border-right: 1px solid #e5e7eb; font-size: 13px;">PLAN</td>'
    td_so = '<td style="padding: 10px 12px; text-align: right; font-weight: bold; color: #1f2937; background-color: #f9fafb; border-right: 1px solid #e5e7eb; font-size: 13px;">SO</td>'
    td_achieve = '<td style="padding: 10px 12px; text-align: right; font-weight: bold; color: #1f2937; background-color: #f9fafb; border-right: 1px solid #e5e7eb; font-size: 13px;">% Achieve</td>'
    td_focus = '<td style="padding: 10px 12px; text-align: right; font-weight: bold; color: #e60000; background-color: #f9fafb; border-right: 1px solid #e5e7eb; font-size: 13px;">Keep Focust</td>'
    
    for p, a in zip(plan_vals, act_vals):
        p_str = format_num(p) if p > 0 else ""
        a_str = format_num(a) if a > 0 else ""
        
        ach_pct = round(a / p * 100) if p > 0 else (100 if a > 0 else 0)
        
        if p == 0 and a == 0:
            ach_str = ""
        elif ach_pct >= 100:
            ach_str = f"<span style='color: #00b85c; font-weight: 600;'>▲ {ach_pct:.0f}%</span>"
        else:
            ach_str = f"<span style='color: #e60000; font-weight: 600;'>▼ {ach_pct:.0f}%</span>"
        
        foc_val = p - a
        foc_str = format_num(foc_val) if foc_val > 0 else ""
        
        td_base = 'style="padding: 10px 4px; text-align: center; border-right: 1px solid #e5e7eb; font-family: Arimo, sans-serif; font-size: 14px;"'
        td_plan += f'<td {td_base}><span style="color: #1f2937;">{p_str}</span></td>'
        td_so += f'<td {td_base}><span style="color: #1f2937;">{a_str}</span></td>'
        td_achieve += f'<td {td_base}>{ach_str}</td>'
        td_focus += f'<td {td_base}><span style="color: #e60000; font-weight: 600;">{foc_str}</span></td>'

    trend_table_html = (
        '<div style="overflow-x: auto; box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05); border-radius: 0.5rem; border: 1px solid #e5e7eb; margin-top: 10px; margin-bottom: 32px;">'
        '<table style="width: 100%; border-collapse: collapse; font-size: 14px; background-color: white; white-space: nowrap;">'
        '<thead style="border-bottom: 1px solid #e5e7eb;">'
        f'<tr>{th_html}</tr>'
        '</thead>'
        '<tbody class="divide-y divide-gray-100">'
        f'<tr class="hover:bg-gray-50 transition-colors">{td_plan}</tr>'
        f'<tr class="hover:bg-gray-50 transition-colors">{td_so}</tr>'
        f'<tr class="hover:bg-gray-50 transition-colors">{td_achieve}</tr>'
        f'<tr class="hover:bg-gray-50 transition-colors">{td_focus}</tr>'
        '</tbody>'
        '</table>'
        '</div>'
    )
    st.markdown(trend_table_html, unsafe_allow_html=True)
    st.markdown("<hr style='margin: 32px 0; border-color: #e5e7eb;'>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # ROW 2: 10-Year Historical Trend Chart
    # ---------------------------------------------------------
    st.markdown(f'<div class="section-title">📈 10-YEAR HISTORICAL TREND (PLAN vs ACTUAL)</div>', unsafe_allow_html=True)
    
    df_hist_plan = df_plan.copy()
    df_hist_so = df_so.copy()
    if selected_product != "ALL":
        df_hist_plan = df_hist_plan[df_hist_plan['Product'] == selected_product]
        df_hist_so = df_hist_so[df_hist_so['Product'] == selected_product]
    
    hist_plan_yr = df_hist_plan.groupby('Year')['PlanValue'].sum().reset_index()
    hist_so_yr = df_hist_so.groupby('Year')['ActualValue'].sum().reset_index()
    df_hist = pd.merge(hist_plan_yr, hist_so_yr, on='Year', how='outer').fillna(0)
    
    # ตรวจสอบว่าคอลัมน์ Year เป็นตัวเลข 100%
    df_hist['Year'] = pd.to_numeric(df_hist['Year'], errors='coerce').fillna(0).astype(int)
    
    # หาปีสิ้นสุด (ใช้ปีที่เลือก หรือปีปัจจุบันหากไม่ได้ระบุ) และคำนวณย้อนหลัง 10 ปี
    end_yr = selected_year if selected_year != "ALL" else current_year
    start_yr = end_yr - 9
    df_hist = df_hist[(df_hist['Year'] >= start_yr) & (df_hist['Year'] <= end_yr)]
    df_hist = df_hist.sort_values('Year')
    df_hist['YearStr'] = df_hist['Year'].astype(str)
    
    if df_hist.empty:
        st.info("ไม่มีข้อมูลย้อนหลัง 10 ปี")
    else:
        fig_hist = go.Figure()
        fig_hist.add_trace(go.Bar(
            x=df_hist['YearStr'], y=df_hist['PlanValue'],
            name='Plan/Target', marker_color='#474492',
            hovertemplate='<b>%{x}</b><br>Plan: %{y:,.0f}<extra></extra>'
        ))
        fig_hist.add_trace(go.Bar(
            x=df_hist['YearStr'], y=df_hist['ActualValue'],
            name='Actual', marker_color='#eb995b',
            hovertemplate='<b>%{x}</b><br>Actual: %{y:,.0f}<extra></extra>'
        ))
        
        fig_hist.update_layout(
            barmode='group',
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=0, r=0, t=10, b=0),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(family="Arimo")),
            xaxis=dict(showgrid=False, linecolor='#e5e7eb', tickfont=dict(color='#6b7280', family="Arimo")),
            yaxis=dict(
                showgrid=True, gridcolor='#e5e7eb', linecolor='white',
                tickfont=dict(color='#6b7280', family="Arimo"),
                tickformat='.2s'
            ),
            height=350,
            hovermode="x unified"
        )
        st.plotly_chart(fig_hist, use_container_width=True, config={'displayModeBar': False})
    
    st.markdown("<hr style='margin: 32px 0; border-color: #e5e7eb;'>", unsafe_allow_html=True)
    
    # ---------------------------------------------------------
    # ROW 3: TOP 10 Customers & Industries (Combined Tables)
    # ---------------------------------------------------------
    
    # ข้อมูลสำหรับ 1. ปีที่เลือก (Current Year/Selected Year)
    top10_data_current = filter_data(df_so, 'annual')
    
    df_top_cust_curr = pd.DataFrame()
    df_top_ind_curr = pd.DataFrame()
    if not top10_data_current.empty:
        df_top_cust_curr = top10_data_current.groupby('Customer')['ActualValue'].sum().reset_index().sort_values('ActualValue', ascending=False).head(10)
        if 'INDS' in top10_data_current.columns:
            df_top_ind_curr = top10_data_current.groupby('INDS')['ActualValue'].sum().reset_index().sort_values('ActualValue', ascending=False).head(10)
            
    # ข้อมูลสำหรับ 2. ภาพรวม 10 ปี (10-Year Historical)
    df_hist_so_top10 = df_so.copy()
    if selected_product != "ALL":
        df_hist_so_top10 = df_hist_so_top10[df_hist_so_top10['Product'] == selected_product]
    df_hist_so_top10['Year'] = pd.to_numeric(df_hist_so_top10['Year'], errors='coerce').fillna(0).astype(int)
    top10_data_10yr = df_hist_so_top10[(df_hist_so_top10['Year'] >= start_yr) & (df_hist_so_top10['Year'] <= end_yr)]

    df_top_cust_10yr = pd.DataFrame()
    df_top_ind_10yr = pd.DataFrame()
    if not top10_data_10yr.empty:
        df_top_cust_10yr = top10_data_10yr.groupby('Customer')['ActualValue'].sum().reset_index().sort_values('ActualValue', ascending=False).head(10)
        if 'INDS' in top10_data_10yr.columns:
            df_top_ind_10yr = top10_data_10yr.groupby('INDS')['ActualValue'].sum().reset_index().sort_values('ActualValue', ascending=False).head(10)

    col_combined_1, col_combined_2 = st.columns(2)
    
    with col_combined_1:
        year_title_disp = f"ปี {selected_year}" if selected_year != "ALL" else "ทุกปีรวมกัน"
        st.markdown(f'<div class="section-title">🏆 TOP 10 CUSTOMERS & INDUSTRIES (ประจำปี {year_title_disp})</div>', unsafe_allow_html=True)
        st.markdown(generate_combined_top10_html(df_top_cust_curr, df_top_ind_curr), unsafe_allow_html=True)

    with col_combined_2:
        year_range_title = f"{start_yr} - {end_yr}"
        st.markdown(f'<div class="section-title">🏆 TOP 10 CUSTOMERS & INDUSTRIES (ภาพรวมย้อนหลัง 10 ปี: {year_range_title})</div>', unsafe_allow_html=True)
        st.markdown(generate_combined_top10_html(df_top_cust_10yr, df_top_ind_10yr), unsafe_allow_html=True)


with tab3:
    # ------------------ ส่วนแสดงผล Overseas PO ------------------
    prod_title = selected_product if selected_product != 'ALL' else 'Total Company (All Products)'
    tab3_header = (
        '<div style="margin-bottom: 24px; padding-bottom: 12px; border-bottom: 1px solid #e5e7eb; font-family: Sarabun, sans-serif;">'
        f'<h2 style="font-size: 24px; font-weight: 700; color: #111827; margin: 0; font-family: Arimo, sans-serif;">{prod_title} - Overseas Purchase Orders</h2>'
        '</div>'
    )
    st.markdown(tab3_header, unsafe_allow_html=True)
    
    EXCHANGE_RATES = {
        'USD': 1.0,
        'EUR': 1.08,
        'GBP': 1.26,
        'THB': 0.0275, # ~36 THB/USD
        'JPY': 0.0066,
        'SGD': 0.74,
        'AUD': 0.65,
        'CNY': 0.14
    }
    
    def get_sym(c):
        mapping = {'USD': '$', 'EUR': '€', 'THB': '฿', 'GBP': '£', 'JPY': '¥', 'SGD': 'S$', 'AUD': 'A$', 'CNY': '¥', 'MIX': 'MIX'}
        return mapping.get(str(c).upper(), str(c).upper())
        
    def acc_fmt(val, curr, color="#1f2937", prefix=""):
        sym = get_sym(curr)
        # ปรับ format เป็น {:,.0f} แบบไม่มีทศนิยม
        return f'<div style="display: flex; justify-content: space-between; width: 100%; color: {color};"><span style="font-weight: normal; color: #9ca3af; margin-right: 12px;">{sym}</span><span>{prefix}{val:,.0f}</span></div>'

    def calculate_po_kpi(scope):
        f_plan = filter_data(df_factory_plan, scope)
        f_po = filter_data(df_po, scope)
        
        plan_curr_set = set(f_plan['Currency'].dropna().str.upper())
        target_curr = list(plan_curr_set)[0] if plan_curr_set else 'USD'
        if target_curr == 'NAN' or not target_curr: target_curr = 'USD'
        
        total_plan = f_plan['Amount'].sum() if not f_plan.empty else 0.0
        
        total_po_conv = 0.0
        if not f_po.empty:
            for _, row in f_po.iterrows():
                po_curr = str(row['Currency']).strip().upper()
                if not po_curr or po_curr == 'NAN': po_curr = 'USD'
                rate_from = EXCHANGE_RATES.get(po_curr, 1.0)
                rate_to = EXCHANGE_RATES.get(target_curr, 1.0)
                total_po_conv += row['ForeignAmount'] * (rate_from / rate_to)
                
        ach_pct = (total_po_conv / total_plan * 100) if total_plan > 0 else (100 if total_po_conv > 0 else 0)
        variance = total_po_conv - total_plan
        
        return {
            'plan': total_plan,
            'po': total_po_conv,
            'ach': ach_pct,
            'var': variance,
            'curr': target_curr
        }

    def render_po_summary_card(title_badge, data):
        sym = get_sym(data['curr'])
        
        if data['plan'] > 0:
            plan_str = f"{sym} {data['plan']:,.0f}"
            ach_str = f"{data['ach']:.1f}%"
            var_val = data['var']
            
            if var_val >= 0:
                var_str = f"+{var_val:,.0f}"
                var_color = "#00b85c"
            else:
                var_str = f"{var_val:,.0f}"
                var_color = "#e60000"
        else:
            plan_str = "No plan"
            ach_str = "<span style='color: #9ca3af; font-style: italic; font-weight: normal; font-size: 16px;'>-</span>"
            var_str = "<span style='color: #9ca3af; font-style: italic; font-weight: normal; font-size: 16px;'>-</span>"
            var_color = "#9ca3af"

        po_str = f"{sym}{data['po']:,.0f}"
        
        if plan_str == "No plan":
            plan_html = "<span style='color: #9ca3af; font-style: italic; font-weight: normal; font-size: 24px;'>No plan</span>"
        else:
            plan_html = plan_str
            
        html = (
            '<div style="background-color: white; border: 1px solid #e5e7eb; border-radius: 8px; text-align: center; box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05); font-family: \'Sarabun\', sans-serif; margin-bottom: 24px; display: flex; flex-direction: column; justify-content: space-between; height: calc(100% - 24px);">'
            '<div style="padding: 24px;">'
            f'<div style="background-color: #f3efff; color: #5b21b6; font-size: 13px; font-weight: bold; padding: 4px 16px; border-radius: 9999px; display: inline-block; margin-bottom: 20px;">{title_badge}</div>'
            f'<div style="font-size: 28px; font-weight: bold; line-height: 1; margin-bottom: 8px; font-family: \'Arimo\', sans-serif; color: #111827;">{plan_html}</div>'
            '<div style="font-size: 13px; color: #6b7280; font-style: italic;">Plan</div>'
            '</div>'
            '<div style="display: flex; border-top: 1px solid #e5e7eb; background-color: #ffffff; border-radius: 0 0 8px 8px;">'
            '<div style="flex: 1; border-right: 1px solid #e5e7eb; padding: 16px 8px;">'
            f'<div style="font-size: 22px; font-weight: bold; line-height: 1; margin-bottom: 6px; font-family: \'Arimo\', sans-serif; color: #111827;">{po_str}</div>'
            '<div style="font-size: 12px; color: #6b7280; font-style: italic;">PO Aboard</div>'
            '</div>'
            '<div style="flex: 1; border-right: 1px solid #e5e7eb; padding: 16px 8px;">'
            f'<div style="font-size: 22px; font-weight: bold; line-height: 1; margin-bottom: 6px; font-family: \'Arimo\', sans-serif; color: #111827;">{ach_str}</div>'
            '<div style="font-size: 12px; color: #6b7280; font-style: italic;">Achievement</div>'
            '</div>'
            '<div style="flex: 1; padding: 16px 8px;">'
            f'<div style="font-size: 22px; font-weight: bold; line-height: 1; margin-bottom: 6px; font-family: \'Arimo\', sans-serif; color: {var_color};">{var_str}</div>'
            f'<div style="font-size: 12px; color: {var_color}; font-style: italic;">Keep Focust</div>'
            '</div>'
            '</div>'
            '</div>'
        )
        return html

    if df_po.empty:
        st.warning("⚠️ ยังไม่มีข้อมูล Overseas PO! กรุณานำ URL หรือ ID ของไฟล์ PO จาก Google Drive มาวางในช่องที่เมนูด้านซ้ายมือ (Sidebar) เพื่อโหลดข้อมูลครับ")
    else:
        # กรองข้อมูลสำหรับรายการบิล
        summary_po = filter_data(df_po, 'annual')
        summary_fplan = filter_data(df_factory_plan, 'annual')
        
        list_po = summary_po.copy()
        if selected_month != "ALL":
            list_po = list_po[list_po['Month'] == selected_month]

        # ---------------------------------------------------------
        # แสดงผล 3 Cards สรุปยอด (แทนที่ Yearly Column แบบเก่า)
        # ---------------------------------------------------------
        po_kpi_period = calculate_po_kpi('period')
        po_kpi_ytd = calculate_po_kpi('ytd')
        po_kpi_annual = calculate_po_kpi('annual')
        
        thai_months_full = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
        th_month_full_po = "ทุกเดือน" if selected_month == "ALL" else f"เดือน{thai_months_full[selected_month-1]}"
        th_month_short_po = "ม.ค. - ธ.ค." if selected_month == "ALL" else f"ม.ค. - {thai_months[selected_month-1]}"
        year_str_po = "ทุกปี" if selected_year == "ALL" else f"ปี {selected_year}"
        
        badge_period_po = f"{th_month_full_po} | {year_str_po}"
        badge_ytd_po = f"สะสม {th_month_short_po} | {year_str_po}"
        badge_annual_po = f"รวมทั้งปี | {year_str_po}"
        
        col_po1, col_po2, col_po3 = st.columns(3)
        with col_po1: st.markdown(render_po_summary_card(badge_period_po, po_kpi_period), unsafe_allow_html=True)
        with col_po2: st.markdown(render_po_summary_card(badge_ytd_po, po_kpi_ytd), unsafe_allow_html=True)
        with col_po3: st.markdown(render_po_summary_card(badge_annual_po, po_kpi_annual), unsafe_allow_html=True)


        # ---------------------------------------------------------
        # ตารางสรุป 12 เดือน (12 Month Summary)
        # ---------------------------------------------------------
        monthly_summary = {m: {'fplan_amt': 0, 'fplan_curr': set(), 'foreign': 0, 'foreign_converted': 0, 'thb': 0, 'count': 0, 'currencies': set()} for m in range(1, 13)}
        
        for _, row in summary_fplan.iterrows():
            m = safe_int(row['Month'])
            if 1 <= m <= 12:
                monthly_summary[m]['fplan_amt'] += row['Amount']
                c = str(row['Currency']).strip().upper()
                if c and c != 'NAN':
                    monthly_summary[m]['fplan_curr'].add(c)

        for _, row in summary_po.iterrows():
            m = safe_int(row['Month'])
            if 1 <= m <= 12:
                target_curr = 'USD'
                if monthly_summary[m]['fplan_curr']:
                    target_curr = list(monthly_summary[m]['fplan_curr'])[0]
                    
                po_curr = str(row['Currency']).strip().upper()
                if not po_curr or po_curr == 'NAN': po_curr = 'USD'
                
                rate_from = EXCHANGE_RATES.get(po_curr, 1.0)
                rate_to = EXCHANGE_RATES.get(target_curr, 1.0)
                converted_amt = row['ForeignAmount'] * (rate_from / rate_to)
                
                monthly_summary[m]['foreign'] += row['ForeignAmount']
                monthly_summary[m]['foreign_converted'] += converted_amt
                monthly_summary[m]['thb'] += row['THBAmount']
                monthly_summary[m]['count'] += 1
                
                monthly_summary[m]['currencies'].add(po_curr)
                    
        eng_months_upper = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

        th_html = '<th style="padding: 14px 16px; text-align: center; font-weight: 700; width: 180px; border-right: 1px solid rgba(255,255,255,0.2); font-size: 14px;">DESCRIPTION</th>'
        for i, m in enumerate(eng_months_upper):
            bg_hl = "background-color: #5b21b6;" if selected_month == (i+1) else ""
            th_html += f'<th style="padding: 14px 10px; text-align: right; font-weight: 700; border-right: 1px solid rgba(255,255,255,0.2); min-width: 110px; font-size: 14px; {bg_hl}">{m}</th>'
        
        desc_td_base = 'style="padding: 12px 16px; text-align: right; font-weight: 700; color: #1f2937; border-right: 1px solid #e5e7eb; font-size: 15px;"'
        row_plan = f'<td {desc_td_base}>Plan to Factory</td>'
        row_origin = f'<td {desc_td_base}>PO to Factory (Origin)</td>'
        row_thb = f'<td {desc_td_base}>PO to Factory (THB)</td>'
        row_count = f'<td {desc_td_base}>Count PO</td>'
        row_achieve = f'<td {desc_td_base}>% Achieve</td>'
        row_focus = f'<td style="padding: 12px 16px; text-align: right; font-weight: 700; color: #e60000; border-right: 1px solid #e5e7eb; font-size: 15px;">Keep Focust</td>'

        for m in range(1, 13):
            data = monthly_summary[m]
            p_val = data['fplan_amt']
            f_val = data['foreign'] # ค่าที่แสดงผลดิบ
            f_val_conv = data['foreign_converted'] # ค่าที่ใช้คำนวณเปรียบเทียบข้ามสกุลเงิน
            t_val = data['thb']
            c_val = data['count']
            
            currs = list(data['currencies'])
            c_str = currs[0] if len(currs) == 1 else ('MIX' if len(currs) > 1 else 'USD')
            if not data['currencies']: c_str = 'USD'
            
            fp_currs = list(data['fplan_curr'])
            fp_c_str = fp_currs[0] if len(fp_currs) == 1 else ('MIX' if len(fp_currs) > 1 else 'USD')
            if not data['fplan_curr']: fp_c_str = 'USD'
            
            # คำนวณ % Achieve ตามยอดที่แปลงสกุลเงินให้เป็นฐานเดียวกันแล้ว
            ach_pct = round(f_val_conv / p_val * 100) if p_val > 0 else (100 if f_val_conv > 0 else 0)
            foc_val = p_val - f_val_conv
            
            bg_col = "background-color: #eef2ff;" if selected_month == m else ""
            td_base = f'<td style="padding: 12px 10px; text-align: right; font-weight: 600; font-family: Arimo, sans-serif; font-size: 16px; border-right: 1px solid #e5e7eb; {bg_col}">'
            
            if p_val > 0:
                row_plan += f'{td_base}{acc_fmt(p_val, fp_c_str)}</td>'
            else:
                row_plan += f'{td_base}<span style="color: #9ca3af; font-style: italic; font-weight: 400; font-size: 14px;">No plan</span></td>'
            
            # หากเป็น MIX ให้แสดงผลเป็นยอดที่แปลงค่าเงินแล้ว เพื่อไม่ให้บวกเงินดิบปนกัน
            if c_str == 'MIX':
                ori_html = acc_fmt(f_val_conv, fp_c_str) if f_val_conv > 0 else ""
            else:
                ori_html = acc_fmt(f_val, c_str) if f_val > 0 else ""
            
            row_origin += f'{td_base}{ori_html}</td>'
            
            thb_html = acc_fmt(t_val, 'THB') if t_val > 0 else ""
            row_thb += f'{td_base}{thb_html}</td>'
            
            count_fmt = f"{c_val}" if c_val > 0 else ""
            row_count += f'{td_base}<span style="color: #1f2937;">{count_fmt}</span></td>'
            
            if p_val == 0:
                row_achieve += f'{td_base}<span style="color: #9ca3af; font-style: italic; font-weight: 400; font-size: 14px;">No plan</span></td>'
            elif ach_pct >= 100:
                ach_fmt = f"<span style='color: #00b85c;'>▲ {ach_pct:.0f}%</span>"
                row_achieve += f'{td_base}{ach_fmt}</td>'
            else:
                ach_fmt = f"<span style='color: #e60000;'>▼ {ach_pct:.0f}%</span>"
                row_achieve += f'{td_base}{ach_fmt}</td>'
            
            if p_val == 0 and f_val_conv == 0:
                row_focus += f'{td_base}</td>'
            elif foc_val > 0: # ยอดเป้าหมายมากกว่ายอดซื้อ (ขาด)
                row_focus += f'{td_base}{acc_fmt(foc_val, fp_c_str, color="#e60000")}</td>'
            else:
                row_focus += f'{td_base}</td>'
            
        # แปลงเป็น HTML อย่างระมัดระวัง พร้อมบังคับ white-space: nowrap ไม่ให้ปัดขึ้นบรรทัดใหม่
        summary_table_html = (
            '<div style="overflow-x: auto; box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1); border-radius: 8px; border: 1px solid #e5e7eb; margin-bottom: 8px;">'
            '<table style="width: 100%; border-collapse: collapse; font-size: 14px; background-color: white; white-space: nowrap;">'
            '<thead style="background-color: #6366f1; color: white;">'
            f'<tr>{th_html}</tr>'
            '</thead>'
            '<tbody class="divide-y divide-gray-200">'
            f'<tr class="hover:bg-gray-50 transition-colors">{row_plan}</tr>'
            f'<tr class="hover:bg-gray-50 transition-colors">{row_origin}</tr>'
            f'<tr class="hover:bg-gray-50 transition-colors">{row_thb}</tr>'
            f'<tr class="hover:bg-gray-50 transition-colors">{row_count}</tr>'
            f'<tr class="hover:bg-gray-50 transition-colors">{row_achieve}</tr>'
            f'<tr class="hover:bg-gray-50 transition-colors">{row_focus}</tr>'
            '</tbody>'
            '</table>'
            '</div>'
        )
        st.markdown(summary_table_html, unsafe_allow_html=True)
        st.markdown("<p style='font-size: 12px; color: #6b7280; margin-top: 4px; margin-bottom: 32px; font-family: Sarabun, sans-serif;'>* % Achieve, Keep Focust มีการปรับอัตราแลกเปลี่ยนข้ามสกุลเงินอัตโนมัติเพื่อให้การคำนวณสอดคล้องกัน (Base: อิงตามสกุลเงินของแผน)</p>", unsafe_allow_html=True)


        # ---------------------------------------------------------
        # ตารางรายการ PO (PO Details)
        # ---------------------------------------------------------
        st.markdown("<h4 style='font-size: 14px; font-weight: 600; color: #374151; margin-bottom: 8px; font-family: Sarabun, sans-serif;'>PO Details (Selected Month)</h4>", unsafe_allow_html=True)

        # สร้างตาราง PO Details HTML แบบบรรทัดต่อบรรทัด
        po_table_html = (
            '<div style="border-radius: 8px; overflow: hidden; border: 1px solid #e5e7eb; box-shadow: 0 1px 2px rgba(0,0,0,0.05); background: white;">'
            '<div style="overflow-x: auto; max-height: 650px;">'
            '<table class="po-table">'
            '<thead style="position: sticky; top: 0; z-index: 1;">'
            '<tr>'
            '<th>DATE</th>'
            '<th>PO NO</th>'
            '<th>SO</th>'
            '<th>PRODUCT</th>'
            '<th>SUPPLIER</th>'
            '<th>OWNER</th>'
            '<th style="min-width: 140px;">AMOUNT (FOREIGN)</th>'
            '<th class="text-center">CURR.</th>'
            '<th style="min-width: 140px;">THB EQV.</th>'
            '</tr>'
            '</thead>'
            '<tbody>'
        )
        
        # จำกัดการแสดงผลไม่เกิน 500 แถวเพื่อไม่ให้หน้าเพจค้าง
        display_limit = 500
        for i, row in list_po.head(display_limit).iterrows():
            po_table_html += (
                '<tr>'
                f'<td style="color: #6b7280; white-space: nowrap;">{row["Date"]}</td>'
                f'<td style="white-space: nowrap;"><a href="#" class="po-link">{row["PONo"]}</a></td>'
                f'<td style="color: #4f46e5; font-weight: 600; white-space: nowrap;">{row["SO"]}</td>'
                f'<td style="max-width: 100px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">{row["Product"]}</td>'
                f'<td style="max-width: 250px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: #6b7280;">{row["Supplier"]}</td>'
                f'<td style="max-width: 150px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: #374151;">{row["Owner"]}</td>'
                f'<td style="padding: 8px 12px; font-family: Arimo, sans-serif; font-size: 15px;">{acc_fmt(row["ForeignAmount"], row["Currency"], color="#4b5563")}</td>'
                f'<td class="text-center"><span class="po-badge">{row["Currency"]}</span></td>'
                f'<td style="padding: 8px 12px; font-family: Arimo, sans-serif; font-size: 15px;">{acc_fmt(row["THBAmount"], "THB", color="#1f2937")}</td>'
                '</tr>'
            )
            
        if len(list_po) > display_limit:
            po_table_html += f'<tr><td colspan="9" style="text-align: center; color: #9ca3af; font-size: 12px; padding: 12px; font-family: Sarabun, sans-serif;">... และรายการอื่นๆ อีก {len(list_po) - display_limit} รายการ (แสดงผลสูงสุด {display_limit} รายการ) ...</td></tr>'
            
        po_table_html += "</tbody></table></div></div>"
        st.markdown(po_table_html, unsafe_allow_html=True)