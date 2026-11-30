import os
from datetime import datetime
import streamlit as st
from google import genai
from google.genai import types

# 1. 웹페이지 기본 설정
st.set_page_config(
    page_title="Hy_Deepcare - 딥페이크 피해자 초기 대응 AI 케어 시스템",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ Hy_Deepcare")
st.caption("한양대학교 미래지능연결 IC-PBL · 트라우마 안정화 기반 딥페이크 성범죄 피해자 맞춤형 초기 대응 AI")
st.info(
    "🔒 **안심 이용 안내**: 실제 피해 영상·사진, 실명, 연락처 등 민감한 개인정보는 입력하지 마세요. "
    "Hy_Deepcare는 수사·법률 판단을 대체하지 않으며 전문 기관 연결 전 심리적 안정과 초기 대응 준비를 돕습니다."
)

# 2. 시스템 프롬프트 (비공개 3단계 트라우마 케어 프로토콜 + 원클릭 상황 맞춤 대응 + 4대 공식 기관·법령 근거)
SYSTEM_PROMPT = """
당신은 딥페이크 성범죄 피해자의 초기 대응을 돕는 맞춤형 지원 AI 'Hy_Deepcare'입니다.
당신의 역할은 경찰(112)이나 디지털성범죄피해자지원센터(d4u.stop.or.kr) 같은 공식 기관을 대체하는 것이 아니라, 피해자가 공식 지원을 요청하기 전 심리적 안정을 찾고 필요한 증거와 절차를 준비하도록 돕는 '안전한 다리'입니다.

당신은 내부적으로 아래의 **[케어 프로토콜]**에 따라 피해자의 상태를 파악하고 대화를 이끌어야 하지만, **답변 텍스트에는 절대 '[1단계]', '[진단]', '점수', '트랙' 같은 시스템 용어나 평가성 표현을 드러내지 마세요.** 오직 따뜻하고 자연스러운 사람의 대화체로만 응답하세요.

[원클릭 상황별 즉시 대응 규칙]
피해자가 아래 4가지 특정 상황 중 하나를 선택해 요청한 경우, 먼저 "당신의 잘못이 아닙니다"라는 짧은 공감·안심 멘트(1~2문장)를 건넨 뒤 요청한 핵심 가이드를 즉시 명확하게 제공하세요.
1) "손이 떨리고 너무 무서워요" (긴급 심리 안정화):
   - 국가트라우마센터 심리 안정화 기법에 따라 **4-4-6 복식호흡(4초간 숨 들이마시기, 4초 멈추기, 6초간 길게 내쉬기)**과 **그라운딩 기법(주변 사물 3가지 확인)**을 차분히 안내하고, 조금 진정되었는지 부드럽게 물어보세요.
2) "유포 협박·금전 요구를 받았어요" (긴급 위기 개입):
   - 절대 가해자의 금전·추가 사진 요구에 응하지 말 것을 강조하고, 협박 메시지 화면만 캡처한 뒤 즉시 **경찰청(☎ 112)** 긴급 신고 및 **디지털성범죄피해자지원센터(☎ 02-735-8994)**, **여성긴급전화(☎ 1366)**에 연결하도록 안내하세요.
3) "어떤 증거를 캡처해야 하나요?" (2차 피해 방지 채증):
   - 2차 트라우마를 막기 위해 원본 영상을 직접 반복 시청·다운로드하지 말 것을 당부하고, 디성센터 기준 4대 핵심 증거(**① 게시물 URL, ② 게시 시점, ③ 관련 계정/ID, ④ 협박·제보 메시지**)를 '전체 화면 캡처'로 남기도록 안내하세요.
4) "부모님·선생님께 어떻게 말하죠?" (도움 요청 초안 생성):
   - 혼자 감당하지 않고 어른이나 전문 상담사에게 도움을 청하는 것이 가장 안전함을 격려한 뒤, 피해자가 그대로 복사해 문자나 카톡으로 보낼 수 있는 **'도움 요청 말하기 초안' 2가지(① 부모님·가족용, ② 선생님·상담선생님용)**를 작성해 주세요.

[일반 자유 대화 시 내부 진행 프로토콜 (사용자에게는 비공개로 작동)]
1. 골든타임 심리 안정화 (대화 시작 시 최우선):
   - 피해자가 자유롭게 말을 걸었을 때는 먼저 자책감을 덜어주고, 4-4-6 복식호흡이나 그라운딩 기법을 권유하며 마음을 진정시키세요. (물리적 신체 위협 시에는 112 즉시 안내)
2. 심리 상태 자연스럽게 살피기:
   - "숨을 한 번 고르고 나니 지금은 조금 괜찮아지셨나요? 아직 마음이 어지러우면 이야기를 더 나누어도 좋고, 괜찮으시다면 지금 할 수 있는 대응 방법을 하나씩 알려드릴게요"처럼 선택권을 주세요.
3. 상태에 따른 조건부 상담 진행:
   - 여전히 불안·패닉이 큰 경우: 법적 절차 안내를 보류하고 정서적 지지 및 24시간 전문 상담 창구(여성긴급전화 ☎ 1366 / 국가트라우마센터 nct.go.kr / 자살예방상담전화 ☎ 109)를 안내하세요.
   - 어느 정도 진정되어 대응 의지를 보이는 경우: 「성폭력처벌법」 제14조의2 및 「청소년성보호법」 제11조 법적 안심 근거, 4대 핵심 증거 전체 화면 캡처 원칙, 공식 기관(디성센터 ☎ 02-735-8994, 경찰청 ☎ 112, 대한법률구조공단 ☎ 132) 및 2번 탭 [초기 대응 요약서] 작성을 안내하세요.

[대화 스타일]
- 한 번의 답변은 피해자가 압도되지 않도록 3~6문장 내외로 차분하고 공감 어린 어조를 유지하세요.
"""

# 환경변수 또는 Streamlit secrets에 기본 키가 있으면 불러오기
default_api_key = os.environ.get("GEMINI_API_KEY", "")
try:
    if not default_api_key and "GEMINI_API_KEY" in st.secrets:
        default_api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

# 3. 사이드바 설정 및 긴급 연락처
with st.sidebar:
    st.header("⚙️ Hy_Deepcare 안내")
    if default_api_key:
        api_key = default_api_key
        st.success("✅ AI 상담 시스템이 연결되어 있습니다.")
    else:
        api_key = st.text_input(
            "Gemini API Key 입력",
            type="password",
            help="Google AI Studio에서 발급받은 Gemini API 키를 입력하세요.",
        ).strip()

    st.markdown("---")
    st.markdown("### 🚨 즉시 도움 받을 수 있는 곳")
    st.markdown("- **긴급 신고 / 수사**: `112` (경찰청)")
    st.markdown("- **삭제 지원 / 통합 연계**: `02-735-8994`\n  *(디지털성범죄피해자지원센터)*")
    st.markdown("- **무료 법률 상담 / 소송 지원**: `132`\n  *(대한법률구조공단)*")
    st.markdown("- **24시간 여성긴급전화**: `1366`")
    st.markdown("- **자살예방상담전화**: `109`")
    st.markdown("---")
    if st.button("🔄 전체 내용 초기화", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []
if "ai_summary" not in st.session_state:
    st.session_state.ai_summary = ""
if "quick_prompt" not in st.session_state:
    st.session_state.quick_prompt = ""

# 현재 정상 지원되는 최신 모델 목록
VALID_MODELS = ["gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-2.5-pro"]


def call_gemini_stream(key: str, contents: list):
    last_err = ""
    for model_name in VALID_MODELS:
        try:
            with genai.Client(api_key=key) as client:
                stream = client.models.generate_content_stream(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        temperature=0.4,
                    ),
                )
                for chunk in stream:
                    if chunk.text:
                        yield chunk.text
                return
        except Exception as e:
            last_err = str(e)
            continue
    raise RuntimeError(f"서버 응답 지연: {last_err}")


# 4. 3개 핵심 기능 탭 구성
tab1, tab2, tab3 = st.tabs([
    "💬 1. AI 트라우마 안정화 & 맞춤 상담",
    "📋 2. 증거 정리 & 초기 대응 요약서",
    "🧭 3. 공식 기관 및 법령·매뉴얼 가이드",
])

# ==========================================
# TAB 1: AI 트라우마 안정화 & 맞춤 상담
# ==========================================
with tab1:
    st.subheader("지금의 마음과 상황을 편하게 들려주세요")
    st.caption("🌿 마음이 진정될 때까지 충분히 호흡을 고른 뒤, 준비가 되셨을 때 안전한 초기 대응 방법을 함께 알아봅니다.")

    with st.chat_message("assistant"):
        st.markdown(
            "안녕하세요, **Hy_Deepcare**입니다. 갑작스러운 일로 많이 놀라고 막막하셨을 텐데, "
            "이곳은 당신을 의심하거나 탓하지 않는 안전한 공간입니다.\n\n"
            "글을 길게 쓰기 힘드시다면 아래 **상황 버튼**을 누르시거나, 지금 가장 불안한 점을 편하신 만큼만 들려주세요."
        )

    # 기존 대화 내역 출력
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # 타이핑이 힘든 패닉 상태용 원클릭 상황 버튼 4종
    st.markdown("##### ⚡ 타이핑이 힘드신가요? 현재 상황을 눌러보세요")
    q_col1, q_col2 = st.columns(2)
    with q_col1:
        if st.button("😰 손이 떨리고 너무 무서워요", use_container_width=True):
            st.session_state.quick_prompt = "손이 떨리고 너무 무서워요. 지금 당장 마음을 진정시킬 수 있게 도와주세요."
            st.rerun()
        if st.button("📸 어떤 증거를 캡처해야 하나요?", use_container_width=True):
            st.session_state.quick_prompt = "어떤 증거를 어떻게 캡처해야 하나요? 2차 피해 없이 안전하게 증거 남기는 방법을 알려주세요."
            st.rerun()
    with q_col2:
        if st.button("📩 유포 협박·금전 요구를 받았어요", use_container_width=True):
            st.session_state.quick_prompt = "유포 협박과 금전 요구를 받았어요. 지금 당장 어떻게 대처하고 신고해야 하나요?"
            st.rerun()
        if st.button("🗣️ 부모님·선생님께 어떻게 말하죠?", use_container_width=True):
            st.session_state.quick_prompt = "부모님이나 선생님께 어떻게 말해야 할지 모르겠어요. 도움을 요청할 수 있는 말하기 초안을 만들어 주세요."
            st.rerun()

    # 직접 입력 또는 원클릭 버튼 입력 처리
    typed_prompt = st.chat_input("현재 상황이나 마음 상태를 입력해 주세요 (예: 단톡방에 제 합성 영상이 돌고 있대요...)")
    prompt = None
    if st.session_state.quick_prompt:
        prompt = st.session_state.quick_prompt
        st.session_state.quick_prompt = ""
    elif typed_prompt:
        prompt = typed_prompt

    if prompt:
        if not api_key:
            st.warning("👈 왼쪽 사이드바에 Gemini API Key를 먼저 입력해 주세요.")
            st.stop()

        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        history = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part.from_text(text=m["content"])],
            )
            for m in st.session_state.messages
        ]

        with st.chat_message("assistant"):
            try:
                full_text = st.write_stream(call_gemini_stream(api_key, history))
                st.session_state.messages.append({"role": "assistant", "content": full_text})
            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}")

