import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
from supabase import create_client, Client

# ==========================================
# 1. 页面基础设置
# ==========================================
st.set_page_config(page_title="博途好物 ERP | 旗舰版", page_icon="✨", layout="wide")

# ==========================================
# 2. 数据库连接与智能容错读写
# ==========================================
@st.cache_resource
def init_connection():
    try:
        url = st.secrets["supabase"]["url"]
        key = st.secrets["supabase"]["key"]
        return create_client(url, key)
    except Exception:
        return None

supabase = init_connection()

# 智能数据加载函数
def load_data_safely(table_name, default_df):
    if supabase is None:
        return default_df
    try:
        response = supabase.table(table_name).select("*").execute()
        if response.data and len(response.data) > 0:
            return pd.DataFrame(response.data)
        else:
            return default_df
    except Exception:
        return default_df

# 默认安全备用数据
default_users = pd.DataFrame({
    "登录账号": ["admin", "staff01"],
    "登录密码": ["botu888", "123456"],
    "员工姓名": ["系统管理员", "运营专员A"],
    "权限角色": ["Admin", "Staff"]
})

default_inventory = pd.DataFrame({
    "SKU": ["BT-A001", "BT-A002"], 
    "商品名称": ["便携式露营灯", "户外折叠椅"], 
    "实际库存": [120, 15], 
    "在途库存": [200, 0]
})

default_orders = pd.DataFrame({
    "订单号": ["AMZ-1001", "AMZ-1002"], 
    "平台": ["Amazon US", "Shopify"], 
    "状态": ["待发货", "已完成"], 
    "SKU": ["BT-A001", "BT-A002"]
})

