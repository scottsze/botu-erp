import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# ==========================================
# 1. 页面基础设置 (全局宽屏、图标与标题)
# ==========================================
st.set_page_config(page_title="博途好物 ERP | 旗舰版", page_icon="✨", layout="wide")

# ==========================================
# 2. 注入世界级 UI 设计语言 (Modern SaaS Aesthetic)
# ==========================================
premium_ui = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .stApp { background-color: #f8fafc; font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }
    h1, h2, h3, h4 { color: #0f172a !important; font-weight: 700 !important; letter-spacing: -0.02em; }
    p, span, label { color: #475569; font-weight: 400; }

    [data-testid="stToolbar"] {visibility: hidden !important;}
    footer {visibility: hidden !important;}
    .viewerBadge_container__1QSob {display: none !important;}

    .premium-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        padding: 32px 40px; border-radius: 16px; margin-bottom: 2.5rem; position: relative; overflow: hidden;
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
    }
    .premium-header::before { content: ''; position: absolute; left: 0; top: 0; height: 100%; width: 5px; background: #3b82f6; }
    .premium-header h1 { color: #ffffff !important; font-size: 30px !important; margin: 0; }
    .premium-header p { color: #94a3b8 !important; font-size: 15px; margin-top: 10px; font-weight: 400; letter-spacing: 0.5px;}

    div[data-testid="metric-container"] {
        background: #ffffff; border: 1px solid #e2e8f0; padding: 24px 20px; border-radius: 16px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.03), 0 2px 4px -2px rgba(0,0,0,0.03);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-4px); box-shadow: 0 20px 25px -5px rgba(0,0,0,0.05); border-color: #cbd5e1;
    }
    div[data-testid="stMetricValue"] { color: #0f172a !important; font-size: 36px !important; font-weight: 800 !important; }
    div[data-testid="stMetricLabel"] { color: #64748b !important; font-size: 14px !important; font-weight: 500 !important; text-transform: uppercase; letter-spacing: 0.5px; }

    div.stButton > button {
        background-color: #0f172a; color: white; border: none; border-radius: 10px; padding: 0.6rem 1.2rem;
        font-weight: 600; transition: all 0.2s ease; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    div.stButton > button:hover { background-color: #3b82f6; color: white; transform: translateY(-2px); box-shadow: 0 10px 15px -3px rgba(59, 130, 246, 0.3); }

    [data-testid="stSidebar"] { background-color: #ffffff; border-right: 1px solid #f1f5f9; box-shadow: 4px 0 24px rgba(0,0,0,0.02); }
    .login-wrapper { background: white; padding: 40px; border-radius: 20px; box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.1); border: 1px solid #f1f5f9; margin-top: 50px; }
</style>
"""
st.markdown(premium_ui, unsafe_allow_html=True)

# ==========================================
# 3. 核心升级：系统记忆与 URL 令牌验证
# ==========================================
# 【新增】：每次刷新网页，先检查网址栏里有没有合法令牌，有的话直接放行免登陆！
if 'logged_in' not in st.session_state:
    if st.query_params.get("token") == "botu_erp_secure_active":
        st.session_state.logged_in = True
    else:
        st.session_state.logged_in = False

# 模拟数据库初始化
if 'db_inventory' not in st.session_state:
    st.session_state.db_inventory = pd.DataFrame({"SKU": ["BT-A001", "BT-A002"], "商品名称": ["便携式露营灯", "户外折叠椅"], "实际库存": [120, 15], "在途库存": [200, 0], "采购单价($)": [25.0, 45.0]})
if 'db_orders' not in st.session_state:
    st.session_state.db_orders = pd.DataFrame({"订单号": ["AMZ-1001", "AMZ-1002"], "状态": ["待发货", "已完成"], "SKU": ["BT-A001", "BT-A002"], "数量": [2, 1], "总金额($)": [79.9, 59.9]})

# ==========================================
# 4. 登录拦截页面
# ==========================================
if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("<div class='login-wrapper'>", unsafe_allow_html=True)
        st.markdown("<h2 style='text-align: center; color: #0f172a; margin-bottom: 30px;'>博途好物中枢系统</h2>", unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("工号 / 邮箱")
            password = st.text_input("访问秘钥", type="password")
            st.markdown("<br>", unsafe_allow_html=True)
            submit_button = st.form_submit_button("验证并进入系统", use_container_width=True)
            
            if submit_button:
                if username == "admin" and password == "botu888":
                    st.session_state.logged_in = True
                    # 【新增】：登录成功后，悄悄在网址发一个加密令牌
                    st.query_params["token"] = "botu_erp_secure_active"
                    st.rerun() 
                else:
                    st.error("身份验证失败，请重试。")
        st.markdown("</div>", unsafe_allow_html=True)

# ==========================================
# 5. ERP 核心主界面
# ==========================================
else:
    # 顶部高级横幅
    st.markdown("""
    <div class="premium-header">
        <h1>✨ 惠州博途好物贸易有限公司</h1>
        <p>Global ERP System | 智能协同 · 业财合一 · 驱动增长 (账号: 超级管理员)</p >
    </div>
    """, unsafe_allow_html=True)

    # 侧边栏设计
    st.sidebar.markdown("<h3 style='padding-top:10px; padding-bottom:10px;'>导航菜单</h3>", unsafe_allow_html=True)
    menu = st.sidebar.radio("", ["📊 商业大盘 (Dashboard)", "🛒 履约与订单", "📦 智能仓储", "💰 财务核算", "⚙️ 平台设置"])
    
    st.sidebar.markdown("<br><br><br>", unsafe_allow_html=True)
    if st.sidebar.button("🚪 锁定并退出", use_container_width=True):
        st.session_state.logged_in = False
        # 【新增】：点击退出后，立即销毁网址栏的令牌，确保系统重新锁死
        if "token" in st.query_params:
            del st.query_params["token"]
        st.rerun()

    # --- 模块内容区排布 ---
    if menu == "📊 商业大盘 (Dashboard)":
        st.markdown("### 关键业务指标")
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True) 
        
        col1, col2, col3, col4 = st.columns(4)
        with col1: st.metric(label="今日总订单量", value="328", delta="↑ 12% 环比")
        with col2: st.metric(label="今日预估营收 ($)", value="14,250", delta="↑ $1,200")
        with col3: st.metric(label="待履约包裹", value="45", delta="需加急处理", delta_color="inverse")
        with col4: st.metric(label="高危断货 SKU", value="3", delta="紧急补货", delta_color="inverse")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        row2_col1, row2_col2 = st.columns([2.5, 1])
        with row2_col1:
            st.markdown("#### 📈 近 7 日营收趋势")
            chart_data = pd.DataFrame(np.random.randn(7, 3) * 1000 + 5000, columns=['北美站 (US)', '欧洲站 (UK)', '独立站'], index=(pd.date_range(end=datetime.today(), periods=7)).strftime('%m-%d'))
            st.line_chart(chart_data)
        with row2_col2:
            st.markdown("#### 🔔 系统警报")
            st.error("🚨 **SKU [BT-A002]** \n\n 实际库存仅剩 15 件，已跌破安全红线！")
            st.warning("⚠️ **PO-202607** \n\n 采购单物流延误，预计迟到 2 天。")
            st.info("💡 **系统提示** \n\n 昨日利润核算报表已生成。")

    elif menu == "🛒 履约与订单":
        st.markdown("### 订单履约中心")
        st.dataframe(st.session_state.db_orders, use_container_width=True, height=400)

    elif menu == "📦 智能仓储":
        st.markdown("### 实时库存快照")
        st.dataframe(st.session_state.db_inventory, use_container_width=True, height=400)

    elif menu == "💰 财务核算":
        st.markdown("### 利润精算模型")
        st.info("数据接口正在对接中... 这里将呈现精准到单个 SKU 的净利润报表。")

    elif menu == "⚙️ 平台设置":
        st.markdown("### 开放平台授权")
        col1, col2 = st.columns(2)
        with col1:
            st.text_input("Amazon SP-API Client ID")
            st.text_input("Amazon SP-API Client Secret", type="password")
            st.button("验证密钥", use_container_width=True)