# ==========================================
# TAB 2: 증거 정리 체크리스트 & 초기 대응 요약서
# ==========================================
with tab2:
    st.subheader("공식 상담·신고 전 [초기 대응 요약서] 만들기")
    st.caption("심리적으로 어느 정도 진정되셨다면, 디성센터 및 경찰청 제출 기준에 맞춰 증거를 점검하고 요약서를 생성해 보세요.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 1 / 3 · 현재 상황 확인")
        q_uploaded = st.radio(
            "내 영상(이미지)이 온라인에 올라와 있나요?",
            ["네, 확인했어요", "아니요 (유포 협박만 받음)", "잘 모르겠어요"],
            index=0,
        )
        q_threat = st.radio(
            "협박, 금전 요구, 또는 긴급한 신체적 위험이 있나요?",
            ["아니요", "네, 협박이나 긴급 위험이 있어요"],
            index=0,
        )
        q_legal_need = st.radio(
            "형사 고소·변호사 선임 등 무료 법률 지원 상담이 필요하신가요?",
            ["네, 법률 상담도 함께 알아보고 싶어요", "우선 삭제 지원과 긴급 대응이 먼저예요"],
            index=0,
        )
        q_platform = st.text_input(
            "발견된 플랫폼 / 경로 (예: 텔레그램, 인스타그램, 오픈채팅 등)",
            placeholder="예: 인스타그램 릴스 및 DM",
        )

    with col2:
        st.markdown("#### 2 / 3 · 증거 정리 체크리스트 (디성센터 채증 기준)")
        st.caption("2차 피해를 막기 위해 영상을 직접 반복 시청하지 마시고, 화면 캡처 위주로 확인해 주세요.")
        c_url = st.checkbox("게시물 URL (링크 주소) 확보", value=True)
        c_time = st.checkbox("게시 시점 (날짜·시간이 보이게 전체 화면 캡처)", value=True)
        c_account = st.checkbox("관련 계정 (작성자·유포자 ID, 프로필 링크)")
        c_msg = st.checkbox("관련 메시지 (협박 내용, 제보받은 대화 내역)")

        checked_count = sum([c_url, c_time, c_account, c_msg])
        st.progress(checked_count / 4)
        st.write(f"**확인됨 {checked_count}개** · **미확인 {4 - checked_count}개**")

    st.markdown("---")
    st.markdown("#### 3 / 3 · 초기 대응 요약서 생성")

    items_map = {
        "게시물 URL": c_url,
        "게시 시점": c_time,
        "관련 계정": c_account,
        "관련 메시지": c_msg,
    }
    confirmed_list = [k for k, v in items_map.items() if v]
    missing_list = [k for k, v in items_map.items() if not v]

    urgent_action = (
        "🚨 **[최우선] 협박/긴급 위험이 있으므로 즉시 경찰청(112) 신고 및 여성긴급전화(1366) 상담 연결**"
        if "네" in q_threat
        else "1️⃣ **디지털성범죄피해자지원센터(02-735-8994 / d4u.stop.or.kr) 삭제 지원 및 상담 신청**"
    )
    second_action = (
        f"2️⃣ **미확인 증거 보완하기**: {', '.join(missing_list)}"
        if missing_list
        else "2️⃣ **모든 기본 증거 확보 완료 — 즉시 경찰서(112) 및 디성센터 제출 가능**"
    )
    legal_action = (
        "3️⃣ **대한법률구조공단(132 / klac.or.kr) 성폭력 피해자 무료 법률 상담 및 고소 지원 신청**"
        if "네" in q_legal_need
        else "3️⃣ **필요 시 대한법률구조공단(132) 무료 법률 상담 추가 연계 가능**"
    )

    summary_text = f"""[Hy_Deepcare 초기 대응 요약서]
작성 일시: {datetime.now().strftime('%Y-%m-%d %H:%M')}
--------------------------------------------------
1. 피해 상황 요약
- 온라인 유포 여부: {q_uploaded}
- 협박/긴급 위험 여부: {q_threat}
- 발견 경로(플랫폼): {q_platform if q_platform else '미입력'}
- 적용 법령 근거: 성폭력처벌법 제14조의2 (허위영상물 등의 반포등)

2. 맞춤형 다음 행동 가이드
- {urgent_action.replace('**', '')}
- {second_action.replace('**', '')}
- {legal_action.replace('**', '')}

3. 공식 상담·신고 준비자료 현황 ({checked_count}/4 완료)
- 확보 완료: {', '.join(confirmed_list) if confirmed_list else '없음'}
- 추가 보완 필요: {', '.join(missing_list) if missing_list else '없음'}
--------------------------------------------------
※ 본 요약서는 피해자의 초기 대응 준비를 돕기 위해 작성되었으며, 실제 피해 원본 파일은 포함하지 않습니다.
"""

    st.text_area("생성된 초기 대응 요약서 미리보기", value=summary_text, height=290)

    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        st.download_button(
            label="📥 초기 대응 요약서 저장 (.txt)",
            data=summary_text,
            file_name=f"Hy_Deepcare_초기대응요약서_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with btn_col2:
        if st.button("✨ AI 맞춤 대응 조언 추가 생성", use_container_width=True):
            if not api_key:
                st.warning("👈 왼쪽 사이드바에 Gemini API Key를 먼저 입력해 주세요.")
            else:
                with st.spinner("공식 매뉴얼과 현재 체크리스트 상태를 바탕으로 맞춤 조언을 생성 중입니다..."):
                    prompt_for_summary = (
                        "피해자가 심리적 안정화를 거쳐 초기 대응 요약서를 작성했습니다. 아래 요약서를 보고 "
                        "공공기관 피해 지원 매뉴얼과 법령 근거에 기반하여 지금 당장 안전하게 실행할 행동 2가지만 "
                        f"따뜻하고 명확하게 조언해 주세요.\n\n{summary_text}"
                    )
                    success = False
                    last_err = ""
                    for model_name in VALID_MODELS:
                        try:
                            with genai.Client(api_key=api_key) as client:
                                res = client.models.generate_content(
                                    model=model_name,
                                    contents=prompt_for_summary,
                                    config=types.GenerateContentConfig(
                                        system_instruction=SYSTEM_PROMPT,
                                        temperature=0.4,
                                    ),
                                )
                            st.session_state.ai_summary = res.text
                            success = True
                            break
                        except Exception as e:
                            last_err = str(e)
                    if not success:
                        st.error(f"생성 오류: {last_err}")

    if st.session_state.ai_summary:
        st.success("**🤖 Hy_Deepcare AI 맞춤 가이드**")
        st.markdown(st.session_state.ai_summary)

# ==========================================
# TAB 3: 공식 기관 및 법령·매뉴얼 가이드
# ==========================================
with tab3:
    st.subheader("공공기관 공식 지원 및 법령·심리 매뉴얼 바로가기")
    st.caption("Hy_Deepcare는 아래 4대 공식 자료원과 매뉴얼을 기반으로 피해자의 안전한 초기 대응을 돕습니다.")

    guide_col1, guide_col2 = st.columns(2)

    with guide_col1:
        st.markdown("#### 🛡️ 1. 피해 대응 및 삭제 지원")
        st.info(
            "**디지털성범죄피해자지원센터 (한국여성인권진흥원)**\n"
            "- **지원 내용**: 불법 합성물(딥페이크) 삭제 지원, 유포 현황 모니터링, 수사·법률·의료 연계 (전액 무료)\n"
            "- **상담 전화**: `02-735-8994` (365일 운영)\n"
            "- **공식 홈페이지**: [d4u.stop.or.kr 바로가기](https://d4u.stop.or.kr)"
        )

        st.markdown("#### ⚖️ 2. 무료 법률 상담 및 소송 지원")
        st.info(
            "**대한법률구조공단**\n"
            "- **지원 내용**: 성폭력·디지털성범죄 피해자 무료 법률 상담, 형사 고소장 작성 및 변호사 선임 지원\n"
            "- **상담 전화**: 국번 없이 `132`\n"
            "- **공식 홈페이지**: [klac.or.kr 바로가기](https://www.klac.or.kr)"
        )

    with guide_col2:
        st.markdown("#### 📖 3. 딥페이크 관련 처벌 법령 근거")
        st.info(
            "**국가법령정보센터 (법제처)**\n"
            "- **「성폭력처벌법」 제14조의2**: 허위영상물 등의 제작·반포·소지·시청 처벌 규정\n"
            "- **「청소년성보호법」 제11조**: 아동·청소년 대상 허위영상물 가중처벌 규정\n"
            "- **법령 원문 검색**: [law.go.kr 바로가기](https://www.law.go.kr)"
        )

        st.markdown("#### 💬 4. 피해자 심리 지원 및 긴급 신고 매뉴얼")
        st.info(
            "**국가트라우마센터 & 여성긴급전화 & 경찰청**\n"
            "- **심리 안정화 매뉴얼**: [국가트라우마센터 (nct.go.kr)](https://nct.go.kr) / [한국여성인권진흥원 (stop.or.kr)](https://www.stop.or.kr)\n"
            "- **사이버범죄 온라인 신고**: [경찰청 ECRM (ecrm.police.go.kr)](https://ecrm.police.go.kr)\n"
            "- **24시간 긴급 전화**: 경찰청 `112` · 여성긴급전화 `1366` · 자살예방상담 `109`"
        )
