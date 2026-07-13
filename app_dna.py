import streamlit as st
import pandas as pd

# 상보적 염기쌍 정의 (DNA reverse complement 용)
COMPLEMENT = {'A': 'T', 'T': 'A', 'G': 'C', 'C': 'G'}

def get_reverse_complement(seq):
    """서열의 상보적 역서열을 반환합니다."""
    return "".join([COMPLEMENT.get(base, base) for base in reversed(seq)])

def find_hairpins(dna_seq, min_stem=4, min_loop=3, max_loop=8):
    """DNA 서열에서 헤어핀 구조를 탐색합니다."""
    results = []
    n = len(dna_seq)
    dna_seq = dna_seq.upper()

    # Stem 시작 위치 탐색
    for i in range(n):
        for stem_len in range(min_stem, 11): # 최소 길이부터 최대 10까지 탐색
            if i + stem_len > n:
                continue
            left_stem = dna_seq[i : i + stem_len]
            
            # 루프 길이를 가변적으로 탐색
            for loop_len in range(min_loop, max_loop + 1):
                loop_start = i + stem_len
                loop_end = loop_start + loop_len
                right_start = loop_end
                right_end = right_start + stem_len
                
                # 서열 범위를 벗어나면 패스
                if right_end > n:
                    continue
                    
                loop_seq = dna_seq[loop_start:loop_end]
                right_stem = dna_seq[right_start:right_end]
                
                # 오른쪽 스템이 왼쪽 스템의 역상보 서열인지 확인
                if right_stem == get_reverse_complement(left_stem):
                    results.append({
                        "ID": f"헤어핀 #{len(results) + 1}",
                        "Stem(기둥 서열)": left_stem,
                        "Loop(고리 서열)": loop_seq,
                        "시작 위치": i + 1,  # 1-based index
                        "종료 위치": right_end,
                        "구조 매칭": f"{left_stem}({loop_seq}){right_stem}"
                    })
    return results

# --- Streamlit UI 레이아웃 설정 ---
st.set_page_config(page_title="DNA Hairpin Analyzer", page_icon="🧬", layout="wide")

st.title("🧬 DNA 헤어핀 구조 분석기 (Hairpin Analyzer)")
st.markdown("입력한 DNA 서열 내에서 상보적 결합을 통해 형성되는 **헤어핀(Stem-Loop) 구조**를 자동으로 찾아냅니다.")

# 사이드바 - 파라미터 설정
st.sidebar.header("⚙️ 분석 조건 설정")
min_stem = st.sidebar.slider("최소 Stem 길이", min_value=3, max_value=10, value=4)
min_loop = st.sidebar.slider("최소 Loop 길이", min_value=3, max_value=10, value=3)
max_loop = st.sidebar.slider("최대 Loop 길이", min_value=5, max_value=20, value=8)

# 메인 화면 - DNA 서열 입력
st.subheader("📝 DNA 서열 입력")
default_seq = "ATGCGGCATACAGCCGCCTTA" # 사진 속 예시 서열
dna_input = st.text_area("분석할 DNA 서열을 입력하세요:", value=default_seq, height=100)

# 공백 및 줄바꿈 제거
dna_clean = dna_input.replace("\n", "").replace(" ", "").upper()

if st.button("🚀 헤어핀 분석 시작", type="primary"):
    if not all(base in "ATGC" for base in dna_clean):
        st.error("⚠️ 에러: DNA 서열은 A, T, G, C 문자로만 구성되어야 합니다.")
    else:
        st.info(f"분석할 DNA 서열 길이: {len(dna_clean)} bp")
        
        # 분석 실행
        hairpins = find_hairpins(dna_clean, min_stem, min_loop, max_loop)
        
        if hairpins:
            st.success(f"🎉 총 {len(hairpins)}개의 헤어핀 구조를 발견했습니다!")
            
            # DataFrame으로 변환하여 표로 출력
            df = pd.DataFrame(hairpins)
            st.subheader("📊 분석 결과 목록")
            st.dataframe(df, use_container_width=True)
            
            # 시각화 요소 (텍스트로 구조적 표현)
            st.subheader("🎨 발견된 구조 시각화")
            for idx, row in df.iterrows():
                with st.expander(f"🔍 {row['ID']} 상세 보기 (위치: {row['시작 위치']}bp ~ {row['종료 위치']}bp)"):
                    st.code(
                        f"5' - {row['Stem(기둥 서열)']} ── ( {row['Loop(고리 서열)']} ) ── {get_reverse_complement(row['Stem(기둥 서열)'])} - 3'\n"
                        f"      └── 결합 ──┘", 
                        language="text"
                    )
            
            # CSV 다운로드 기능
            csv = df.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label="📥 분석 결과 CSV 다운로드",
                data=csv,
                file_name="dna_hairpin_results.csv",
                mime="text/csv",
            )
        else:
            st.warning("설정한 조건에 일치하는 헤어핀 구조를 찾지 못했습니다. 사이드바에서 조건을 조절해 보세요.")