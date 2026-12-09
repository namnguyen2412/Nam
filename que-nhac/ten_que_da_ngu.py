"""Tên 64 quẻ bằng nhiều thứ tiếng và mẫu mô tả YouTube 7 thứ tiếng.

Tên Trung (giản thể) và Hàn theo cách gọi đầy đủ phổ biến; tên Nhật đổi từ tên Trung sang chữ Hán
kiểu Nhật; tên Đức theo bản Richard Wilhelm; tên Pháp theo bản dịch tiếng Pháp của Wilhelm.
"""
ZH = [None,
    "乾为天", "坤为地", "水雷屯", "山水蒙", "水天需", "天水讼", "地水师", "水地比", "风天小畜", "天泽履",
    "地天泰", "天地否", "天火同人", "火天大有", "地山谦", "雷地豫", "泽雷随", "山风蛊", "地泽临", "风地观",
    "火雷噬嗑", "山火贲", "山地剥", "地雷复", "天雷无妄", "山天大畜", "山雷颐", "泽风大过", "坎为水", "离为火",
    "泽山咸", "雷风恒", "天山遁", "雷天大壮", "火地晋", "地火明夷", "风火家人", "火泽睽", "水山蹇", "雷水解",
    "山泽损", "风雷益", "泽天夬", "天风姤", "泽地萃", "地风升", "泽水困", "水风井", "泽火革", "火风鼎",
    "震为雷", "艮为山", "风山渐", "雷泽归妹", "雷火丰", "火山旅", "巽为风", "兑为泽", "风水涣", "水泽节",
    "风泽中孚", "雷山小过", "水火既济", "火水未济"]
_JA_MAP = str.maketrans({"为": "為", "讼": "訟", "师": "師", "风": "風", "泽": "沢", "过": "過", "离": "離",
                         "遁": "遯", "损": "損", "渐": "漸", "归": "帰", "丰": "豊", "涣": "渙", "节": "節",
                         "济": "済", "蛊": "蠱", "临": "臨", "观": "観", "贲": "賁", "剥": "剝", "复": "復",
                         "颐": "頤", "兑": "兌", "谦": "謙", "壮": "壮", "随": "随"})
JA = [None] + [n.translate(_JA_MAP) for n in ZH[1:]]
KO = [None,
    "중천건", "중지곤", "수뢰둔", "산수몽", "수천수", "천수송", "지수사", "수지비", "풍천소축", "천택리",
    "지천태", "천지비", "천화동인", "화천대유", "지산겸", "뇌지예", "택뢰수", "산풍고", "지택림", "풍지관",
    "화뢰서합", "산화비", "산지박", "지뢰복", "천뢰무망", "산천대축", "산뢰이", "택풍대과", "중수감", "중화리",
    "택산함", "뇌풍항", "천산돈", "뇌천대장", "화지진", "지화명이", "풍화가인", "화택규", "수산건", "뇌수해",
    "산택손", "풍뢰익", "택천쾌", "천풍구", "택지췌", "지풍승", "택수곤", "수풍정", "택화혁", "화풍정",
    "중뢰진", "중산간", "풍산점", "뇌택귀매", "뇌화풍", "화산려", "중풍손", "중택태", "풍수환", "수택절",
    "풍택중부", "뇌산소과", "수화기제", "화수미제"]
