import streamlit as st
import datetime
from PIL import Image
import io

# 페이지 설정
st.set_page_config(
    page_title="프로필 생성기",
    page_icon="👤",
    layout="centered"
)

# 세션 상태 초기화
if 'profile_created' not in st.session_state:
    st.session_state.profile_created = False
if 'profile_data' not in st.session_state:
    st.session_state.profile_data = {}

# 현재 시간에 따른 인사말 함수
def get_time_greeting():
    current_hour = datetime.datetime.now().hour
    if 5 <= current_hour < 12:
        return "좋은 아침이에요! 🌅"
    elif 12 <= current_hour < 18:
        return "좋은 오후에요! ☀️"
    elif 18 <= current_hour < 22:
        return "좋은 저녁이에요! 🌆"
    else:
        return "좋은 밤이에요! 🌙"

# 프로필 입력 화면
def show_profile_form():
    st.title("👤 프로필 생성기")
    st.markdown("---")
    
    with st.form("profile_form"):
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("### 📸 프로필 사진")
            uploaded_file = st.file_uploader(
                "사진을 업로드하세요",
                type=['png', 'jpg', 'jpeg'],
                help="PNG, JPG, JPEG 형식만 가능합니다"
            )
            
            if uploaded_file:
                image = Image.open(uploaded_file)
                st.image(image, caption="미리보기", width=200)
            else:
                # 기본 이미지 표시
                default_image_url = "https://via.placeholder.com/200x200/4A90E2/FFFFFF?text=👤"
                st.image(default_image_url, caption="기본 프로필", width=200)
        
        with col2:
            st.markdown("### 📝 기본 정보")
            
            name = st.text_input(
                "이름 *", 
                placeholder="홍길동",
                help="필수 입력 항목입니다"
            )
            
            age = st.number_input(
                "나이", 
                min_value=1, 
                max_value=120, 
                value=25
            )
            
            gender = st.selectbox(
                "성별",
                ["선택하세요", "남성", "여성", "기타"]
            )
            
            job = st.text_input(
                "직업",
                placeholder="예) 개발자, 학생, 디자이너"
            )
            
            location = st.text_input(
                "거주지",
                placeholder="예) 서울, 부산, 대구"
            )
            
            phone = st.text_input(
                "전화번호",
                placeholder="010-1234-5678"
            )
            
            email = st.text_input(
                "이메일",
                placeholder="example@email.com"
            )
        
        st.markdown("### 💬 자기소개")
        bio = st.text_area(
            "자기소개를 작성해주세요",
            placeholder="안녕하세요! 저는...",
            height=100
        )
        
        st.markdown("### 🎯 관심사")
        col3, col4 = st.columns(2)
        
        with col3:
            interests = st.multiselect(
                "관심사를 선택하세요",
                ["프로그래밍", "독서", "운동", "영화감상", "음악", "여행", 
                 "요리", "게임", "사진", "그림", "춤", "언어학습"]
            )
        
        with col4:
            hobby = st.text_input(
                "기타 취미",
                placeholder="위에 없는 취미가 있다면..."
            )
        
        # 완료 버튼
        submitted = st.form_submit_button(
            "🎉 프로필 완성!", 
            use_container_width=True,
            type="primary"
        )
        
        if submitted:
            if not name.strip():
                st.error("이름은 필수 입력 항목입니다!")
            else:
                # 프로필 데이터 저장
                st.session_state.profile_data = {
                    'name': name.strip(),
                    'age': age,
                    'gender': gender if gender != "선택하세요" else "",
                    'job': job,
                    'location': location,
                    'phone': phone,
                    'email': email,
                    'bio': bio,
                    'interests': interests,
                    'hobby': hobby,
                    'photo': uploaded_file,
                    'created_time': datetime.datetime.now()
                }
                st.session_state.profile_created = True
                st.rerun()

# 프로필 보기 화면
def show_profile():
    data = st.session_state.profile_data
    
    st.title("✨ 완성된 프로필")
    st.markdown("---")
    
    # 시간에 따른 인사말
    time_greeting = get_time_greeting()
    st.success(f"{time_greeting} {data['name']}님의 프로필입니다! 🎉")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # 프로필 사진
        if data['photo']:
            image = Image.open(data['photo'])
            st.image(image, caption=f"{data['name']}님", width=250)
        else:
            st.image("https://via.placeholder.com/250x250?text=No+Photo", width=250)
        
        # 기본 정보 카드
        st.markdown("### 📋 기본 정보")
        info_card = f"""
        <div style='background-color: #f0f2f6; padding: 20px; border-radius: 10px; margin: 10px 0;'>
            <p><strong>👤 이름:</strong> {data['name']}</p>
            <p><strong>🎂 나이:</strong> {data['age']}세</p>
            {f"<p><strong>👫 성별:</strong> {data['gender']}</p>" if data['gender'] else ""}
            {f"<p><strong>💼 직업:</strong> {data['job']}</p>" if data['job'] else ""}
            {f"<p><strong>📍 거주지:</strong> {data['location']}</p>" if data['location'] else ""}
            {f"<p><strong>📞 전화번호:</strong> {data['phone']}</p>" if data['phone'] else ""}
            {f"<p><strong>📧 이메일:</strong> {data['email']}</p>" if data['email'] else ""}
        </div>
        """
        st.markdown(info_card, unsafe_allow_html=True)
    
    with col2:
        # 자기소개
        if data['bio']:
            st.markdown("### 💬 자기소개")
            st.markdown(f"*{data['bio']}*")
            st.markdown("")
        
        # 관심사
        if data['interests'] or data['hobby']:
            st.markdown("### 🎯 관심사 & 취미")
            
            if data['interests']:
                interest_tags = " ".join([f"`{interest}`" for interest in data['interests']])
                st.markdown(interest_tags)
            
            if data['hobby']:
                st.markdown(f"**기타 취미:** {data['hobby']}")
        
        # 생성 정보
        st.markdown("### ⏰ 프로필 생성 정보")
        created_time = data['created_time'].strftime('%Y년 %m월 %d일 %H:%M')
        st.info(f"프로필 생성 시간: {created_time}")
        
        # 액션 버튼들
        st.markdown("### 🔧 액션")
        col3, col4 = st.columns(2)
        
        with col3:
            if st.button("📝 프로필 수정", use_container_width=True):
                st.session_state.profile_created = False
                st.rerun()
        
        with col4:
            if st.button("🗑️ 새로 만들기", use_container_width=True):
                st.session_state.profile_created = False
                st.session_state.profile_data = {}
                st.rerun()

# 메인 실행부
if not st.session_state.profile_created:
    show_profile_form()
else:
    show_profile()

# 푸터
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "Streamlit으로 만든 프로필 생성기입니다. 📝✨"
    "</div>", 
    unsafe_allow_html=True
)