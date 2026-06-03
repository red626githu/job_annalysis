
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import ast

# 设置页面配置
st.set_page_config(page_title="招聘数据可视化分析", layout="wide", page_icon="📊")

# 读取数据
@st.cache_data
def load_data():
    df = pd.read_csv('data.csv', encoding='utf-8-sig')
    df_clean = df.dropna(subset=['最低薪资', '最高薪资']).copy()
    df_clean['平均薪资'] = (df_clean['最低薪资'] + df_clean['最高薪资']) / 2
    return df, df_clean

df, df_clean = load_data()

# 页面标题
st.title("📊 前程无忧招聘数据可视化分析")
st.markdown("---")

# 侧边栏
st.sidebar.title("🔧 筛选条件")

# 学历筛选
edu_options = ['全部'] + list(df_clean['学历'].unique())
selected_edu = st.sidebar.selectbox('学历要求', edu_options)

# 经验筛选
exp_options = ['全部'] + list(df_clean['经验'].unique())
selected_exp = st.sidebar.selectbox('经验要求', exp_options)

# 城市筛选
city_options = ['全部'] + list(df_clean['城市'].unique())
selected_city = st.sidebar.selectbox('城市', city_options)

# 应用筛选
filtered_df = df_clean.copy()
if selected_edu != '全部':
    filtered_df = filtered_df[filtered_df['学历'] == selected_edu]
if selected_exp != '全部':
    filtered_df = filtered_df[filtered_df['经验'] == selected_exp]
if selected_city != '全部':
    filtered_df = filtered_df[filtered_df['城市'] == selected_city]

# 统计卡片
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("总岗位数", len(filtered_df))
with col2:
    st.metric("平均薪资", f"{filtered_df['平均薪资'].mean():.0f}元")
with col3:
    st.metric("薪资中位数", f"{filtered_df['平均薪资'].median():.0f}元")
with col4:
    st.metric("岗位种类", filtered_df['职位'].nunique())

st.markdown("---")

# 主要内容区域
tab1, tab2, tab3, tab4 = st.tabs(["📈 薪资分析", "🎓 学历与经验", "📍 地理分布", "🏢 公司分析"])

with tab1:
    st.subheader("薪资分布分析")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        # 薪资分布直方图
        fig1 = px.histogram(filtered_df, x='平均薪资', nbins=20,
                           title='平均薪资分布',
                           labels={'平均薪资': '平均薪资 (元/月)'},
                           color_discrete_sequence=['#667eea'])
        fig1.add_vline(x=filtered_df['平均薪资'].mean(), line_dash="dash", 
                      line_color="#ef4444", annotation_text=f"平均值")
        st.plotly_chart(fig1, use_container_width=True)
    
    with col_b:
        # 薪资箱线图
        fig2 = px.box(filtered_df, y='平均薪资',
                     title='薪资分布箱线图',
                     color_discrete_sequence=['#764ba2'])
        st.plotly_chart(fig2, use_container_width=True)
    
    st.markdown("---")
    st.subheader("薪资与其他因素关系")
    
    col_c, col_d = st.columns(2)
    
    with col_c:
        # 学历与薪资
        edu_salary = filtered_df.groupby('学历')['平均薪资'].mean().sort_values(ascending=False)
        fig3 = go.Figure(data=[go.Bar(
            x=list(edu_salary.index),
            y=list(edu_salary.values),
            marker_color='#10b981'
        )])
        fig3.update_layout(title='不同学历的平均薪资', xaxis_title='学历', yaxis_title='平均薪资 (元/月)')
        st.plotly_chart(fig3, use_container_width=True)
    
    with col_d:
        # 经验与薪资
        exp_salary = filtered_df.groupby('经验')['平均薪资'].mean()
        fig4 = go.Figure(data=[go.Bar(
            x=list(exp_salary.index),
            y=list(exp_salary.values),
            marker_color='#f59e0b'
        )])
        fig4.update_layout(title='不同经验的平均薪资', xaxis_title='经验', yaxis_title='平均薪资 (元/月)')
        st.plotly_chart(fig4, use_container_width=True)

