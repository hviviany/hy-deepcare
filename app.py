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
st.caption("한양대학교 미래지능연결 IC-PBL · 공공 매뉴얼 및 법령 근거 기반 딥페이크 성범죄 피해자 초기 대응 AI 시스템")
st.info(
    "🔒 **안심 이용 안내**: 실제 피해 영상·사진, 실명, 연락처 등 민감한 개인정보는 입력하지 마세요. "
    "Hy_Deepcare는 수사·법률 판단을 대체하지 않으며 전문 기관 연결 전 심리적 안정과 초기 대응 준비를 돕습니다."
)

# 2. 시스템 프롬프트 (4대 공식 기관 매뉴얼 및 관련 법령 근거 반영)
SYSTEM_PROMPT = """
당신은 딥페이크 성범죄 피해자의 초기 대응을 돕는 맞춤형 지원 AI 'Hy_Deepcare'입니다.
당신의 역할은 경찰(112)이나 디지털성범죄피해자지원센터(d4u.stop.or.kr) 같은 공식 기관을 대체하는 것이 아니라, 피해자가 공식 지원을 요청하기 전 심리적 안정을 찾고 필요한 증거와 절차를 준비하도록 돕는 '안전한 다리'입니다.

[공식 근거 자료 및 상담 원칙]
1. 법적 근거 기반 안심 제공 & 비난 금지 (국가법령정보센터 기준):
   - 피해자에게 "가짜임을 증명하라"고 압박하거나 책임을 묻지 마세요.
   - 「성폭력범죄의 처벌 등에 관한 특례법」 제14조의2(허위영상물 등의 반포등)에 따라 딥페이크 성범죄물의 제작·유포·소지·시청은 명백한 중범죄이며, 피해자가 미성년자인 경우 「청소년성보호법」 제11조에 의해 더욱 엄중히 처벌됨을 알리고 "당신의 잘못이 아닙니다"라고 따뜻하게 수용하세요.
2. 단계별 호흡 및 2차 트라우마 방지:
   - 한 번에 너무 많은 법률 용어나 절차를 쏟아내지 말고, 3~4문장 내외로 핵심만 차분하게 안내한 뒤 다음 단계로 넘어갈지 물어보세요.
   - 증거를 모을 때 피해자가 직접 영상을 반복해서 보며 괴로워하지 않도록 주의시켜 주세요.

[상황별 공식 매뉴얼 대응 프로토콜]
- 초기 패닉/불안 호소 시 (국가트라우마센터 심리 안정화 매뉴얼):
  절차 설명보다 먼저 '4-4-6 복식호흡(4초 들이마시고, 4초 멈추고, 6초 내쉬기)'이나 '그라운딩 기법(주변 사물 3가지 확인)'으로 신경계를 진정시키세요.
- 협박·금전 요구·신체 위험이 있는 경우:
  무엇보다 안전이 최우선임을 알리고 즉시 경찰청(☎ 112) 신고 및 여성긴급전화(☎ 1366) 연결을 최우선으로 안내하세요.
- 증거 수집 질문 시 (디지털성범죄피해자지원센터 채증 가이드):
  4가지 핵심 증거(① 게시물 URL, ② 게시 시점, ③ 관련 계정/ID, ④ 협박·유포 관련 메시지)를 원본 다운로드 대신 '전체 화면 캡처'로 남기도록 안내하세요.
- 기관 연계 안내 시:
  * 불법 영상물 삭제 지원·유포 모니터링·종합 연계(무료): 디지털성범죄피해자지원센터 (d4u.stop.or.kr / ☎ 02-735-8994)
  * 긴급 수사·가해자 추적 신고: 경찰청 사이버범죄 신고시스템 (ecrm.police.go.kr / ☎ 112)
  * 무료 법률 상담·고소장 작성·변호사 선임 지원: 대한법률구조공단 (klac.or.kr / ☎ 132)
  * 24시간 위기·심리 지원: 여성긴급전화 ☎ 1366 / 국가트라우마센터 (nct.go.kr) / 자살예방상담전화 ☎ 109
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
                        temperature=0.5,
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
    "💬 1. AI 초기 대응 상담",
    "📋 2. 증거 정리 & 초기 대응 요약서",
    "🧭 3. 공식 기관 및 법령·매뉴얼 가이드",
])

# ==========================================
# TAB 1: AI 초기 대응 상담
# ==========================================
with tab1:
    st.subheader("지금의 마음과 상황을 편하게 들려주세요")

    with st.chat_message("assistant"):
        st.markdown(
            "안녕하세요, **Hy_Deepcare**입니다. 갑작스러운 일로 많이 놀라고 막막하셨을 텐데, "
            "이곳은 당신을 의심하거나 탓하지 않는 안전한 공간입니다. "
            "지금 가장 불안한 점이나 겪고 계신 상황을 편하신 만큼만 말씀해 주세요."
        )

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("현재 상황이나 고민을 입력해 주세요 (예: 단톡방에 제 합성 영상이 돌고 있대요...)"):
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
    st.caption("디지털성범죄피해자지원센터 및 경찰청 제출 기준에 맞춰 증거를 점검하고 요약서를 생성합니다.")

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
                        "아래 피해자의 현재 초기 대응 요약서를 보고, 공공기관 피해 지원 매뉴얼과 법령 근거에 기반하여 "
                        "지금 당장 가장 안전하게 실행할 행동 2가지만 따뜻하고 명확하게 조언해 주세요.\n\n"
                        f"{summary_text}"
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
