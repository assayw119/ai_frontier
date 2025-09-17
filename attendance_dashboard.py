import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import io
import folium
from streamlit_folium import st_folium

# 페이지 설정
st.set_page_config(
    page_title="근태 관리 대시보드",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 제목 및 설명
st.title("📊 근태 관리 대시보드")
st.markdown("---")

# SK텔레콤 본사 위치 지도 표시
st.header("🏢 SK텔레콤 본사 위치")
st.markdown("**주소**: 서울특별시 중구 을지로 65 (을지로2가)")

# SK텔레콤 본사 좌표 (서울 중구 을지로 65)
sk_telecom_lat = 37.5665
sk_telecom_lon = 126.9780

# Folium 지도 생성
m = folium.Map(
    location=[sk_telecom_lat, sk_telecom_lon],
    zoom_start=15,
    tiles='OpenStreetMap'
)

# SK텔레콤 본사 마커 추가
folium.Marker(
    [sk_telecom_lat, sk_telecom_lon],
    popup="<b>SK텔레콤 본사</b><br>서울특별시 중구 을지로 65",
    tooltip="SK텔레콤 본사",
    icon=folium.Icon(color='blue', icon='building', prefix='fa')
).add_to(m)

# 지도 표시
st_folium(m, width=700, height=400)

st.markdown("---")
st.markdown("엑셀 파일을 업로드하여 직원들의 근태 현황을 분석해보세요!")

# 사이드바에 파일 업로드 섹션
with st.sidebar:
    st.header("📁 파일 업로드")
    uploaded_file = st.file_uploader(
        "근태 관리 엑셀 파일을 업로드하세요",
        type=['xlsx', 'xls'],
        help="'근태파일' 시트가 포함된 엑셀 파일을 업로드해주세요."
    )
    
    if uploaded_file is not None:
        st.success("✅ 파일이 성공적으로 업로드되었습니다!")
        
        # 파일 정보 표시
        st.info(f"📄 파일명: {uploaded_file.name}")
        st.info(f"📏 파일 크기: {uploaded_file.size / 1024:.1f} KB")

# 메인 대시보드
if uploaded_file is not None:
    try:
        # 엑셀 파일 읽기 (근태파일 시트)
        df = pd.read_excel(uploaded_file, sheet_name='근태파일')
        
        # 컬럼명 정리 및 데이터 전처리
        df.columns = ['이름', '부서', '날짜', '출근', '퇴근', '총근무시간', '초과근무시간']
        
        # 데이터 타입 변환
        df['날짜'] = pd.to_datetime(df['날짜'])
        df['출근'] = pd.to_datetime(df['날짜'].dt.strftime('%Y-%m-%d') + ' ' + df['출근'].astype(str))
        df['퇴근'] = pd.to_datetime(df['날짜'].dt.strftime('%Y-%m-%d') + ' ' + df['퇴근'].astype(str))
        
        # 세션 상태에 데이터 저장
        st.session_state['attendance_data'] = df
        
        # 1. 핵심 요약 통계
        st.header("📈 핵심 요약 통계")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_employees = df['이름'].nunique()
            st.metric(
                label="👥 총 직원 수",
                value=f"{total_employees}명"
            )
        
        with col2:
            total_departments = df['부서'].nunique()
            st.metric(
                label="🏢 총 부서 수",
                value=f"{total_departments}개"
            )
        
        with col3:
            avg_work_hours = df['총근무시간'].mean()
            st.metric(
                label="⏰ 평균 근무시간",
                value=f"{avg_work_hours:.1f}시간"
            )
        
        with col4:
            total_overtime = df['초과근무시간'].sum()
            st.metric(
                label="🔥 총 초과근무시간",
                value=f"{total_overtime:.0f}시간"
            )
        
        st.markdown("---")
        
        # 2. 차트 섹션
        st.header("📊 분석 차트")
        
        # 2-1. 부서별 근무시간 분석
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏢 부서별 평균 근무시간")
            dept_work_hours = df.groupby('부서')['총근무시간'].mean().reset_index()
            dept_work_hours = dept_work_hours.sort_values('총근무시간', ascending=False)
            
            fig1 = px.bar(
                dept_work_hours, 
                x='부서', 
                y='총근무시간',
                title="부서별 평균 근무시간",
                color='총근무시간',
                color_continuous_scale='Blues'
            )
            fig1.update_layout(
                xaxis_tickangle=-45,
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            st.subheader("🔥 부서별 초과근무시간")
            dept_overtime = df.groupby('부서')['초과근무시간'].mean().reset_index()
            dept_overtime = dept_overtime.sort_values('초과근무시간', ascending=False)
            
            fig2 = px.bar(
                dept_overtime, 
                x='부서', 
                y='초과근무시간',
                title="부서별 평균 초과근무시간",
                color='초과근무시간',
                color_continuous_scale='Reds'
            )
            fig2.update_layout(
                xaxis_tickangle=-45,
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig2, use_container_width=True)
        
        # 2-2. 개인별 근무시간 분석
        st.subheader("👤 개인별 근무시간 분석")
        
        # 개인별 평균 근무시간 계산
        individual_stats = df.groupby(['이름', '부서']).agg({
            '총근무시간': 'mean',
            '초과근무시간': 'mean'
        }).reset_index()
        individual_stats = individual_stats.sort_values('총근무시간', ascending=False)
        
        # 상위 10명 표시
        top_10 = individual_stats.head(10)
        
        fig3 = px.scatter(
            individual_stats, 
            x='총근무시간', 
            y='초과근무시간',
            color='부서',
            hover_data=['이름', '부서'],
            title="개인별 근무시간 vs 초과근무시간",
            labels={'총근무시간': '평균 근무시간', '초과근무시간': '평균 초과근무시간'}
        )
        fig3.update_layout(height=500)
        st.plotly_chart(fig3, use_container_width=True)
        
        # 2-3. 출근/퇴근 시간 분포
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🌅 출근 시간 분포")
            df['출근시간'] = df['출근'].dt.hour
            arrival_dist = df['출근시간'].value_counts().sort_index()
            
            fig4 = px.bar(
                x=arrival_dist.index, 
                y=arrival_dist.values,
                title="시간대별 출근 분포",
                labels={'x': '출근 시간', 'y': '직원 수'}
            )
            fig4.update_layout(height=400)
            st.plotly_chart(fig4, use_container_width=True)
        
        with col2:
            st.subheader("🌆 퇴근 시간 분포")
            df['퇴근시간'] = df['퇴근'].dt.hour
            departure_dist = df['퇴근시간'].value_counts().sort_index()
            
            fig5 = px.bar(
                x=departure_dist.index, 
                y=departure_dist.values,
                title="시간대별 퇴근 분포",
                color=departure_dist.values,
                color_continuous_scale='Viridis'
            )
            fig5.update_layout(height=400)
            st.plotly_chart(fig5, use_container_width=True)
        
        # 2-4. 근무시간 히트맵
        st.subheader("🗓️ 부서별 근무시간 히트맵")
        
        # 피벗 테이블 생성 (부서별 평균 근무시간)
        pivot_data = df.pivot_table(
            values='총근무시간', 
            index='부서', 
            aggfunc='mean'
        ).round(1)
        
        fig6 = px.imshow(
            pivot_data.T,
            text_auto=True,
            aspect="auto",
            title="부서별 평균 근무시간 히트맵",
            color_continuous_scale='Blues'
        )
        fig6.update_layout(height=300)
        st.plotly_chart(fig6, use_container_width=True)
        
        st.markdown("---")
        
        # 3. 상세 데이터 테이블
        st.header("📋 상세 데이터")
        
        # 필터링 옵션
        col1, col2 = st.columns(2)
        
        with col1:
            selected_departments = st.multiselect(
                "부서 선택",
                options=df['부서'].unique(),
                default=df['부서'].unique()
            )
        
        with col2:
            min_hours = st.slider(
                "최소 근무시간",
                min_value=0.0,
                max_value=float(df['총근무시간'].max()),
                value=0.0,
                step=0.5
            )
        
        # 필터링된 데이터
        filtered_df = df[
            (df['부서'].isin(selected_departments)) & 
            (df['총근무시간'] >= min_hours)
        ]
        
        # 데이터 표시
        st.dataframe(
            filtered_df,
            use_container_width=True,
            height=400
        )
        
        # 다운로드 버튼
        csv = filtered_df.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 필터링된 데이터 다운로드 (CSV)",
            data=csv,
            file_name=f"근태데이터_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
        
        # 4. 인사이트 섹션
        st.header("💡 주요 인사이트")
        
        # 인사이트 계산
        insights = []
        
        # 가장 많은 근무시간을 한 직원
        max_work_hours = df.loc[df['총근무시간'].idxmax()]
        insights.append(f"🔝 **최장 근무자**: {max_work_hours['이름']} ({max_work_hours['부서']}) - {max_work_hours['총근무시간']}시간")
        
        # 가장 많은 초과근무를 한 직원
        max_overtime = df.loc[df['초과근무시간'].idxmax()]
        insights.append(f"🔥 **최다 초과근무자**: {max_overtime['이름']} ({max_overtime['부서']}) - {max_overtime['초과근무시간']}시간")
        
        # 부서별 평균 근무시간이 가장 높은 부서
        top_dept = dept_work_hours.iloc[0]
        insights.append(f"🏆 **최고 근무 부서**: {top_dept['부서']} - 평균 {top_dept['총근무시간']:.1f}시간")
        
        # 초과근무가 없는 직원 비율
        no_overtime_ratio = (df['초과근무시간'] == 0).mean() * 100
        insights.append(f"✅ **정시퇴근 비율**: {no_overtime_ratio:.1f}%")
        
        # 인사이트 표시
        for insight in insights:
            st.info(insight)
        
    except Exception as e:
        st.error(f"❌ 파일 처리 중 오류가 발생했습니다: {str(e)}")
        st.info("💡 파일 형식을 확인해주세요. '근태파일' 시트가 존재하고 올바른 컬럼 구조를 가지고 있는지 확인해주세요.")

else:
    # 파일이 업로드되지 않았을 때의 안내
    st.info("👈 왼쪽 사이드바에서 엑셀 파일을 업로드해주세요!")
    
    # 샘플 데이터 구조 안내
    st.markdown("### 📋 예상 데이터 구조")
    sample_data = {
        '이름': ['김하늘', '김민준', '김지우', '최채원'],
        '부서': ['운영팀', '운영팀', '인사팀', '마케팅팀'],
        '날짜': ['2024-03-01', '2024-03-01', '2024-03-01', '2024-03-01'],
        '출근': ['10:00', '08:00', '09:00', '10:00'],
        '퇴근': ['20:00', '16:00', '20:00', '21:00'],
        '총근무시간': [10, 8, 11, 11],
        '초과근무시간': [1, 0, 2, 2]
    }
    
    sample_df = pd.DataFrame(sample_data)
    st.dataframe(sample_df, use_container_width=True)
    
    st.markdown("### 🎯 대시보드 기능")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **📊 주요 차트:**
        - 부서별 평균 근무시간
        - 부서별 초과근무시간
        - 개인별 근무시간 분석
        - 출근/퇴근 시간 분포
        - 근무시간 히트맵
        """)
    
    with col2:
        st.markdown("""
        **📈 분석 기능:**
        - 핵심 요약 통계
        - 부서별/개인별 분석
        - 데이터 필터링
        - CSV 다운로드
        - 주요 인사이트
        """)

# 푸터
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "📊 Streamlit으로 만든 근태 관리 대시보드입니다. 📈✨"
    "</div>", 
    unsafe_allow_html=True
)
