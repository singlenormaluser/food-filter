import streamlit as st
import requests

# 1. 필터링 기준 데이터
RESTRICTED_INGREDIENTS = {
    "알레르기 (땅콩)": ["땅콩", "peanut", "peanuts"],
    "알레르기 (유제품)": ["우유", "milk", "유당", "lactose", "버터", "butter", "치즈", "cheese"],
    "비건 위배 (동물성)": ["고기", "meat", "돼지", "pork", "소고기", "beef", "닭", "chicken", "계란", "egg", "젤라틴", "gelatin", "꿀",
                    "honey"],
    "할랄 위배 (하람)": ["돼지", "pork", "알코올", "alcohol", "wine", "주정", "라드", "lard", "젤라틴", "gelatin"]
}


def fetch_product_data(barcode):
    """Open Food Facts API 호출 및 데이터, 이미지 추출"""
    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    headers = {
        "User-Agent": "FoodIngredientFilterProject - Python - Version 1.0"
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()

        if data.get('status') == 1:
            product = data.get('product', {})
            name = product.get('product_name', '이름 없음')
            ingredients = product.get('ingredients_text', '')
            allergens = product.get('allergens_tags', [])
            image_url = product.get('image_url', '')  # 이미지 URL 추가

            return name, ingredients, allergens, image_url
        else:
            return None, "제품을 찾을 수 없습니다.", None, None
    except requests.exceptions.RequestException as e:
        return None, f"API 오류: {e}", None, None


# 2. 웹 화면(UI) 구성
st.title("식품 성분 맞춤 필터링 시스템")
st.markdown("Open Food Facts 데이터를 기반으로 문화·신체적 제한 성분을 검증합니다.")

# 사용자 입력창 생성
barcode_input = st.text_input("검색할 제품의 바코드를 입력하세요 (예: 3017620422003, 5449000000996)", "")

# 분석 실행 버튼
if st.button("성분 분석하기"):
    if barcode_input:
        st.info(f"바코드 [{barcode_input}] 데이터를 불러오는 중...")

        name, ingredients, allergens, image_url = fetch_product_data(barcode_input)

        if name:
            st.subheader(f"📦 제품명: {name}")

            # 이미지 출력
            if image_url:
                st.image(image_url, width=250)

            if not ingredients:
                st.warning("DB에 원재료 정보가 존재하지 않습니다.")
            else:
                st.write(f"**원본 원재료:** {ingredients}")

                ingredients_lower = ingredients.lower()
                found_issues = False

                st.markdown("### 🔍 필터링 결과")

                # 필터링 로직 실행
                for category, keywords in RESTRICTED_INGREDIENTS.items():
                    detected_words = [kw for kw in keywords if kw.lower() in ingredients_lower]
                    if detected_words:
                        st.error(f"⚠️ **{category}** 관련 성분 발견: {detected_words}")
                        found_issues = True

                if allergens:
                    st.warning(f"📌 **API 기본 제공 알레르기 태그:** {allergens}")

                if not found_issues:
                    st.success("✅ 필터링 사전에 등록된 부적절한 성분이 발견되지 않았습니다.")
        else:
            st.error(ingredients)  # 에러 메시지 출력
    else:
        st.warning("바코드를 입력해주세요.")