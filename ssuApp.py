import json
import os
from dotenv import load_dotenv
from flask import Flask, render_template_string, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv() 

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "default-secret-key")

DATA_FILE = "ssuchelin_data_v1.json"

default_data = {
    "users": [], 
    "stores": [
        {
            "id": 1, "name": "크라이치즈버거", "location": "고민사거리", "distance": "중문에서 100m", "distanceNum": 100,
            "category": "패스트푸드", "priceRange": 10000, "isTrending": True, "businessHours": "11:00 - 20:30", 
            "image": "🍔", "description": "12년째 치즈버거 한 길만 걸어온 한국 로컬 버거",
            "ssuchelin_rank": 2,
            "menus": [{"name": "크라이 치킨버거", "price": 7900}, {"name": "트리플치즈버거세트", "price": 13500}, {"name": "치즈버거세트", "price": 8900}],
            "reviews": [{"id": 1, "author": "익명", "major": "경영학부", "rating": 5, "text": "치즈버거 엄청 잘하는데. 역시 크라이"}, {"id": 2, "author": "익명", "major": "컴퓨터학부", "rating": 4, "text": "가격이 비싸지만 맛이 다 용서함."}]
        },
        {
            "id": 2, "name": "BURRITO ZIP", "location": "고민사거리", "distance": "중문에서 130m", "distanceNum": 130,
            "category": "멕시코 음식", "priceRange": 4900, "isTrending": True, "businessHours": "13:00 - 20:00", 
            "image": "🌯", "description": "공강 시간에 빠르게 먹고 가기 좋은 브리또",
            "ssuchelin_rank": 1,
            "menus": [{"name": "단품브리또", "price": 4400}, {"name": "음료세트", "price": 5400}],
            "reviews": [{"id": 3, "author": "익명", "major": "전자정보공학부", "rating": 5, "text": "매운맛 추천."}, {"id": 4, "author": "익명", "major": "법학부", "rating": 5, "text": "곱빼기, 모짜렐라 치즈 추가는 필수입니다"}]
        },
        {
            "id": 3, "name": "찌개대학 부대과", "location": "고민사거리", "distance": "중문에서 120m", "distanceNum": 120,
            "category": "한식", "priceRange": 7000, "isTrending": False, "businessHours": "11:00 - 22:00", 
            "image": "🍲", "description": "맛있는 부대찌개",
            "ssuchelin_rank": 0,
            "menus": [{"name": "홍부대찌개", "price": 7000}, {"name": "백부대찌개", "price": 7000}],
            "reviews": [{"id": 5, "author": "익명", "major": "건축학부", "rating": 5, "text": "밥, 반찬, 육수가 무제한 리필. 감동적"}]
        },
        {
            "id": 4, "name": "뚝배기스파게티", "location": "정보섬", "distance": "중문에서 220m", "distanceNum": 220,
            "category": "양식", "priceRange": 10000, "isTrending": False, "businessHours": "10:30 - 20:30", 
            "image": "🍝", "description": "뚝배기와 스파게티의 조화란..",
            "ssuchelin_rank": 0,
            "menus": [{"name": "토마토 소스 스파게티", "price": 9000}, {"name": "볶음밥", "price": 8000}, {"name": "크림 소스 스파게티", "price": 10500}],
            "reviews": [{"id": 6, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "항상 닭다리살 볶음밥 먹음."}]
        },
        {
            "id": 5, "name": "파라다이스", "location": "정보섬", "distance": "중문에서 190m", "distanceNum": 190,
            "category": "한식", "priceRange": 7500, "isTrending": False, "businessHours": "09:00 - 21:00", 
            "image": "🥘", "description": "제계치라는 독특하면서 맛있는 메뉴가 있는 집",
            "ssuchelin_rank": 2,
            "menus": [{"name": "제계치", "price": 7500}, {"name": "제계치(투)", "price": 7500}, {"name": "김치치즈볶음밥", "price": 7500}, {"name": "치즈오므라이스", "price": 7500}, {"name": "데리야끼볶음밥", "price": 7500}],
            "reviews": [{"id": 7, "author": "익명", "major": "글로벌미디어학부", "rating": 5, "text": "곱배기하면 양이 매우 많습니다"}, {"id": 8, "author": "익명", "major": "글로벌미디어학부", "rating": 5, "text": "맛도 양도 완벽"}]
        },
        {
            "id": 6, "name": "고렝", "location": "정보섬", "distance": "중문에서 215m", "distanceNum": 215,
            "category": "동남아 음식", "priceRange": 11000, "isTrending": True, "businessHours": "11:00 - 21:00", 
            "image": "🍜", "description": "베트남 음식 투탑",
            "ssuchelin_rank": 3,
            "menus": [{"name": "카오팟", "price": 11000}, {"name": "팟타이", "price": 11000}, {"name": "쇠고기 쌀국수", "price": 10500}, {"name": "분짜", "price": 11500}, {"name": "나시고렝", "price": 11000}],
            "reviews": [{"id": 9, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "밥약하면 오는 데에요!"}, {"id": 10, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "퍼민과 베트남 음식 양대산맥."}]
        },
        {
            "id": 7, "name": "퍼민", "location": "정보섬", "distance": "중문에서 150m", "distanceNum": 150,
            "category": "동남아 음식", "priceRange": 9000, "isTrending": False, "businessHours": "10:30 - 20:30", 
            "image": "🍜", "description": "베트남 음식 투탑",
            "ssuchelin_rank": 0,
            "menus": [{"name": "쌀국수", "price": 8500}, {"name": "반미", "price": 7500}, {"name": "반쎄오", "price": 11500}, {"name": "짜조", "price": 5900}, {"name": "하노이 분짜", "price": 10500}],
            "reviews": [{"id": 11, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "제발 힘줄쌀국수를 드세요"}]
        },
        {
            "id": 8, "name": "황궁쟁반짜장", "location": "정보섬", "distance": "중문에서 150m", "distanceNum": 150,
            "category": "중식", "priceRange": 8000, "isTrending": False, "businessHours": "10:10 - 20:40", 
            "image": "🍜", "description": "가성비 중국집",
            "ssuchelin_rank": 0,
            "menus": [{"name": "짜장면", "price": 6000}, {"name": "간짜장", "price": 7000}, {"name": "짬뽕", "price": 7000}, {"name": "잡채밥", "price": 10000}, {"name": "황궁쟁반짜장", "price": 9000}],
            "reviews": [{"id": 12, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "가성비 중국집"}]
        },
        {
            "id": 9, "name": "쑝쑝돈까스", "location": "정보섬", "distance": "중문에서 135m", "distanceNum": 135,
            "category": "한식", "priceRange": 11000, "isTrending": True, "businessHours": "10:30 - 20:30", 
            "image": "🍤", "description": "돈까스 잘하는 집",
            "ssuchelin_rank": 1,
            "menus": [{"name": "프리미엄 카츠", "price": 11900}, {"name": "옛날 왕돈까스", "price": 13900}, {"name": "쑝쑝 돈까스", "price": 11900}],
            "reviews": [{"id": 13, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "자신이 잘먹는다? 옛날 왕돈까스 먹으세요. 양 엄청 많습니다;;"}]
        },
        {
            "id": 10, "name": "고씨네", "location": "정보섬", "distance": "중문에서 130m", "distanceNum": 130,
            "category": "일식", "priceRange": 11000, "isTrending": False, "businessHours": "11:00 - 21:00", 
            "image": "🍲", "description": "카레 잘하는 집",
            "ssuchelin_rank": 0,
            "menus": [{"name": "버섯카레세트", "price": 11500}, {"name": "돈까스카레", "price": 9000}, {"name": "돼지고기카레", "price": 8500}],
            "reviews": [{"id": 14, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "카레 싫어했는데 여기 먹고 맛있어짐"}]
        },
        {
            "id": 11, "name": "손칼국수", "location": "정보섬", "distance": "중문에서 125m", "distanceNum": 125,
            "category": "한식", "priceRange": 9000, "isTrending": False, "businessHours": "08:30 - 21:30", 
            "image": "🍲", "description": "칼국수 먹는데가 아닙니다",
            "ssuchelin_rank": 0,
            "menus": [{"name": "칼국수", "price": 8500}, {"name": "제육돌솥", "price": 9500}, {"name": "제육덮밥", "price": 9000}, {"name": "즉석떡볶이2인", "price": 13000}],
            "reviews": [{"id": 15, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "칼국수 먹는데는 아니지만 제육 잘함"}]
        },
        {
            "id": 12, "name": "스톤504", "location": "정보섬", "distance": "중문에서 135m", "distanceNum": 135,
            "category": "양식", "priceRange": 15000, "isTrending": True, "businessHours": "10:00 - 22:30", 
            "image": "🥩", "description": "밥약 성지",
            "ssuchelin_rank": 0,
            "menus": [{"name": "화이트 라구", "price": 12900}, {"name": "토마호크 스테이크100g", "price": 11500}, {"name": "부채살 스테이크200g", "price": 25900}, {"name": "명란 오일 스파게티", "price": 11900}, {"name": "마르게리따 피자", "price": 13900}],
            "reviews": [{"id": 16, "author": "익명", "major": "글로벌미디어학부", "rating": 5, "text": "비싼데 맛있음 내돈말고 선배돈으로 먹으면 매우 행복"}]
        },
        {
            "id": 13, "name": "왕돈까스&왕냉면", "location": "고민사거리", "distance": "중문에서 110m", "distanceNum": 110,
            "category": "한식", "priceRange": 10000, "isTrending": False, "businessHours": "09:30 - 21:00", 
            "image": "🍛", "description": "돈까스 냉면 세트 원툴",
            "ssuchelin_rank": 0,
            "menus": [{"name": "돈까스 물냉면 세트", "price": 9500}, {"name": "돈까스 비빔냉면 세트", "price": 9500}, {"name": "돈까스 쫄면 세트", "price": 10000}, {"name": "돈까스 오므라이스 세트", "price": 10000}, {"name": "진짜 왕큰 왕돈까스", "price": 9500}, {"name": "왕냉면", "price": 7500}],
            "reviews": [{"id": 17, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "가격도 괜찮고 여름 나기에 매우 좋은 식당"}]
        },
        {
            "id": 14, "name": "백채김치찌개", "location": "고민사거리", "distance": "중문에서 70m", "distanceNum": 70,
            "category": "한식", "priceRange": 10000, "isTrending": False, "businessHours": "10:00 - 21:00", 
            "image": "🥘", "description": "김치찌개 잘합니다",
            "ssuchelin_rank": 0,
            "menus": [{"name": "돼지김치찌개1인", "price": 10000}, {"name": "달걀말이", "price": 7000}],
            "reviews": [{"id": 18, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "고기 크고 맛있어요 계란말이 같이 주는 세트로 시키세요!"}]
        },
        {
            "id": 15, "name": "연래춘", "location": "고민사거리", "distance": "중문에서 55m", "distanceNum": 55,
            "category": "중식", "priceRange": 8000, "isTrending": False, "businessHours": "10:00 - 20:30", 
            "image": "🍜", "description": "가성비 있는 중국집",
            "ssuchelin_rank": 0,
            "menus": [{"name": "짜장면", "price": 5000}, {"name": "짬뽕", "price": 7000}, {"name": "로제짬뽕", "price": 10000}],
            "reviews": [{"id": 19, "author": "익명", "major": "글로벌미디어학부", "rating": 3, "text": "낫뱃 가성비최고"}]
        },
        {
            "id": 16, "name": "지지고", "location": "고민사거리", "distance": "중문에서 42m", "distanceNum": 42,
            "category": "한식", "priceRange": 6000, "isTrending": True, "businessHours": "11:00 - 22:00", 
            "image": "🥤", "description": "지지고 본점, 연예인 왔다감",
            "ssuchelin_rank": 0,
            "menus": [{"name": "나이스라이스", "price": 6000}, {"name": "누들두들", "price": 6000}],
            "reviews": [{"id": 20, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "싸고 맛있어요! 다시 생각날듯"}]
        },
        {
            "id": 17, "name": "잇츠육회", "location": "고민사거리", "distance": "중문에서 60m", "distanceNum": 60,
            "category": "한식", "priceRange": 9000, "isTrending": True, "businessHours": "11:00 - 21:00", 
            "image": "🥩", "description": "육회 잘하는 집",
            "ssuchelin_rank": 2,
            "menus": [{"name": "육회물회", "price": 12900}, {"name": "육회쫄면", "price": 11900}, {"name": "육회200g", "price": 13900}, {"name": "육회덮밥", "price": 7900}],
            "reviews": [{"id": 21, "author": "익명", "major": "글로벌미디어학부", "rating": 5, "text": "육회덮밥 왜이렇게 맛있어요 육수?같은것도 감칠맛 넘침"}]
        },
        {
            "id": 18, "name": "핵밥", "location": "고민사거리", "distance": "중문에서 70m", "distanceNum": 70,
            "category": "일식", "priceRange": 11000, "isTrending": True, "businessHours": "10:30 - 20:00", 
            "image": "🫕", "description": "덮밥 잘하는 집",
            "ssuchelin_rank": 2,
            "menus": [{"name": "큐브스테이크덮밥", "price": 12900}, {"name": "항정살덮밥", "price": 11900}, {"name": "한우대창덮밥", "price": 13900}, {"name": "마제소바", "price": 10900}, {"name": "경양식왕돈까스", "price": 10900}],
            "reviews": [{"id": 22, "author": "익명", "major": "글로벌미디어학부", "rating": 5, "text": "항정살덮밥 꼭 먹으셈 제발 존맛"}]
        },
        {
            "id": 19, "name": "내가찜한닭", "location": "고민사거리", "distance": "중문에서 35m", "distanceNum": 35,
            "category": "한식", "priceRange": 15000, "isTrending": False, "businessHours": "10:00 - 21:30", 
            "image": "🐔", "description": "찜닭 전문 집",
            "ssuchelin_rank": 0,
            "menus": [{"name": "안동찜닭", "price": 25000}, {"name": "마라로제찜닭", "price": 27000}, {"name": "고추장찜닭", "price": 25000}, {"name": "로제파스타찜닭", "price": 27000}],
            "reviews": [{"id": 23, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "가격은 비싸지만 그만큼 맛도 있습니다"}]
        },
        {
            "id": 20, "name": "밀알식당", "location": "고민사거리", "distance": "중문에서 35m", "distanceNum": 35,
            "category": "한식", "priceRange": 6000, "isTrending": False, "businessHours": "10:00 - 21:00", 
            "image": "🍚", "description": "싸고 맛있고 학생들 지갑 구원 식당",
            "ssuchelin_rank": 1,
            "menus": [{"name": "참치비빔밥", "price": 6000}, {"name": "라면", "price": 4000}, {"name": "제육덮밥", "price": 6000}, {"name": "찌개류", "price": 6000}],
            "reviews": [{"id": 24, "author": "익명", "major": "글로벌미디어학부", "rating": 5, "text": "싸고 맛있고!"}, {"id": 25, "author": "익명", "major": "전자정보공학부", "rating": 4, "text": "거의 매일 와요"}]
        },
        {
            "id": 21, "name": "샹츠마라", "location": "고민사거리", "distance": "중문에서 37m", "distanceNum": 37,
            "category": "중식", "priceRange": 15000, "isTrending": False, "businessHours": "10:30 - 22:30", 
            "image": "🌶️", "description": "고민사거리 유일 마라탕집",
            "ssuchelin_rank": 1,
            "menus": [{"name": "마라탕", "price": 11900}, {"name": "마라샹궈", "price": 18900}],
            "reviews": [{"id": 26, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "마라탕집 여기밖에 없는데 맛있기 까지 합니다"}]
        },
        {
            "id": 22, "name": "은화수식당", "location": "고민사거리", "distance": "중문에서 55m", "distanceNum": 55,
            "category": "일식", "priceRange": 12000, "isTrending": False, "businessHours": "10:30 - 20:30", 
            "image": "🍛", "description": "돈까스 맛집",
            "ssuchelin_rank": 0,
            "menus": [{"name": "정식", "price": 12900}, {"name": "경양식돈까스", "price": 9500}, {"name": "은화수카레", "price": 7500}],
            "reviews": [{"id": 27, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "제 생각엔 여기가 돈까스 1등이라고 생각"}]
        },
        {
            "id": 23, "name": "긴자료코", "location": "고민사거리", "distance": "중문에서 95m", "distanceNum": 95,
            "category": "일식", "priceRange": 11000, "isTrending": True, "businessHours": "11:00 - 21:00", 
            "image": "🍱", "description": "일식 프랜차이즈 중 원탑",
            "ssuchelin_rank": 0,
            "menus": [{"name": "돈까스", "price": 11000}, {"name": "규동", "price": 12000}, {"name": "가츠동", "price": 9500}],
            "reviews": [{"id": 28, "author": "익명", "major": "글로벌미디어학부", "rating": 4, "text": "많이 배고프다? 무조건 1.5인분 드세요 무료에요!"}]
        },
        {
            "id": 24, "name": "노모어피자", "location": "숭입", "distance": "중문에서 175m", "distanceNum": 175,
            "category": "양식", "priceRange": 20000, "isTrending": True, "businessHours": "11:00 - 00:30", 
            "image": "🍕", "description": "숭실대 피자 프랜차이원탑",
            "ssuchelin_rank": 2,
            "menus": [{"name": "반반피자", "price": 19800}, {"name": "옥수수새우피자", "price": 32800}, {"name": "화이트시푸트피자", "price": 31800}, {"name": "오븐스파게티", "price": 8800}],
            "reviews": [{"id": 29, "author": "익명", "major": "글로벌미디어학부", "rating": 5, "text": "숭실대 피자 원탑 돈만 있으면 계속 사먹고 싶음"}]
        },
        {
            "id": 25, "name": "면식당", "location": "중문", "distance": "중문에서 52m", "distanceNum": 52,
            "category": "일식", "priceRange": 9500, "isTrending": True, "businessHours": "10:30 - 20:50", 
            "image": "🍛", "description": "엑소 카이 방문, 일식 전문",
            "ssuchelin_rank": 2,
            "menus": [{"name": "돈코츠라멘", "price": 8400}, {"name": "샤브칼국수", "price": 8900}, {"name": "수제등심카츠", "price": 10500}, {"name": "마제소바", "price": 9400}, {"name": "부타동", "price": 8500}],
            "reviews": [{"id": 30, "author": "익명", "major": "글로벌미디어학부", "rating": 5, "text": "일식 원탑은 여기임 ㅇㅇ"}]
        },
        {
            "id": 26, "name": "밀플랜비", "location": "중문", "distance": "중문에서 70m", "distanceNum": 70,
            "category": "멕시코 음식", "priceRange": 7500, "isTrending": True, "businessHours": "11:00 - 21:00", 
            "image": "🌯", "description": "브리또 2대장 중 하나",
            "ssuchelin_rank": 0,
            "menus": [{"name": "치킨감자브리또", "price": 6500}, {"name": "소고기라이스브리또", "price": 6000}, {"name": "치킨라이스브리또", "price": 6500}, {"name": "소고기베이컨라이스브리또", "price": 7000}],
            "reviews": [{"id": 31, "author": "익명", "major": "법학과", "rating": 4, "text": "라이스말고 감자, 베이컨 치즈 꼭 추가하세요"}]
        }
    ],
    "partnerships": [
        {"partner": "크라이치즈버거", "benefit": "치즈버거 세트 9900원", "matchId": 1, "target": "IT대학"},
        {"partner": "면식당", "benefit": "2인 이하 음료 1개, 3~4인 음료 2개 제공", "matchId": 25, "target": "IT대학"},
        {"partner": "샹츠마라", "benefit": "30000원 이상 구매 시 빙홍차 또는 차파이, 유토우 3p 제공", "matchId": 21, "target": "IT대학"},
        {"partner": "지지고", "benefit": "20000원 이상 주문 시 음료 2개, 30000원 이상 주문시 모든 메뉴 세트로 변경", "matchId": 16, "target": "IT대학"},
        {"partner": "파라다이스", "benefit": "4인 이상 방문 시 음료 1개 제공", "matchId": 5, "target": "IT대학"},
        {"partner": "왕돈까스&왕냉면", "benefit": "3인 이상 방문 및 20000원 이상 주문시 음료 1개 제공", "matchId": 13, "target": "IT대학"},
        {"partner": "황궁쟁반짜장", "benefit": "4인 이상 방문 시 군만두 무료 제공", "matchId": 8, "target": "IT대학"},
        {"partner": "핵밥", "benefit": "3인 주문 시 음료 1개, 4인 이상 주문시 음료 2개 제공", "matchId": 18, "target": "IT대학"},
        {"partner": "은화수식당", "benefit": "메인 메뉴 2개당 음료수 1개 제공", "matchId": 22, "target": "IT대학"},
        {"partner": "밀플랜비", "benefit": "브리또 주문시 토핑 추가(베이컨 제외)", "matchId": 26, "target": "IT대학"},
        {"partner": "고씨네", "benefit": "1인당 김말이 1개 제공", "matchId": 10, "target": "IT대학"}
    ]
}

