# -*- coding: utf-8 -*-
"""2026 기·예능 교육 프로그램(팜플렛, board/eduschedule/1350) 을 옮겨 적은 원자료.
python tools/edu_source.py  ->  data/edu.json
요일: 1=월 … 7=일.  S(요일, 시작, 분, 지도자, 직함, 호실, **옵션)
분이 None 이면 팜플렛에 길이가 적혀 있지 않은 수업.
src: 'table' = 종목별 프로그램 표에 있는 수업, 'grid' = 교육운영시간표(격자)에만 있는 수업."""
import json, os

def S(day, start, minutes, teacher, role, room, **kw):
    d = dict(day=day, start=start, min=minutes, teacher=teacher, role=role, room=room)
    d.update(kw); return d

BO, JS = "보유자", "전승교육사"
GEN = "학생 및 일반인"

PROGRAMS = [
 dict(slug="jogakjang", name="조각장", kind="gi", des="국가무형유산", contacts=[], classes=[]),
 dict(slug="somokjang", name="소목장", kind="gi", des="국가무형유산", room="104",
  contacts=[(BO, "엄태조", "010-8580-4454")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="전통 목가구 제작 과정 배우기",
                sessions=[S(2, "10:00", 120, "엄태조", BO, "104")])]),
 dict(slug="daegojang", name="대고장", kind="gi", des="대구광역시 무형유산", room="201",
  contacts=[(BO, "김종문", "010-3518-2850"), (JS, "김기웅", "010-2507-8805"), (JS, "권태숙", "010-6545-8702")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="북 만들기",
                sessions=[S(4, "14:00", 120, "김종문·김기웅·권태숙", "보유자·전승교육사", "201")])]),
 dict(slug="dancheongjang", name="단청장", kind="gi", des="대구광역시 무형유산", room="106",
  contacts=[(BO, "전연호", "010-5498-0888")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="단청 문양 및 불화 그리기",
                sessions=[S(3, "14:00", 120, "전연호", BO, "106")])]),
 dict(slug="mopiljang", name="모필장", kind="gi", des="대구광역시 무형유산", room="105",
  contacts=[(BO, "이인훈", "010-3519-2515"), (JS, "이석현", "010-6433-6699")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="전통 붓 만들기",
                sessions=[S(4, "14:00", 120, "이인훈·이석현", "보유자·전승교육사", "105")])]),
 dict(slug="changhojang", name="창호장", kind="gi", des="대구광역시 무형유산", room="104",
  contacts=[(BO, "이종한", "010-3526-3615")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="전통 창호 배우기",
                sessions=[S(6, "14:00", 120, "이종한", BO, "104")])]),
 dict(slug="hahyangju", name="하향주", kind="gi", des="대구광역시 무형유산", contacts=[], classes=[]),

 dict(slug="gosan-nongak", name="고산농악", kind="yg", des="대구광역시 무형유산", room="103",
  contacts=[(BO, "황선우", "010-3517-4688")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="고산농악 기본 가락 및 전 과정 놀이",
                sessions=[S(5, "13:00", 50, "황선우", BO, "103")])]),
 dict(slug="gongsan-nongyo", name="공산농요", kind="yg", des="대구광역시 무형유산", room="202",
  contacts=[(BO, "송문창", "010-3665-3227"), (JS, "김창환", "010-8593-5556"), (JS, "정종철", "010-5514-3141")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="한국의 농요 및 공산농요",
                sessions=[S(4, "12:30", 50, "김창환", JS, "203"), S(4, "16:00", 50, "정종철", JS, "202"), S(4, "19:00", 50, "송문창", BO, "202")]),
           dict(level="중급반", fee="유료", target=GEN, content="공산농요, 지신밟기, 가락장구",
                sessions=[S(7, "10:30", 120, "김창환", JS, "203")]),
           dict(level="고급반", fee="유료", target=GEN, content="공산농요, 지신밟기, 가락장구",
                sessions=[S(7, "12:30", 120, "김창환", JS, "203")]),
           dict(level="문하생반", fee="유료", target=GEN, content="공산농요, 지신밟기, 가락장구",
                sessions=[S(4, "10:30", 120, "김창환", JS, "203")])]),
 dict(slug="nalmoe-bukchum", name="날뫼북춤", kind="yg", des="대구광역시 무형유산", room="103",
  contacts=[(BO, "윤종곤", "010-7266-0262"), (JS, "나문구", "010-3822-3594"), (JS, "주정화", "010-4511-0166")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="날뫼북춤 기본 가락 및 전 과정 놀이",
                sessions=[S(1, "10:00", 50, "주정화", JS, "103"), S(1, "11:00", 50, "윤종곤", BO, "103"), S(2, "17:00", 50, "나문구", JS, "103")])]),
 dict(slug="habin-deulsori", name="달성하빈들소리", kind="yg", des="대구광역시 무형유산", room="103",
  contacts=[(BO, "손봉회", "010-8589-4667"), (JS, "이상우", "010-3536-8282")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="달성하빈들소리 연행 과정",
                sessions=[S(1, "18:00", 50, "이상우", JS, "103"), S(4, "18:00", 50, "손봉회", BO, "103")])]),
 dict(slug="uksu-nongak", name="욱수농악", kind="yg", des="대구광역시 무형유산", room="103",
  contacts=[(BO, "손석철", "010-4705-3816"), (JS, "오문섭", "010-3813-5137")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="욱수농악 기초 가락 배우기(장고, 꽹과리)",
                sessions=[S(2, "10:30", 50, "손석철", BO, "103"), S(2, "13:00", None, "손석철", BO, "103"), S(3, "10:00", 50, "오문섭", JS, "103")]),
           dict(level="중급반", fee="유료", target=GEN, content="욱수농악, 설장구",
                sessions=[S(2, "09:30", 60, "손석철", BO, "103")])]),
 dict(slug="cheonwang-megi", name="천왕메기", kind="yg", des="대구광역시 무형유산", room="103",
  contacts=[(BO, "김수기", "010-3506-3536"), (JS, "박정덕", "010-3826-6551")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="천왕메기 선소리 및 기본 장단 배우기",
                sessions=[S(4, "10:00", 120, "김수기", BO, "103"), S(5, "17:00", 120, "박정덕", JS, "103")])]),

 dict(slug="gagok", name="가곡", kind="yi", des="대구광역시 무형유산", room="203",
  contacts=[(BO, "우장희", "010-3803-6667")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="발성법, 악보 보는 법, 기초 이론, 가곡 2곡",
                sessions=[S(3, "15:00", 50, "우장희", BO, "203")]),
           dict(level="중급반", fee="유료", target=GEN, content="이론, 가곡 5곡",
                sessions=[S(1, "13:00", 50, "우장희", BO, "202"), S(1, "15:00", 50, "우장희", BO, "202"), S(3, "18:00", None, "우장희", BO, "202")]),
           dict(level="문하생반", fee="유료", target="문하생", content="이론, 가곡 8곡",
                sessions=[S(7, "10:00", 300, "우장희", BO, "202", nth=3)]),
           dict(level="기초심화", fee="", target="", content="", src="grid",
                sessions=[S(2, "17:00", 120, "우장희", BO, "203")])]),
 dict(slug="dongbu-minyo", name="동부민요", kind="yi", des="대구광역시 무형유산", room="203",
  contacts=[(BO, "박수관", "010-5100-8100")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="동부민요 개요 및 메나리 선율 교육",
                sessions=[S(6, "10:00", 50, "박수관", BO, "203")]),
           dict(level="중급반", fee="유료", target=GEN, content="동부민요 창법과 실기 교육",
                sessions=[S(6, "09:00", 50, "박수관", BO, "203")])]),
 dict(slug="salpurichum", name="살풀이춤", kind="yi", des="대구광역시 무형유산", room="203",
  contacts=[(JS, "조은희", "010-2776-8920"), (JS, "변승희", "010-8311-0178")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="발디딤, 팔 동작 연습을 시작으로 기본무로 도입, 순서 익히기, 동선 연습, 시선 연습",
                sessions=[S(2, "13:00", 120, "변승희", JS, "203"), S(5, "17:00", 50, "조은희", JS, "203")]),
           dict(level="고급반", fee="유료", target=GEN, content="감정 표현과 호흡법",
                sessions=[S(5, "18:00", 120, "조은희", JS, "203")]),
           dict(level="문하생반", fee="유료", target=GEN, content="감정 표현과 호흡법",
                sessions=[S(2, "10:00", 50, "변승희", JS, "203")]),
           dict(level="이수자반", fee="유료", target=GEN, content="살풀이 전수",
                sessions=[S(2, "15:00", 120, "변승희", JS, "203")])]),
 dict(slug="sugeonchum", name="수건춤", kind="yi", des="대구광역시 무형유산", room="203",
  contacts=[(BO, "백년욱", "010-3179-3324"), (JS, "최화진", "010-7707-3783")],
  classes=[dict(level="어린이반", fee="유료", target=GEN, content="어린이 수건춤과 함께 한국무용 기본자세와 동작을 배우고 익히는 단계",
                sessions=[S(4, "17:00", 50, "최화진", JS, "203"), S(6, "13:00", 50, "백년욱", BO, "203")]),
           dict(level="초급반", fee="무료", target=GEN, content="수건춤을 배우기 전 민요에 맞추어 구성된 한국춤 기본 동작과 수건춤 기초를 배우고 익히는 단계",
                sessions=[S(4, "18:00", 50, "최화진", JS, "203"), S(6, "14:00", 50, "백년욱", BO, "203")]),
           dict(level="중급반", fee="유료", target=GEN, content="수건춤 및 다양한 한국 전통춤 작품을 배워 한국춤의 흥과 멋을 알아 가는 단계",
                sessions=[S(4, "19:00", 50, "최화진", JS, "203"), S(6, "15:00", 50, "백년욱", BO, "203")]),
           dict(level="문하생반", fee="유료", target="문하생", content="수건춤 전수",
                sessions=[S(6, "16:00", 240, "백년욱", BO, "203")])]),
 dict(slug="yeongje-sijo", name="영제시조", kind="yi", des="대구광역시 무형유산", room="202",
  contacts=[(BO, "박선애", "010-2538-2866"), (JS, "김향교", "010-5390-5262")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="영제시조의 이론과 실습 / 평시조, 반사설시조, 사설시조",
                sessions=[S(2, "14:00", 50, "박선애", BO, "202"), S(5, "15:00", 50, "김향교", JS, "202"), S(7, "15:00", 50, "김향교", JS, "202")]),
           dict(level="중급반", fee="유료", target=GEN, content="영제시조의 이론과 실습 / 평시조, 반사설시조, 사설시조",
                sessions=[S(2, "15:00", 50, "박선애", BO, "202"), S(5, "16:00", 50, "김향교", JS, "202")]),
           dict(level="고급반", fee="유료", target=GEN, content="영제시조의 이론과 실습 / 평시조, 반사설시조, 사설시조, 지름시조",
                sessions=[S(5, "17:00", 50, "김향교", JS, "202")]),
           dict(level="문하생반", fee="", target="", content="", src="grid",
                sessions=[S(7, "16:00", 50, "김향교", JS, "202")])]),
 dict(slug="simcheongga", name="판소리 심청가", kind="yi", des="대구광역시 무형유산", room="202",
  contacts=[(BO, "주운숙", "010-5404-1682")],
  classes=[dict(level="초급반", fee="무료", target=GEN, content="기초적인 이해, 발성 및 호흡, 구성 요소(소리, 아니리, 발림)",
                sessions=[S(2, "18:00", 50, "주운숙", BO, "202")]),
           dict(level="중급반", fee="", target="", content="", src="grid",
                sessions=[S(2, "17:00", 50, "주운숙", BO, "202")])]),
 dict(slug="heungboga", name="판소리 흥보가", kind="yi", des="대구광역시 무형유산", room="202",
  contacts=[(JS, "성정모", "010-4492-4484"), (JS, "정정미", "010-5687-0034")],
  classes=[dict(level="초급반 ①", fee="무료", target=GEN, content="판소리 흥보가, 판소리 고법",
                sessions=[S(4, "17:00", 50, "성정모", JS, "202")]),
           dict(level="초급반 ②", fee="무료", target=GEN, content="전통 판소리의 기본 익히기(흥보가, 국악가요, 민요)",
                sessions=[S(1, "17:00", 50, "정정미", JS, "203")]),
           dict(level="중급반", fee="유료", target=GEN, content="전통 판소리의 기본 익히기(흥보가, 국악가요, 민요)",
                sessions=[S(1, "18:00", 50, "정정미", JS, "203")])]),
]

