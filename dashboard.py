
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from collections import Counter
import ast

# 设置页面配置
st.set_page_config(page_title="招聘数据分析仪表盘", layout="wide", page_icon="📊")

# 读取数据
@st.cache_data
def load_data():
    df = pd.read_csv('data.csv', encoding='utf-8-sig')
    df_clean = df.dropna(subset=['最低薪资', '最高薪资']).copy()
    return df_clean

df_clean = load_data()

# 页面标题
st.title("📊 前程无忧招聘数据分析")
st.markdown("---")

# 创建四宫格布局
col1, col2 = st.columns(2)

with col1:
    # 1. 学历要求分布
    st.subheader("学历要求分布")
    edu_counts = df_clean['学历'].value_counts()
    fig1 = go.Figure(data=[go.Bar(
        x=list(edu_counts.index),
        y=list(edu_counts.values),
        marker_color='#3498db',
        text=list(edu_counts.values),
        textposition='auto'
    )])
    fig1.update_layout(xaxis_title='学历', yaxis_title='岗位数量')
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    # 2. 公司类型分布
    st.subheader("公司类型分布")
    type_counts = df_clean['公司类型'].value_counts().head(6)
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
    fig2 = go.Figure(data=[go.Pie(
        labels=list(type_counts.index),
        values=list(type_counts.values),
        hole=0.4,
        marker=dict(colors=colors)
    )])
    st.plotly_chart(fig2, use_container_width=True)

with col1:
    # 3. 经验要求分布
    st.subheader("经验要求分布")
    exp_counts = df_clean['经验'].value_counts()
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
    fig3 = go.Figure(data=[go.Pie(
        labels=list(exp_counts.index),
        values=list(exp_counts.values),
        hole=0.4,
        marker=dict(colors=colors)
    )])
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    # 4. 热门标签TOP15
    st.subheader("热门职位标签TOP15")
    all_tags = []
    for tags_str in df_clean['职位标签']:
        try:
            tags = ast.literal_eval(tags_str)
            all_tags.extend(tags)
        except:
            pass
    tag_counts = Counter(all_tags).most_common(15)
    tags, counts = zip(*tag_counts)
    fig4 = go.Figure(data=[go.Bar(
        x=list(counts),
        y=list(tags),
        orientation='h',
        marker_color='#3498db',
        text=list(counts),
        textposition='auto'
    )])
    fig4.update_layout(xaxis_title='出现次数', yaxis_title='标签')
    st.plotly_chart(fig4, use_container_width=True)

# 统计卡片
st.markdown("---")
st.subheader("📈 数据概览")
stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
with stat_col1:
    st.metric("总岗位数", len(df_clean))
with stat_col2:
    avg_salary = (df_clean['最低薪资'].mean() + df_clean['最高薪资'].mean()) / 2
    st.metric("平均薪资", f"{avg_salary:.0f}元")
with stat_col3:
    st.metric("岗位种类", df_clean['职位'].nunique())
with stat_col4:
    st.metric("公司数量", df_clean['公司名字'].nunique())

# 页脚
st.markdown("---")
st.markdown("*数据来源：前程无忧招聘网站 | 分析工具：Streamlit + Plotly*")