def load_data():
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "users" not in data:
                    data["users"] = []
                    save_data(data)
                return data
        else:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(default_data, f, ensure_ascii=False, indent=4)
            return default_data
    except Exception:
        return default_data

def save_data(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"데이터 저장 에러: {e}")

def get_avg_rating(reviews):
    if not reviews: return 0.0
    return round(sum(r["rating"] for r in reviews) / len(reviews), 1)

BASE_HTML = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SSUChelin Guide: 슈슐랭 가이드</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        .no-scrollbar::-webkit-scrollbar { display: none; }
        .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
        .pb-safe { padding-bottom: env(safe-area-inset-bottom, 20px); }
        .bg-teal-main { background-color: #105e7e; }
        .text-teal-main { color: #105e7e; }
        .border-teal-main { border-color: #105e7e; }
        .bg-teal-sub { background-color: #e7f2f6; }
        .text-teal-sub { color: #105e7e; }
        .border-teal-sub { border-color: #b0d4e3; }
        .accent-teal-main { accent-color: #105e7e; }
    </style>
</head>
<body class="bg-gray-100 font-sans text-gray-900 flex justify-center min-h-screen">
    <div class="w-full max-w-md bg-white h-screen flex flex-col relative shadow-xl overflow-hidden">
        
        {% block top_area %}
        <header class="bg-white text-white p-4 flex-shrink-0 flex justify-between items-center shadow-md z-20 border-b border-gray-100">
            {% block header %}
            <div class="flex items-center gap-2">
                <img src="{{ url_for('static', filename='logo.png') }}" alt="SSUChelin Guide" class="h-6 w-auto object-contain">
            </div>
            <a href="/profile" class="w-8 h-8 bg-gray-100 text-gray-600 rounded-full flex items-center justify-center">👤</a>
            {% endblock %}
        </header>
        {% endblock %}

        {% with messages = get_flashed_messages() %}
            {% if messages %}
            <div class="bg-red-50 text-red-600 p-3 text-sm flex-shrink-0 flex items-center justify-center gap-2 font-bold border-b border-red-200 z-20">
                {% for message in messages %}<span>{{ message }}</span>{% endfor %}
            </div>
            {% endif %}
        {% endwith %}

        <main class="flex-1 overflow-hidden relative flex flex-col">
            {% block content %}{% endblock %}
        </main>

        {% block bottom_nav %}
        <nav class="w-full bg-white border-t border-gray-200 flex-shrink-0 flex justify-around p-2 pb-safe z-20 shadow-[0_-2px_10px_rgba(0,0,0,0.05)]">
            <a href="/home" class="flex flex-col items-center p-2 min-w-[64px] transition-colors {% if active_tab == 'home' %}text-teal-main font-bold{% else %}text-gray-400{% endif %}">
                <span class="text-2xl">🏠</span><span class="text-[10px] font-medium mt-1">홈</span>
            </a>
            <a href="/search" class="flex flex-col items-center p-2 min-w-[64px] transition-colors {% if active_tab == 'search' %}text-teal-main font-bold{% else %}text-gray-400{% endif %}">
                <span class="text-2xl">🔍</span><span class="text-[10px] font-medium mt-1">검색</span>
            </a>
            <a href="/coupons" class="flex flex-col items-center p-2 min-w-[64px] transition-colors {% if active_tab == 'coupons' %}text-teal-main font-bold{% else %}text-gray-400{% endif %}">
                <span class="text-2xl">🎫</span><span class="text-[10px] font-medium mt-1">할인</span>
            </a>
            <a href="/profile" class="flex flex-col items-center p-2 min-w-[64px] transition-colors {% if active_tab == 'profile' %}text-teal-main font-bold{% else %}text-gray-400{% endif %}">
                <span class="text-2xl">👤</span><span class="text-[10px] font-medium mt-1">프로필</span>
            </a>
        </nav>
        {% endblock %}
    </div>
</body>
</html>
"""

LOGIN_HTML = """
{% extends 'base' %}
{% block top_area %}{% endblock %}
{% block bottom_nav %}{% endblock %}
{% block content %}
<div class="h-full flex flex-col justify-center px-8 bg-white overflow-y-auto">
    <div class="text-center mb-10">
        <img src="{{ url_for('static', filename='logo.png') }}" alt="SSUChelin Logo" class="h-12 w-auto mx-auto mb-4 object-contain">
        <p class="text-gray-500 text-sm">고민사거리 맛집 평가 & 커뮤니케이션 서비스</p>
    </div>
    <form action="/login" method="POST" class="space-y-4">
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-1">학번</label>
            <input type="text" name="username" class="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-main" placeholder="학번을 입력하세요 (숫자)" required>
        </div>
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-1">비밀번호</label>
            <input type="password" name="password" class="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-main" placeholder="비밀번호를 입력하세요" required>
        </div>
        <button type="submit" class="w-full bg-teal-main text-white font-bold py-3.5 rounded-xl mt-6 shadow-md hover:opacity-90 transition-opacity">로그인</button>
    </form>
    
    <div class="mt-8 pt-6 border-t border-gray-100 text-center">
        <p class="text-sm text-gray-500 mb-3">아직 SSU슐랭 회원이 아니신가요?</p>
        <a href="/register" class="w-full block bg-gray-100 text-gray-800 font-bold py-3 rounded-xl hover:bg-gray-200 transition-colors">회원가입하기</a>
    </div>
</div>
{% endblock %}
"""

REGISTER_HTML = """
{% extends 'base' %}
{% block top_area %}{% endblock %}
{% block bottom_nav %}{% endblock %}
{% block content %}
<div class="h-full flex flex-col justify-center px-8 bg-white overflow-y-auto py-6">
    <div class="mb-6">
        <h2 class="text-2xl font-extrabold text-gray-900 mb-1">회원가입 Register</h2>
        <p class="text-gray-500 text-sm">단과대 혜택을 위해 정확히 입력해주세요.</p>
    </div>
    <form action="/register" method="POST" class="space-y-4">
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-1">학번 (아이디)</label>
            <input type="text" name="username" class="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-main" placeholder="예: 20260001" required>
        </div>
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-1">비밀번호</label>
            <input type="password" name="password" class="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-main" placeholder="비밀번호 입력" required>
        </div>
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-1">이름 (닉네임)</label>
            <input type="text" name="name" class="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-main" placeholder="예: 김슈냥" required>
        </div>
        <div>
            <label class="block text-sm font-bold text-gray-700 mb-1">소속 단과대학</label>
            <select name="college" class="w-full px-4 py-3 bg-gray-50 border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-main" required>
                <option value="IT대학">IT대학</option>
                <option value="공과대학">공과대학</option>
                <option value="경영대학">경영대학</option>
                <option value="인문대학">인문대학</option>
                <option value="자연과학대학">자연과학대학</option>
                <option value="사회과학대학">사회과학대학</option>
                <option value="법과대학">법과대학</option>
                <option value="기타">기타</option>
            </select>
        </div>
        <button type="submit" class="w-full bg-gray-900 text-white font-bold py-3.5 rounded-xl mt-4 shadow-md hover:opacity-90">가입하기</button>
    </form>
    <div class="mt-4 text-center">
        <a href="/login" class="text-sm font-bold text-gray-500 hover:underline">← 로그인으로 돌아가기</a>
    </div>
</div>
{% endblock %}
"""

HOME_HTML = """
{% extends 'base' %}
{% block content %}
<div class="flex-1 flex flex-col overflow-hidden p-4 space-y-4">
    <div class="bg-teal-snug bg-teal-sub rounded-2xl p-5 border border-teal-sub flex-shrink-0">
        <h2 class="text-xl font-extrabold text-teal-main mb-2">{{ session.get('user_name', '학우') }}님, 오늘 뭐 먹지? 🤔</h2>
        <p class="text-sm text-teal-main/80 mb-4">조건에 딱 맞는 맛집을 1초 만에 찾아보세요!</p>
        <a href="/search" class="w-full bg-white text-teal-main font-semibold py-3 rounded-xl shadow-sm flex items-center justify-center gap-2 border border-teal-sub">
            🔍 필터링 검색하러 가기
        </a>
    </div>

    <h3 class="text-lg font-bold flex items-center gap-2 flex-shrink-0 text-gray-800">
        <span class="text-teal-main">👑</span> 실시간 트렌드 맛집
    </h3>
    
    <div class="flex-1 overflow-y-auto no-scrollbar">
        <div class="grid grid-cols-2 gap-3 pb-4">
            {% for store in trending_stores[:16] %}
            <a href="/store/{{ store.id }}" class="bg-white rounded-xl shadow-sm border border-gray-100 p-3 flex flex-col hover:bg-teal-sub/30 transition-colors">
                <div class="flex flex-col flex-1">
                    <div class="flex justify-between items-start mb-1 gap-1">
                        <h4 class="font-bold text-sm text-gray-900 truncate">{{ store.name }}</h4>
                        {% if store.ssuchelin_rank == 3 %}
                            <div class="flex items-center text-[10px] font-bold text-white bg-[#9ec8e8] px-1.5 py-0.5 rounded whitespace-nowrap shadow-sm">⭐⭐⭐ Excellent</div>
                        {% elif store.ssuchelin_rank == 2 %}
                            <div class="flex items-center text-[10px] font-bold text-white bg-[#9ec8e8] px-1.5 py-0.5 rounded whitespace-nowrap shadow-sm">⭐⭐ Great</div>
                        {% elif store.ssuchelin_rank == 1 %}
                            <div class="flex items-center text-[10px] font-bold text-white bg-[#9ec8e8] px-1.5 py-0.5 rounded whitespace-nowrap shadow-sm">⭐ Good</div>
                        {% else %}
                            <div class="flex items-center text-[10px] font-bold text-teal-main bg-teal-sub border border-teal-sub px-1 py-0.5 rounded whitespace-nowrap">★ {{ store.avg_rating }}</div>
                        {% endif %}
                    </div>
                    <p class="text-[10px] text-gray-500 mb-1 truncate">{{ store.category }} · {{ store.distance }}</p>
                </div>
            </a>
            {% endfor %}
        </div>
    </div>
</div>
{% endblock %}
"""

SEARCH_HTML = """
{% extends 'base' %}
{% block content %}
<div class="flex-1 flex flex-col overflow-hidden bg-gray-50">
    <div class="bg-white p-4 shadow-sm border-b border-gray-100 flex-shrink-0 z-10 text-sm">
        <details class="group" open>
            <summary class="flex justify-between items-center font-bold text-gray-800 cursor-pointer list-none outline-none">
                <span class="flex items-center gap-1 text-base">🔍 상세 필터링</span>
                <span class="text-teal-main text-xs font-normal group-open:hidden border border-teal-sub px-2 py-1 rounded bg-teal-sub">조건 열기 ▼</span>
                <span class="text-gray-500 text-xs font-normal hidden group-open:inline border border-gray-200 px-2 py-1 rounded">접기 ▲</span>
            </summary>
            
            <form action="/search" method="GET" class="mt-4 border-t border-gray-100 pt-4 space-y-4">
                <div class="flex gap-4">
                    <div class="flex-1">
                        <label class="block text-xs font-semibold text-gray-500 mb-1">음식 종류</label>
                        <select name="category" class="w-full bg-gray-50 border border-gray-200 rounded p-2 focus:ring-2 focus:ring-teal-main outline-none">
                            <option value="">전체보기</option>
                            <option value="한식" {% if filters.category == '한식' %}selected{% endif %}>한식</option>
                            <option value="패스트푸드" {% if filters.category == '패스트푸드' %}selected{% endif %}>패스트푸드</option>
                            <option value="중식" {% if filters.category == '중식' %}selected{% endif %}>중식</option>
                            <option value="일식" {% if filters.category == '일식' %}selected{% endif %}>일식</option>
                            <option value="양식" {% if filters.category == '양식' %}selected{% endif %}>양식</option>
                            <option value="멕시코 음식" {% if filters.category == '멕시코 음식' %}selected{% endif %}>멕시코 음식</option>
                            <option value="동남아 음식" {% if filters.category == '동남아 음식' %}selected{% endif %}>동남아 음식</option>
                        </select>
                    </div>
                    <div class="flex-1">
                        <label class="block text-xs font-semibold text-gray-500 mb-1">최대 거리</label>
                        <select name="max_distance" class="w-full bg-gray-50 border border-gray-200 rounded p-2 focus:ring-2 focus:ring-teal-main outline-none">
                            <option value="2000" {% if filters.max_distance == '2000' %}selected{% endif %}>상관없음</option>
                            <option value="100" {% if filters.max_distance == '100' %}selected{% endif %}>100m 이내</option>
                            <option value="300" {% if filters.max_distance == '300' %}selected{% endif %}>300m 이내</option>
                            <option value="500" {% if filters.max_distance == '500' %}selected{% endif %}>500m 이내</option>
                        </select>
                    </div>
                </div>

                <div>
                    <label class="block text-xs font-semibold text-gray-500 mb-1 flex justify-between">
                        <span>최대 예산 (1인)</span>
                        <span class="text-teal-main font-bold" id="price-display">{{ "{:,}".format(filters.max_price|int) }}원 이하</span>
                    </label>
                    <input type="range" name="max_price" min="5000" max="20000" step="1000" value="{{ filters.max_price }}" 
                           oninput="document.getElementById('price-display').innerText = Number(this.value).toLocaleString() + '원 이하'" 
                           class="w-full accent-teal-main mt-1">
                </div>
                
                <div class="flex items-center gap-2 pt-2">
                    <label class="text-xs font-bold text-gray-700 whitespace-nowrap">정렬 방식:</label>
                    <select name="sort" class="flex-1 bg-white border border-gray-200 rounded py-1.5 px-2 text-xs focus:ring-2 focus:ring-teal-main outline-none">
                        <option value="rating" {% if filters.sort == 'rating' %}selected{% endif %}>👑 랭크 및 별점 높은 순</option>
                        <option value="distance" {% if filters.sort == 'distance' %}selected{% endif %}>📍 거리 가까운 순</option>
                    </select>
                </div>

                <div class="flex gap-2 mt-2">
                    <a href="/search" class="w-1/3 bg-gray-200 text-gray-700 font-bold py-2 rounded-lg text-center hover:bg-gray-300 transition-colors">초기화</a>
                    <button type="submit" class="w-2/3 bg-teal-main text-white font-bold py-2 rounded-lg shadow-sm hover:opacity-90 transition-colors">결과 보기</button>
                </div>
            </form>
        </details>
    </div>

    <div class="px-4 pt-3 pb-1 flex-shrink-0 text-sm font-bold text-gray-800">
        조건에 맞는 식당 <span class="text-teal-main">{{ stores|length }}</span>곳
    </div>

    <div class="flex-1 overflow-y-auto p-4 pt-1 no-scrollbar">
        {% if stores %}
            <div class="grid grid-cols-2 gap-3 pb-4">
                {% for store in stores %}
                <a href="/store/{{ store.id }}" class="bg-white p-3 rounded-xl shadow-sm border border-gray-100 flex flex-col hover:bg-teal-sub/20 transition-colors">
                    <div class="flex flex-col flex-1">
                        <div class="flex justify-between items-start mb-1 gap-1">
                            <h3 class="font-bold text-sm text-gray-900 truncate">{{ store.name }}</h3>
                            {% if store.ssuchelin_rank == 3 %}
                                <div class="flex items-center text-[10px] font-bold text-white bg-[#9ec8e8] px-1.5 py-0.5 rounded whitespace-nowrap shadow-sm">⭐⭐⭐ Excellent</div>
                            {% elif store.ssuchelin_rank == 2 %}
                                <div class="flex items-center text-[10px] font-bold text-white bg-[#9ec8e8] px-1.5 py-0.5 rounded whitespace-nowrap shadow-sm">⭐⭐ Great</div>
                            {% elif store.ssuchelin_rank == 1 %}
                                <div class="flex items-center text-[10px] font-bold text-white bg-[#9ec8e8] px-1.5 py-0.5 rounded whitespace-nowrap shadow-sm">⭐ Good</div>
                            {% else %}
                                <div class="flex items-center text-[10px] font-bold text-teal-main bg-teal-sub border border-teal-sub px-1 py-0.5 rounded whitespace-nowrap">★ {{ store.avg_rating }}</div>
                            {% endif %}
                        </div>
                    </div>
                </a>
                {% endfor %}
            </div>
        {% else %}
            <div class="text-center py-12 text-gray-500">
                <div class="text-4xl mb-3">🥲</div>
                조건에 맞는 식당이 없습니다.<br/><span class="text-xs">필터를 조정해 보세요.</span>
            </div>
        {% endif %}
    </div>
</div>
{% endblock %}
"""

COUPONS_HTML = """
{% extends 'base' %}
{% block content %}
<div class="flex-1 overflow-y-auto p-4 bg-gray-50 no-scrollbar">
    <h2 class="text-xl font-bold mb-1 text-center mt-2 text-gray-800">
        <span class="text-teal-main font-extrabold">{{ session.get('college', '대학') }}</span><br/>학생 제휴 혜택 안내 🤝
    </h2>
    <div class="space-y-3 mt-6 pb-4">
        {% if partnerships %}
            {% for p in partnerships %}
            <div class="bg-white p-4 rounded-xl shadow-sm border-l-4 border-l-teal-main border-y border-r border-gray-100">
                <div class="flex justify-between items-start mb-2">
                    <h3 class="font-bold text-gray-800">{{ p.partner }}</h3>
                    <span class="text-[10px] bg-gray-100 text-gray-600 px-2 py-1 rounded font-bold">{{ p.target }} 대상</span>
                </div>
                <p class="text-sm font-medium text-teal-sub bg-teal-sub p-2 rounded">혜택: <strong>{{ p.benefit }}</strong></p>
                {% if p.matchId %}
                <a href="/store/{{ p.matchId }}" class="block w-full text-center mt-3 py-2 bg-gray-50 text-gray-600 text-xs font-bold rounded hover:bg-gray-100">가게 정보 보기</a>
                {% endif %}
            </div>
            {% endfor %}
        {% else %}
            <div class="text-center py-10 text-gray-500">
                현재 소속 단과대학에 등록된 제휴 혜택이 없습니다.
            </div>
        {% endif %}
    </div>
</div>
{% endblock %}
"""

PROFILE_HTML = """
{% extends 'base' %}
{% block content %}
<div class="flex-1 overflow-y-auto p-4 no-scrollbar">
    <div class="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 flex flex-col items-center mb-4">
        <div class="w-20 h-20 bg-teal-sub text-teal-main rounded-full flex items-center justify-center mb-3 text-4xl">👤</div>
        <h2 class="text-xl font-bold text-gray-800">{{ session.get('user_name') }} <span class="text-sm font-normal text-gray-500">({{ session.get('user_id') }})</span></h2>
        <p class="text-sm text-teal-main bg-teal-sub px-3 py-1 rounded-full mt-2 font-semibold">{{ session.get('college') }} 재학생</p>
    </div>
    <a href="/logout" class="block text-center w-full bg-white border border-gray-200 text-red-500 font-bold py-3 rounded-xl shadow-sm hover:bg-gray-50">로그아웃</a>
</div>
{% endblock %}
"""

DETAIL_HTML = """
{% extends 'base' %}
{% block header %}
<a href="javascript:history.back()" class="flex items-center gap-2 text-gray-800">
    <span class="text-2xl">←</span><h1 class="text-lg font-bold truncate">{{ store.name }}</h1>
</a>
<div></div>
{% endblock %}
{% block bottom_nav %}{% endblock %}

{% block content %}
<div class="flex-1 overflow-y-auto bg-gray-50 pb-6 no-scrollbar">
    <div class="bg-white p-5 shadow-sm mb-2 border-b border-gray-100">
        
        {% if store.ssuchelin_rank > 0 %}
        <div class="bg-[#9ec8e8] rounded-xl p-5 mb-4 flex flex-col justify-center items-center shadow-sm text-center">
            <div class="flex gap-2 mb-1">
                {% for _ in range(store.ssuchelin_rank) %}
                <svg class="w-8 h-8 text-white fill-current" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
                {% endfor %}
            </div>
            <div class="text-white font-extrabold text-xl mt-1">
                {% if store.ssuchelin_rank == 3 %}Excellent Restaurant
                {% elif store.ssuchelin_rank == 2 %}Great Restaurant
                {% elif store.ssuchelin_rank == 1 %}Good Restaurant{% endif %}
            </div>
            <div class="text-white text-xs font-medium mt-1">재학생 평가단 기준</div>
        </div>
        {% endif %}

        <div class="flex justify-between items-start mb-2">
            <h2 class="text-2xl font-extrabold text-gray-900">{{ store.name }}</h2>
            {% if store.ssuchelin_rank == 0 %}
                <div class="bg-teal-sub text-teal-main font-bold px-3 py-1 rounded-full flex items-center gap-1">★ {{ store.avg_rating }}</div>
            {% endif %}
        </div>
        
        <p class="text-sm text-gray-500 mb-3">{{ store.description }}</p>
        <div class="flex items-center text-xs text-gray-600 gap-2 mb-1">
            📍 위치: {{ store.location }} | {{ store.distance }}
        </div>
    </div>

    <div class="flex border-b border-gray-200 bg-white sticky top-0 z-10">
        <button onclick="showTab('review')" id="btn-review" class="flex-1 py-3 text-sm font-bold border-b-2 border-teal-main text-teal-main">생생 후기 ({{ store.reviews|length }})</button>
        <button onclick="showTab('menu')" id="btn-menu" class="flex-1 py-3 text-sm font-bold border-b-2 border-transparent text-gray-500">메뉴판</button>
    </div>

    <div class="p-4 space-y-4">
        <div id="tab-review">
            <div class="bg-white rounded-xl shadow-sm border border-teal-sub p-4 mb-4">
                <h4 class="text-sm font-bold text-gray-800 mb-3">✍️ 새로운 후기 남기기</h4>
                <form action="/store/{{ store.id }}/review" method="POST">
                    <input type="text" name="comment" class="w-full bg-gray-50 border border-gray-200 rounded-lg px-3 py-2 text-sm mb-3 focus:outline-none focus:ring-2 focus:ring-teal-main" placeholder="후기를 남겨주세요" required>
                    <div class="flex gap-2">
                        <select name="rating" class="flex-1 bg-gray-50 border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none">
                            <option value="5">★★★★★ (5점)</option>
                            <option value="4">★★★★☆ (4점)</option>
                            <option value="3">★★★☆☆ (3점)</option>
                            <option value="2">★★☆☆☆ (2점)</option>
                            <option value="1">★☆☆☆☆ (1점)</option>
                        </select>
                        <button type="submit" class="bg-teal-main text-white font-bold py-2 px-4 rounded-lg text-sm">후기 등록</button>
                    </div>
                </form>
            </div>
            <div class="space-y-3">
                {% for review in store.reviews|reverse %}
                <div class="bg-white p-4 rounded-xl shadow-sm border border-gray-100">
                    <div class="flex text-yellow-500 mb-1 text-xs">
                        {% for _ in range(review.rating) %}★{% endfor %}
                    </div>
                    <div class="flex items-center gap-2 mb-2">
                        <span class="font-bold text-xs text-gray-800">{{ review.author }}</span>
                        <span class="bg-blue-50 text-blue-600 text-[10px] px-1.5 py-0.5 rounded font-medium">{{ review.major }}</span>
                    </div>
                    <p class="text-sm text-gray-700">{{ review.text }}</p>
                </div>
                {% endfor %}
            </div>
        </div>

        <div id="tab-menu" class="hidden">
            <div class="bg-white rounded-xl shadow-sm border border-gray-100 p-4">
                <h3 class="font-bold text-gray-800 mb-3">🍴 주요 메뉴</h3>
                <div class="divide-y divide-gray-100">
                    {% for menu in store.menus %}
                    <div class="py-3 flex justify-between">
                        <span class="text-sm font-medium">{{ menu.name }}</span>
                        <span class="text-sm font-bold">{{ "{:,}".format(menu.price) }}원</span>
                    </div>
                    {% endfor %}
                </div>
            </div>
        </div>
    </div>
</div>
<script>
    function showTab(t) {
        document.getElementById('tab-review').classList.add('hidden');
        document.getElementById('tab-menu').classList.add('hidden');
        document.getElementById('btn-review').className = 'flex-1 py-3 text-sm font-bold border-b-2 border-transparent text-gray-500';
        document.getElementById('btn-menu').className = 'flex-1 py-3 text-sm font-bold border-b-2 border-transparent text-gray-500';
        document.getElementById('tab-' + t).classList.remove('hidden');
        document.getElementById('btn-' + t).className = 'flex-1 py-3 text-sm font-bold border-b-2 border-teal-main text-teal-main';
    }
</script>
{% endblock %}
"""

def render_page(template, **kwargs):
    from jinja2 import Environment, DictLoader
    env = Environment(loader=DictLoader({'base': BASE_HTML, 'page': template}))
    from flask import get_flashed_messages, url_for
    
    return env.get_template('page').render(
        get_flashed_messages=get_flashed_messages, 
        url_for=url_for, 
        session=session, 
        **kwargs
    )

@app.before_request
def require_login():
    allowed_routes = ['index', 'login', 'register', 'static']
    if request.endpoint not in allowed_routes and 'user_id' not in session:
        return redirect(url_for('login'))

@app.route("/")
def index():
    if 'user_id' in session:
        return redirect(url_for('home'))
    return redirect(url_for('login'))

@app.route("/register", methods=["GET", "POST"])
def register():
    if 'user_id' in session:
        return redirect(url_for('home'))
        
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        name = request.form.get("name", "").strip()
        college = request.form.get("college", "기타")

        data = load_data()
        if any(user["user_id"] == username for user in data.get("users", [])):
            flash("이미 가입된 학번입니다.")
            return redirect(url_for("register"))
            
        hashed_password = generate_password_hash(password) # 비밀번호 암호화
        data["users"].append({
            "user_id": username,
            "password": hashed_password,
            "name": name,
            "college": college
        })
        save_data(data)
        
        flash("회원가입이 완료되었습니다. 로그인해주세요!")
        return redirect(url_for("login"))
        
    return render_page(REGISTER_HTML)

@app.route("/login", methods=["GET", "POST"])
def login():
    if 'user_id' in session:
        return redirect(url_for('home'))
        
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        
        data = load_data()
        user = next((u for u in data.get("users", []) if u["user_id"] == username), None)

        if user and check_password_hash(user["password"], password):
            session['user_id'] = user['user_id']
            session['user_name'] = user['name']
            session['college'] = user['college']
            return redirect(url_for("home"))
        else:
            flash("학번이나 비밀번호가 일치하지 않습니다.")
            return redirect(url_for("login"))
            
    return render_page(LOGIN_HTML)

@app.route("/home")
def home():
    data = load_data()
    for store in data["stores"]: store["avg_rating"] = get_avg_rating(store["reviews"])
    # 랭크가 있는 매장이 먼저 뜨고 그 다음 별점이 높은 순으로 정렬되도록 로직 수정
    trending = sorted([s for s in data["stores"] if s["isTrending"]], key=lambda x: (x.get("ssuchelin_rank", 0), x["avg_rating"]), reverse=True)
    return render_page(HOME_HTML, active_tab="home", trending_stores=trending)

@app.route("/search")
def search():
    data = load_data()
    
    category = request.args.get("category", "")
    max_price = request.args.get("max_price", "20000")
    max_distance = request.args.get("max_distance", "2000")
    sort_type = request.args.get("sort", "rating")
    
    filters = {
        "category": category,
        "max_price": max_price,
        "max_distance": max_distance,
        "sort": sort_type
    }
    
    filtered_stores = []
    for store in data["stores"]:
        store["avg_rating"] = get_avg_rating(store["reviews"])
        
        if filters["category"] and store.get("category") != filters["category"]: continue
        if store.get("priceRange", 0) > int(filters["max_price"]): continue
        if store.get("distanceNum", 9999) > int(filters["max_distance"]): continue
            
        filtered_stores.append(store)
        
    if sort_type == "rating":
        # 검색에서도 랭크 기반 우선 정렬 후 별점 정렬 적용
        filtered_stores.sort(key=lambda x: (x.get("ssuchelin_rank", 0), x["avg_rating"]), reverse=True)
    elif sort_type == "distance":
        filtered_stores.sort(key=lambda x: x.get("distanceNum", 9999))
        
    return render_page(SEARCH_HTML, active_tab="search", stores=filtered_stores, filters=filters)

@app.route("/store/<int:store_id>")
def store_detail(store_id):
    data = load_data()
    store = next((s for s in data["stores"] if s["id"] == store_id), None)
    if not store:
        flash("존재하지 않는 음식점입니다.")
        return redirect(url_for("home"))
    store["avg_rating"] = get_avg_rating(store["reviews"])
    return render_page(DETAIL_HTML, active_tab="none", store=store)

@app.route("/store/<int:store_id>/review", methods=["POST"])
def add_review(store_id):
    comment = request.form.get("comment", "").strip()
    try: rating = int(request.form.get("rating", "5"))
    except ValueError: rating = 5
    if comment:
        data = load_data()
        for s in data["stores"]:
            if s["id"] == store_id:
                s["reviews"].append({
                    "id": len(s["reviews"]) + 1, 
                    "author": session.get('user_name', '익명'),
                    "major": session.get('college', 'SSU 재학생'), 
                    "rating": rating, 
                    "text": comment
                })
                save_data(data)
                break
    return redirect(url_for("store_detail", store_id=store_id))

@app.route("/coupons")
def coupons():
    data = load_data()
    user_college = session.get('college', '기타')
    
    filtered_partnerships = [
        p for p in data.get("partnerships", []) 
        if p.get("target") == "전체" or p.get("target") == user_college
    ]
    return render_page(COUPONS_HTML, active_tab="coupons", partnerships=filtered_partnerships)

@app.route("/profile")
def profile():
    return render_page(PROFILE_HTML, active_tab="profile")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