DATA = dict(
  basis="2026 대구광역시 무형유산 전수교육관 기·예능 교육 프로그램",
  source="board/eduschedule/1350.html",
  first="2027-01", last="2027-12",
  # 휴관일: 매년 1월 1일, 설날 연휴, 추석 연휴 (2027년: 설날 2. 7., 추석 9. 15.)
  closed={"2027-01-01": "휴관", "2027-02-06": "설날 연휴", "2027-02-07": "설날 연휴", "2027-02-08": "설날 연휴",
          "2027-09-14": "추석 연휴", "2027-09-15": "추석 연휴", "2027-09-16": "추석 연휴"},
  rooms={"103": "기획전시 공연실", "104": "기능교육실", "105": "기능교육실", "106": "기능교육실",
         "201": "기능교육실", "202": "예능1실", "203": "예능2실"},
  kinds={"gi": "기능종목", "yg": "예능 단체종목", "yi": "예능 개인종목"},
  office="053-341-7755",
  programs=[dict(p, contacts=[dict(role=r, name=n, tel=t) for (r, n, t) in p["contacts"]]) for p in PROGRAMS],
)

if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, "data", "edu.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(DATA, f, ensure_ascii=False, indent=1)
    n = sum(len(c["sessions"]) for p in DATA["programs"] for c in p["classes"])
    print("programs", len(DATA["programs"]), "with classes", sum(1 for p in DATA["programs"] if p["classes"]), "sessions", n)
    by = {}
    for p in DATA["programs"]:
        for c in p["classes"]:
            for s in c["sessions"]: by[s["day"]] = by.get(s["day"], 0) + 1
    print({ "월화수목금토일"[k-1]: v for k, v in sorted(by.items()) })