with tab2:
    st.subheader("学历与经验要求分析")
    
    col_e, col_f = st.columns(2)
    
    with col_e:
        # 学历分布
        edu_counts = filtered_df['学历'].value_counts()
        fig5 = go.Figure(data=[go.Pie(
            labels=list(edu_counts.index),
            values=list(edu_counts.values),
            marker=dict(colors=px.colors.qualitative.Pastel)
        )])
        fig5.update_layout(title='学历要求分布')
        st.plotly_chart(fig5, use_container_width=True)
    
    with col_f:
        # 经验分布
        exp_counts = filtered_df['经验'].value_counts()
        fig6 = go.Figure(data=[go.Pie(
            labels=list(exp_counts.index),
            values=list(exp_counts.values),
            marker=dict(colors=px.colors.qualitative.Set3)
        )])
        fig6.update_layout(title='经验要求分布')
        st.plotly_chart(fig6, use_container_width=True)
    
    st.markdown("---")
    st.subheader("学历与经验交叉分析")
    
    # 热力图数据
    heatmap_data = pd.crosstab(filtered_df['学历'], filtered_df['经验'])
    fig7 = px.imshow(heatmap_data,
                    title='学历与经验交叉分析热力图',
                    labels=dict(x="经验", y="学历", color="岗位数量"),
                    color_continuous_scale='Viridis')
    st.plotly_chart(fig7, use_container_width=True)

with tab3:
    st.subheader("城市分布分析")
    
    col_g, col_h = st.columns(2)
    
    with col_g:
        # 城市分布TOP10
        city_counts = filtered_df['城市'].value_counts().head(10)
        fig8 = go.Figure(data=[go.Bar(
            x=list(city_counts.values),
            y=list(city_counts.index),
            orientation='h',
            marker_color='#8b5cf6'
        )])
        fig8.update_layout(title='城市分布TOP10', xaxis_title='岗位数量', yaxis_title='城市')
        st.plotly_chart(fig8, use_container_width=True)
    
    with col_h:
        # 城市薪资对比
        city_salary = filtered_df.groupby('城市')['平均薪资'].mean().sort_values(ascending=False).head(10)
        fig9 = go.Figure(data=[go.Bar(
            x=list(city_salary.index),
            y=list(city_salary.values),
            marker_color='#ec4899'
        )])
        fig9.update_layout(title='城市平均薪资TOP10', xaxis_title='城市', yaxis_title='平均薪资 (元/月)')
        st.plotly_chart(fig9, use_container_width=True)

with tab4:
    st.subheader("公司分析")
    
    col_i, col_j = st.columns(2)
    
    with col_i:
        # 公司类型分布
        type_counts = filtered_df['公司类型'].value_counts().head(8)
        fig10 = go.Figure(data=[go.Bar(
            x=list(type_counts.values),
            y=list(type_counts.index),
            orientation='h',
            marker_color='#06b6d4'
        )])
        fig10.update_layout(title='公司类型分布TOP8', xaxis_title='岗位数量', yaxis_title='公司类型')
        st.plotly_chart(fig10, use_container_width=True)
    
    with col_j:
        # 公司规模分布
        size_counts = filtered_df['公司规模'].value_counts()
        fig11 = go.Figure(data=[go.Pie(
            labels=list(size_counts.index),
            values=list(size_counts.values),
            marker=dict(colors=px.colors.qualitative.D3)
        )])
        fig11.update_layout(title='公司规模分布')
        st.plotly_chart(fig11, use_container_width=True)
    
    st.markdown("---")
    st.subheader("热门岗位标签")
    
    # 提取标签
    all_tags = []
    for tags_str in filtered_df['职位标签']:
        try:
            tags = ast.literal_eval(tags_str)
            all_tags.extend(tags)
        except:
            pass
    
    if all_tags:
        tag_counts = Counter(all_tags).most_common(15)
        tags, counts = zip(*tag_counts)
        fig12 = go.Figure(data=[go.Bar(
            x=list(counts),
            y=list(tags),
            orientation='h',
            marker_color='#f43f5e'
        )])
        fig12.update_layout(title='热门职位标签TOP15', xaxis_title='出现次数', yaxis_title='标签')
        st.plotly_chart(fig12, use_container_width=True)

# 数据预览
st.markdown("---")
st.subheader("📋 数据预览")
st.dataframe(filtered_df[['职位', '公司名字', '学历', '经验', '城市', '最低薪资', '最高薪资', '平均薪资', '公司类型', '公司规模']].head(20), use_container_width=True)

# 下载按钮
csv = filtered_df.to_csv(index=False, encoding='utf-8-sig')
st.download_button(
    label="📥 下载筛选后的数据",
    data=csv,
    file_name="筛选后的招聘数据.csv",
    mime="text/csv"
)

# 页脚
st.markdown("---")
st.markdown("*数据来源：前程无忧招聘网站 | 分析工具：Streamlit + Plotly*")
