import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# ==========================================
# 1. 页面基础设置 (必须在第一行)
# ==========================================
st.set_page_config(page_title="博途好物 ERP | 登录", page_icon="🌍", layout="wide")

# 自定义 CSS 打造清爽商务 UI (含登录框样式与隐藏默认组件)
saas_style = """
<style>
    /* 基础样式 */
    .stApp { background-color: #f4f6f9; color: #333333; font-family: 'Helvetica Neue', Arial, sans-serif; }
    .top-header { background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%); color: white; padding: 15px 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    .top-header h1 { margin: 0; font-size: 24px; font-weight: 600; color: white !important;}
    .top-header p { margin: 5px 0 0 0; font-size: 14px; opacity: 0.8; }
    div[data-testid="metric-container"] { background-color: white; border: 1px solid #e0e6ed; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    [data-testid="stSidebar"] { background-color: #ffffff; border-right: 1px solid #eaedf1; }
    .login-title { text-align: center; color: #1e3c72; font-weight: bold; margin-bottom: 20px; }
    
    /* [关键安全加固] 彻底隐藏右上角的 Streamlit 默认菜单栏、GitHub 图标和页脚 */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="stHeader"] {display: none;}
    footer {visibility: hidden;}
</style>
"""
st.markdown(saas_style, unsafe_allow_html=True)

# ==========================================
# 2. 状态初始化：登录状态与数据库
# ==========================================
# 初始化登录状态
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

# 初始化模拟数据库
if 'db_inventory' not in st.session_state:
    st.session_state.db_inventory = pd.DataFrame({"SKU": ["BT-A001", "BT-A002"], "商品名称": ["便携式露营灯", "户外折叠椅"], "实际库存": [120, 15], "在途库存": [200, 0], "采购价": [25.0, 45.0]})
if 'db_orders' not in st.session_state:
    st.session_state.db_orders = pd.DataFrame({"订单号": ["AMZ-1001", "AMZ-1002"], "状态": ["待发货", "已完成"], "SKU": ["BT-A001", "BT-A002"], "数量": [2, 1], "总金额($)": [79.9, 59.9]})

# ==========================================
# 3. 登录拦截页面
# ==========================================
if not st.session_state.logged_in:
    # 居中显示登录框
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        st.markdown("<br><br><br><br>", unsafe_allow_html=True) # 留白占位
        st.markdown("<h2 class='login-title'>🌍 博途好物 ERP 系统</h2>", unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("👤 员工账号")
            password = st.text_input("🔑 登录密码", type="password")
            submit_button = st.form_submit_button("安全登录", use_container_width=True)
            
            if submit_button:
                # [账号密码设置处] 这里可以修改为您想要的账号和密码
                if username == "botuhaowu888" and password == "botu888":
                    st.session_state.logged_in = True
                    st.rerun() # 重新加载页面，进入系统
                else:
                    st.error("⚠️ 账号或密码错误，请重试或联系 IT 部门。")

# ==========================================
# 4. ERP 核心主界面 (只有登录成功才会走到这里)
# ==========================================
else:
    st.markdown("""
    <div class="top-header">
        <h1>🌍 惠州博途好物贸易有限公司 - 全球业务管理 ERP</h1>
        <p>多平台互联 | 智能仓储 | 业财一体化数据中枢 (当前账号: 管理员)</p >
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.title("📋 业务菜单")
    menu = st.sidebar.radio("请选择工作模块：", ["🏠 首页工作台 (Dashboard)", "🛒 订单处理模块", "📦 采购与库存", "💰 财务与利润分析", "⚙️ 系统与API设置"])
    
    # 增加一个退出登录按钮
    st.sidebar.divider()
    if st.sidebar.button("🚪 退出登录", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

    # --- 以下是各模块的具体内容 ---
    if menu == "🏠 首页工作台 (Dashboard)":
        st.markdown("### 📊 今日业务概览 (数据实时更新)")
        col1, col2, col3, col4 = st.columns(4)
        with col1: st.metric(label="今日总订单量 (单)", value="328", delta="↑ 12%")
        with col2: st.metric(label="今日预估销售额 ($)", value="14,250.00", delta="↑ $1,200")
        with col3: st.metric(label="待处理发货单", value="45", delta="需今日发出", delta_color="inverse")
        with col4: st.metric(label="库存告警 SKU", value="3", delta="严重断货风险", delta_color="inverse")
        
        row2_col1, row2_col2 = st.columns([2, 1])
        with row2_col1:
            st.markdown("#### 📈 近 7 日各店铺销售趋势 (模拟)")
            chart_data = pd.DataFrame(np.random.randn(7, 3) * 1000 + 5000, columns=['北美站 (US)', '欧洲站 (UK)', '独立站'], index=(pd.date_range(end=datetime.today(), periods=7)).strftime('%m-%d'))
            st.line_chart(chart_data)
        with row2_col2:
            st.markdown("#### 🔔 紧急待办事项")
            st.error("🚨 **库存预警**：SKU [BT-A002] 实际库存仅剩 15 件！")
            st.warning("⚠️ **采购异常**：单号 PO-202607 仍在途中。")

    elif menu == "🛒 订单处理模块":
        st.markdown("### 🛒 订单履约中心")
        st.dataframe(st.session_state.db_orders, use_container_width=True)

    elif menu == "📦 采购与库存":
        st.markdown("### 📦 智能仓储与采购预警")
        st.dataframe(st.session_state.db_inventory, use_container_width=True)

    elif menu == "💰 财务与利润分析":
        st.markdown("### 💰 业财一体化分析")
        st.info("研发中：对接真实 API 后，此处将显示精算级别的 SKU 利润表。")

    elif menu == "⚙️ 系统与API设置":
        st.markdown("### ⚙️ 店铺授权与系统配置")
        st.text_input("Amazon SP-API Client ID")
        st.text_input("Amazon SP-API Client Secret")
        st.button("保存并测试连接")