DE = [None,
    "Das Schöpferische", "Das Empfangende", "Die Anfangsschwierigkeit", "Die Jugendtorheit", "Das Warten",
    "Der Streit", "Das Heer", "Das Zusammenhalten", "Des Kleinen Zähmungskraft", "Das Auftreten",
    "Der Friede", "Die Stockung", "Gemeinschaft mit Menschen", "Der Besitz von Großem", "Die Bescheidenheit",
    "Die Begeisterung", "Die Nachfolge", "Die Arbeit am Verdorbenen", "Die Annäherung", "Die Betrachtung",
    "Das Durchbeißen", "Die Anmut", "Die Zersplitterung", "Die Wiederkehr", "Die Unschuld",
    "Des Großen Zähmungskraft", "Die Ernährung", "Des Großen Übergewicht", "Das Abgründige", "Das Haftende",
    "Die Einwirkung", "Die Dauer", "Der Rückzug", "Des Großen Macht", "Der Fortschritt",
    "Die Verfinsterung des Lichts", "Die Sippe", "Der Gegensatz", "Das Hemmnis", "Die Befreiung",
    "Die Minderung", "Die Mehrung", "Der Durchbruch", "Das Entgegenkommen", "Die Sammlung",
    "Das Empordringen", "Die Bedrängnis", "Der Brunnen", "Die Umwälzung", "Der Tiegel",
    "Das Erregende", "Das Stillehalten", "Die Entwicklung", "Das heiratende Mädchen", "Die Fülle",
    "Der Wanderer", "Das Sanfte", "Das Heitere", "Die Auflösung", "Die Beschränkung",
    "Innere Wahrheit", "Des Kleinen Übergewicht", "Nach der Vollendung", "Vor der Vollendung"]
FR = [None,
    "Le Créateur", "Le Réceptif", "La difficulté initiale", "La folie juvénile", "L'attente",
    "Le conflit", "L'armée", "La solidarité", "Le pouvoir d'apprivoisement du petit", "La marche",
    "La paix", "La stagnation", "La communauté avec les hommes", "Le grand avoir", "L'humilité",
    "L'enthousiasme", "La suite", "Le travail sur ce qui est corrompu", "L'approche", "La contemplation",
    "Mordre au travers", "La grâce", "L'éclatement", "Le retour", "L'innocence",
    "Le pouvoir d'apprivoisement du grand", "La nourriture", "La prépondérance du grand", "L'insondable",
    "Ce qui s'attache", "L'influence", "La durée", "La retraite", "La puissance du grand", "Le progrès",
    "L'obscurcissement de la lumière", "La famille", "L'opposition", "L'obstacle", "La libération",
    "La diminution", "L'augmentation", "La percée", "Venir à la rencontre", "Le rassemblement",
    "La poussée vers le haut", "L'accablement", "Le puits", "La révolution", "Le chaudron",
    "L'éveilleur", "L'immobilisation", "Le progrès graduel", "L'épousée", "L'abondance",
    "Le voyageur", "Le doux", "Le serein", "La dissolution", "La limitation",
    "La vérité intérieure", "La prépondérance du petit", "Après l'accomplissement", "Avant l'accomplissement"]