# ==========================================
# 3. CSS 样式
# ==========================================
premium_ui = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    .stApp { background-color: #f8fafc; font-family: 'Inter', -apple-system, sans-serif; }
    
    header[data-testid="stHeader"] { display: none !important; }
    [class*="viewerBadge"] { display: none !important; }
    footer { display: none !important; }

    .premium-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 24px 40px; border-radius: 12px; margin-top: 20px; margin-bottom: 10px; position: relative; 
        box-shadow: 0 10px 20px -5px rgba(0, 0, 0, 0.15); display: flex; justify-content: space-between; align-items: center;
    }
    .premium-header::before { content: ''; position: absolute; left: 0; top: 0; height: 100%; width: 5px; background: #3b82f6; border-top-left-radius: 12px; border-bottom-left-radius: 12px;}
    .header-left h1 { color: #ffffff !important; font-size: 26px !important; margin: 0; letter-spacing: 1px;}
    .header-left p { color: #94a3b8 !important; font-size: 14px; margin-top: 6px; font-weight: 400; }
    
    .header-right { display: flex; gap: 16px; align-items: center; }
    .tool-icon { background: rgba(255, 255, 255, 0.08); padding: 8px 16px; border-radius: 8px; color: #e2e8f0; font-size: 14px; font-weight: 500; border: 1px solid rgba(255, 255, 255, 0.1); }
    .avatar { background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); color: white; width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 16px; box-shadow: 0 0 0 3px rgba(59,130,246,0.3); }

    div[data-testid="metric-container"] { background: #ffffff; border: 1px solid #e2e8f0; padding: 20px; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
    div[data-testid="stMetricValue"] { color: #0f172a !important; font-size: 32px !important; font-weight: 800 !important; }
    
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { padding-top: 10px; padding-bottom: 10px; padding-left: 20px; padding-right: 20px; border-radius: 8px 8px 0 0; font-weight: 600; font-size: 16px; }
    
    .login-wrapper { background: white; padding: 40px; border-radius: 16px; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1); border: 1px solid #f1f5f9; margin-top: 50px; }
</style>
"""
st.markdown(premium_ui, unsafe_allow_html=True)

# ==========================================
# 4. 安全登录验证
# ==========================================
df_users = load_data_safely("db_users", default_users)

if 'logged_in' not in st.session_state:
    token = st.query_params.get("token")
    if token and not df_users.empty and '登录账号' in df_users.columns:
        match = df_users[df_users['登录账号'] == token]
        if not match.empty:
            st.session_state.logged_in = True
            st.session_state.current_user = match.iloc[0].to_dict()
        else:
            st.session_state.logged_in = False
    else:
        st.session_state.logged_in = False

if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("<div class='login-wrapper'>", unsafe_allow_html=True)
        st.markdown("<h2 style='text-align: center; color: #0f172a; margin-bottom: 30px;'>博途好物中枢系统</h2>", unsafe_allow_html=True)
        with st.form("login_form"):
            username = st.text_input("工号 / 邮箱", placeholder="如: admin")
            password = st.text_input("访问秘钥", type="password", placeholder="如: botu888")
            st.markdown("<br>", unsafe_allow_html=True)
            submit_button = st.form_submit_button("安全验证", use_container_width=True)
            
            if submit_button:
                if not df_users.empty and '登录账号' in df_users.columns and '登录密码' in df_users.columns:
                    match = df_users[(df_users['登录账号'] == username) & (df_users['登录密码'] == password)]
                    if not match.empty:
                        st.session_state.logged_in = True
                        st.session_state.current_user = match.iloc[0].to_dict()
                        st.query_params["token"] = username 
                        st.rerun() 
                    else:
                        st.error("⚠️ 账号或密码错误。")
                else:
                    st.error("⚠️ 用户数据加载异常。")
        st.markdown("</div>", unsafe_allow_html=True)

# ==========================================
# 5. ERP 核心主界面 (支持在线修改与云端同步)
# ==========================================
else:
    user = st.session_state.current_user 
    avatar_char = user.get('员工姓名', '管')[0] 

    st.markdown(f"""
    <div class="premium-header">
        <div class="header-left">
            <h1>✨ 惠州博途好物贸易有限公司</h1>
            <p>Global ERP System | 当前在线：{user.get('员工姓名', '管理员')} ({user.get('权限角色', 'Admin')})</p >
        </div>
        <div class="header-right">
            <div class="tool-icon">🟢 云数据库双向同步中</div>
            <div class="avatar" title="{user.get('员工姓名', '管理员')}">{avatar_char}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col_space, col_exit = st.columns([8, 1])
    with col_exit:
        if st.button("🚪 退出登录", use_container_width=True):
            st.session_state.logged_in = False
            if "token" in st.query_params:
                del st.query_params["token"]
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    tab1, tab2, tab3, tab4 = st.tabs(["📊 商业大盘 (Dashboard)", "🛒 履约与订单", "📦 智能仓储", "⚙️ 账号与权限管理"])
    
    with tab1:
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True) 
        col1, col2, col3, col4 = st.columns(4)
        with col1: st.metric(label="今日总订单量", value="328", delta="↑ 12%")
        with col2: st.metric(label="今日营收 ($)", value="14,250", delta="↑ $1,200")
        with col3: st.metric(label="待履约包裹", value="45", delta="需加急", delta_color="inverse")
        with col4: st.metric(label="高危断货 SKU", value="3", delta="紧急补货", delta_color="inverse")
        
        st.markdown("<br>", unsafe_allow_html=True)
        row2_col1, row2_col2 = st.columns([2.5, 1])
        with row2_col1:
            st.markdown("#### 📈 近 7 日营收趋势")
            chart_data = pd.DataFrame(np.random.randn(7, 3) * 1000 + 5000, columns=['北美站 (US)', '欧洲站 (UK)', '独立站'], index=(pd.date_range(end=datetime.today(), periods=7)).strftime('%m-%d'))
            st.line_chart(chart_data)
        with row2_col2:
            st.markdown("#### 🔔 系统警报中心")
            st.success("✅ **云端双向同步就绪** \n\n 现在您在下方修改库存或账号后，点击保存按钮即可永久写入云端！")
            
    with tab2:
        st.markdown("### 🛒 订单履约中心")
        df_orders = load_data_safely("db_orders", default_orders)
        st.dataframe(df_orders, use_container_width=True, height=350)

    # 📦 智能仓储：支持直接双击修改，并能一键保存到云端数据库！
    with tab3:
        st.markdown("### 📦 实时库存快照 (支持直接修改并在下方保存)")
        df_inventory = load_data_safely("db_inventory", default_inventory)
        
        # 使用可编辑表格
        edited_inventory = st.data_editor(df_inventory, use_container_width=True, num_rows="dynamic", height=350, key="inv_edit")
        
        if st.button("💾 保存库存修改到云端", type="primary"):
            if supabase is not None:
                try:
                    records = edited_inventory.to_dict(orient="records")
                    # 同步到 Supabase 数据库
                    supabase.table("db_inventory").upsert(records).execute()
                    st.success("🎉 库存数据已成功实时同步至云数据库！刷新网页也不会丢失了。")
                except Exception as e:
                    st.error(f"❌ 同步失败，请检查云端表结构: {e}")
            else:
                st.warning("⚠️ 当前处于离线备用模式，无法写入云端。")

    # ⚙️ 账号与权限管理：管理员可在线增删改员工账号
    with tab4:
        if user.get('权限角色') == 'Admin':
            st.markdown("### 👥 员工与子账号管理 (超级管理员模式)")
            df_users_display = load_data_safely("db_users", default_users)
            
            edited_users = st.data_editor(df_users_display, use_container_width=True, num_rows="dynamic", height=300, key="user_edit")
            
            if st.button("💾 保存账号设置到云端", type="primary"):
                if supabase is not None:
                    try:
                        records = edited_users.to_dict(orient="records")
                        supabase.table("db_users").upsert(records).execute()
                        st.success("🎉 员工账号与权限配置已永久生效！")
                    except Exception as e:
                        st.error(f"❌ 保存失败: {e}")
                else:
                    st.warning("⚠️ 当前处于离线备用模式。")
        else:
            st.error("🔒 权限拦截：您当前的身份是普通员工，无法访问系统设置模块。")