def titles_descs(num, name_vi, en, insts_en, chapters, date):
    """Trả về [(ngôn ngữ, tiêu đề, mô tả)] cho 7 thứ tiếng."""
    out = []
    out.append(("Tiếng Việt", f"Quẻ {num} {name_vi} · Nhạc Kinh Dịch cổ phong thư giãn | NANVAU",
                f"Quẻ {name_vi} (quẻ số {num}). Bản nhạc không soạn trước: gieo ba đồng xu sáu lần ngày {date}, "
                f"quẻ chọn điệu, nhịp, giai điệu và từng nhạc cụ xưa (đàn tranh, đàn nguyệt, đàn nhị, sáo trúc, "
                f"tiêu, mõ, phách, chuông chùa...). Như lúa chín cúi đầu, như nước ở chỗ thấp, mọi dòng tự chảy về.\n\n"
                f"Nhạc để thư giãn, đọc sách, thiền, làm việc.\n\n{chapters}\n\n© NANVAU · I Ching Music. Vui lòng không đăng lại."))
    out.append(("English", f"{en} · I Ching Hexagram {num} | Ancient Vietnamese Temple Music | NANVAU",
                f"Hexagram {num} · {en} ({name_vi}). Nothing here was planned: three coins were thrown six times "
                f"({date}) and the hexagram chose the mode, tempo, melody and every traditional instrument: "
                f"{insts_en}. Like water, the music finds the low place.\n\n"
                f"For relaxing, reading, meditation and focus.\n\n{chapters}\n\n© NANVAU · I Ching Music. Please do not re-upload."))
    out.append(("中文", f"易经第{num}卦 {ZH[num]} · 古风寺院纯音乐 | NANVAU",
                f"易经第{num}卦「{ZH[num]}」。本曲并非事先创作：{date} 掷三枚铜钱六次，由所得之卦决定调式、节奏、旋律与每一件古乐器"
                f"（越南筝、月琴、二胡、竹笛、洞箫、木鱼、拍板、寺钟……）。上善若水，处众人之所恶。\n\n"
                f"适合放松、阅读、冥想与专注。\n\n{chapters}\n\n© NANVAU · I Ching Music 请勿转载。"))
    out.append(("日本語", f"易経 第{num}卦「{JA[num]}」古の寺の癒し音楽 | NANVAU",
                f"易経 第{num}卦「{JA[num]}」。この曲はあらかじめ作曲されたものではありません。{date}に三枚の硬貨を六回投げ、"
                f"出た卦が旋法・テンポ・旋律、そしてすべての古楽器（筝、月琴、二胡、竹笛、尺八、木魚、拍子木、寺の鐘…）を選びました。"
                f"水のように、低い所へ流れていく音楽です。\n\nリラックス、読書、瞑想、集中に。\n\n{chapters}\n\n"
                f"© NANVAU · I Ching Music 無断転載禁止"))
    out.append(("한국어", f"주역 {num}괘 {KO[num]} · 옛 사찰의 힐링 음악 | NANVAU",
                f"주역 제{num}괘 「{KO[num]}」. 이 곡은 미리 작곡되지 않았습니다. {date}에 동전 세 개를 여섯 번 던져 나온 괘가 "
                f"선법, 빠르기, 선율과 모든 전통 악기(쟁, 월금, 해금, 대금, 퉁소, 목탁, 박, 범종…)를 골랐습니다. "
                f"물처럼 낮은 곳으로 흐르는 음악.\n\n휴식, 독서, 명상, 집중을 위해.\n\n{chapters}\n\n"
                f"© NANVAU · I Ching Music 무단 재업로드 금지"))
    out.append(("Français", f"Hexagramme {num} · {FR[num]} | Musique ancienne des temples · Yi King | NANVAU",
                f"Hexagramme {num} du Yi King · {FR[num]} ({name_vi}). Rien n'a été composé à l'avance : trois pièces "
                f"lancées six fois ({date}), et l'hexagramme a choisi le mode, le tempo, la mélodie et chaque "
                f"instrument traditionnel. Comme l'eau, la musique cherche le lieu bas.\n\n"
                f"Pour se détendre, lire, méditer, se concentrer.\n\n{chapters}\n\n© NANVAU · I Ching Music. Merci de ne pas republier."))
    out.append(("Deutsch", f"Hexagramm {num} · {DE[num]} | Alte Tempelmusik · I Ging | NANVAU",
                f"Hexagramm {num} des I Ging · {DE[num]} ({name_vi}). Nichts wurde vorher komponiert: Drei Münzen, "
                f"sechsmal geworfen ({date}), und das Hexagramm wählte Tonart, Tempo, Melodie und jedes traditionelle "
                f"Instrument. Wie Wasser sucht die Musik den niedrigen Ort.\n\n"
                f"Zum Entspannen, Lesen, Meditieren und Konzentrieren.\n\n{chapters}\n\n© NANVAU · I Ching Music. Bitte nicht erneut hochladen."))
    return out


def titles_descs_ngu(num, name_vi, en, minutes, date):
    """Tiêu đề, mô tả 7 thứ tiếng cho bản nhạc ngủ dài."""
    h = f"{minutes // 60}h{minutes % 60:02d}" if minutes % 60 else f"{minutes // 60}h"
    c = "© NANVAU · I Ching Music"
    return [
        ("Tiếng Việt", f"Nhạc ngủ sâu {h} · Quẻ {num} {name_vi} · Nhạc cụ cổ, tiếng nước | NANVAU",
         f"{minutes} phút nhạc êm để ngủ ngon, theo quẻ {name_vi} (quẻ số {num}). Gieo ba đồng xu sáu lần ngày {date}: "
         f"quẻ chọn điệu, nhịp chậm như hơi thở và từng nhạc cụ xưa (sáo, tiêu, đàn tranh, đàn nguyệt, chuông chùa). "
         f"Không trống, không đổi đột ngột; nhạc thưa và nhỏ dần, cuối chỉ còn tiếng nước.\n\n"
         f"Để ngủ, nghỉ trưa, thiền, ru con.\n\n{c}. Vui lòng không đăng lại."),
        ("English", f"Deep Sleep Music {h} · I Ching Hexagram {num} {en} · Ancient Temple Instruments | NANVAU",
         f"{minutes} minutes of gentle music for deep sleep, from I Ching hexagram {num}, {en} ({name_vi}). "
         f"Three coins thrown six times ({date}) chose the mode, a slow breathing tempo and every traditional "
         f"instrument: bamboo flutes, zither, moon lute, temple bells. No drums, no sudden changes. The music grows "
         f"sparse and quiet until only water remains.\n\nFor sleep, naps, meditation and calm.\n\n{c}. Please do not re-upload."),
        ("中文", f"深度睡眠音乐 {h} · 易经第{num}卦 {ZH[num]} · 古乐器与流水声 | NANVAU",
         f"{minutes}分钟助眠轻音乐，取自易经第{num}卦「{ZH[num]}」。{date} 掷三枚铜钱六次，由卦象决定调式、如呼吸般缓慢的节奏"
         f"与每一件古乐器（竹笛、洞箫、古筝、月琴、寺钟）。无鼓点，无突变，音乐渐稀渐弱，最后只余流水。\n\n"
         f"适合睡眠、午休、冥想。\n\n{c} 请勿转载。"),
        ("日本語", f"深い眠りの音楽 {h}・易経 第{num}卦「{JA[num]}」・古楽器と水の音 | NANVAU",
         f"ぐっすり眠るための{minutes}分の音楽。易経 第{num}卦「{JA[num]}」より。{date}に三枚の硬貨を六回投げ、"
         f"卦が旋法、呼吸のようにゆっくりしたテンポ、古楽器（竹笛、尺八、筝、月琴、寺の鐘）を選びました。"
         f"太鼓なし、急な変化なし。音は次第に静かになり、最後は水の音だけが残ります。\n\n睡眠、昼寝、瞑想に。\n\n{c} 無断転載禁止"),
        ("한국어", f"깊은 잠을 위한 음악 {h} · 주역 {num}괘 {KO[num]} · 옛 악기와 물소리 | NANVAU",
         f"숙면을 위한 {minutes}분 음악, 주역 제{num}괘 「{KO[num]}」. {date}에 동전 세 개를 여섯 번 던져 나온 괘가 선법, "
         f"숨결처럼 느린 빠르기, 옛 악기(대금, 퉁소, 쟁, 월금, 범종)를 골랐습니다. 북 없음, 갑작스러운 변화 없음. "
         f"음악은 점점 잦아들어 마지막엔 물소리만 남습니다.\n\n수면, 낮잠, 명상을 위해.\n\n{c} 무단 재업로드 금지"),
        ("Français", f"Musique pour dormir {h} · Yi King hexagramme {num} {FR[num]} · Instruments anciens | NANVAU",
         f"{minutes} minutes de musique douce pour un sommeil profond, d'après l'hexagramme {num} du Yi King, "
         f"{FR[num]} ({name_vi}). Trois pièces lancées six fois ({date}) ont choisi le mode, un tempo lent comme la "
         f"respiration et chaque instrument ancien. Sans percussions ; la musique s'apaise jusqu'à ne laisser que l'eau.\n\n"
         f"Pour dormir, la sieste, la méditation.\n\n{c}. Merci de ne pas republier."),
        ("Deutsch", f"Musik zum Einschlafen {h} · I Ging Hexagramm {num} {DE[num]} · Alte Instrumente | NANVAU",
         f"{minutes} Minuten sanfte Musik für tiefen Schlaf, nach Hexagramm {num} des I Ging, {DE[num]} ({name_vi}). "
         f"Drei Münzen, sechsmal geworfen ({date}), wählten Tonart, ein Tempo so ruhig wie der Atem und jedes alte "
         f"Instrument. Keine Trommeln; die Musik wird leiser, bis nur das Wasser bleibt.\n\n"
         f"Zum Schlafen, für die Mittagsruhe, zur Meditation.\n\n{c}. Bitte nicht erneut hochladen."),
    ]
