"""都道府県の JIS コード・名称・地方区分を扱う（標準ライブラリのみ）。

JIS X 0401 のコード 01〜47 と、都道府県名・ふりがな・地方区分の表を 1 か所にまとめる。
表記の揺れ（「東京」「東京都」「とうきょう」「トウキョウ」）は from_name で吸収する。
"""

import re
import unicodedata
from dataclasses import dataclass

# 北海道のコード（01）。北海道は「北海道」だけを名前として受け付けるため、特別に扱う
_HOKKAIDO_CODE = 1

# 名前の末尾から外す都府県の文字（北海道の「道」は外さない）
_KANJI_SUFFIXES = ("都", "府", "県")

# ふりがなの末尾から外す語尾（けん・ふ・と）。北海道には付けない
_KANA_SUFFIXES = ("けん", "ふ", "と")

# 47 件の表。並びは (コード, 都道府県名, 短い名前, ふりがな（平仮名）, 地方区分)
_TABLE = (
    (1, "北海道", "北海道", "ほっかいどう", "北海道"),
    (2, "青森県", "青森", "あおもりけん", "東北"),
    (3, "岩手県", "岩手", "いわてけん", "東北"),
    (4, "宮城県", "宮城", "みやぎけん", "東北"),
    (5, "秋田県", "秋田", "あきたけん", "東北"),
    (6, "山形県", "山形", "やまがたけん", "東北"),
    (7, "福島県", "福島", "ふくしまけん", "東北"),
    (8, "茨城県", "茨城", "いばらきけん", "関東"),
    (9, "栃木県", "栃木", "とちぎけん", "関東"),
    (10, "群馬県", "群馬", "ぐんまけん", "関東"),
    (11, "埼玉県", "埼玉", "さいたまけん", "関東"),
    (12, "千葉県", "千葉", "ちばけん", "関東"),
    (13, "東京都", "東京", "とうきょうと", "関東"),
    (14, "神奈川県", "神奈川", "かながわけん", "関東"),
    (15, "新潟県", "新潟", "にいがたけん", "中部"),
    (16, "富山県", "富山", "とやまけん", "中部"),
    (17, "石川県", "石川", "いしかわけん", "中部"),
    (18, "福井県", "福井", "ふくいけん", "中部"),
    (19, "山梨県", "山梨", "やまなしけん", "中部"),
    (20, "長野県", "長野", "ながのけん", "中部"),
    (21, "岐阜県", "岐阜", "ぎふけん", "中部"),
    (22, "静岡県", "静岡", "しずおかけん", "中部"),
    (23, "愛知県", "愛知", "あいちけん", "中部"),
    (24, "三重県", "三重", "みえけん", "近畿"),
    (25, "滋賀県", "滋賀", "しがけん", "近畿"),
    (26, "京都府", "京都", "きょうとふ", "近畿"),
    (27, "大阪府", "大阪", "おおさかふ", "近畿"),
    (28, "兵庫県", "兵庫", "ひょうごけん", "近畿"),
    (29, "奈良県", "奈良", "ならけん", "近畿"),
    (30, "和歌山県", "和歌山", "わかやまけん", "近畿"),
    (31, "鳥取県", "鳥取", "とっとりけん", "中国"),
    (32, "島根県", "島根", "しまねけん", "中国"),
    (33, "岡山県", "岡山", "おかやまけん", "中国"),
    (34, "広島県", "広島", "ひろしまけん", "中国"),
    (35, "山口県", "山口", "やまぐちけん", "中国"),
    (36, "徳島県", "徳島", "とくしまけん", "四国"),
    (37, "香川県", "香川", "かがわけん", "四国"),
    (38, "愛媛県", "愛媛", "えひめけん", "四国"),
    (39, "高知県", "高知", "こうちけん", "四国"),
    (40, "福岡県", "福岡", "ふくおかけん", "九州"),
    (41, "佐賀県", "佐賀", "さがけん", "九州"),
    (42, "長崎県", "長崎", "ながさきけん", "九州"),
    (43, "熊本県", "熊本", "くまもとけん", "九州"),
    (44, "大分県", "大分", "おおいたけん", "九州"),
    (45, "宮崎県", "宮崎", "みやざきけん", "九州"),
    (46, "鹿児島県", "鹿児島", "かごしまけん", "九州"),
    (47, "沖縄県", "沖縄", "おきなわけん", "沖縄"),
)


# {
#   "責務": {"Prefecture": "1 つの都道府県の JIS コード・名称・ふりがな・地方区分を不変に保持する"},
#   "フィールド": {
#     "code": "JIS X 0401 の都道府県コード（1〜47 の整数）",
#     "name": "都道府県名（例: 東京都・北海道）",
#     "short_name": "短い名前（例: 東京・北海道）",
#     "kana": "ふりがな（平仮名。例: とうきょうと）",
#     "region": "地方区分（北海道・東北・関東・中部・近畿・中国・四国・九州・沖縄）"
#   },
#   "処理": ["frozen の dataclass として値を保持する", "生成後の変更を禁止する"],
#   "エラー": {"FrozenInstanceError": "生成後にフィールドへ代入しようとした場合（dataclasses が送出する）"},
#   "補足": ["公開関数 from_code・from_name・all_prefectures が返す値として使う", "値の比較は全フィールドで行う"]
# }
@dataclass(frozen=True)
class Prefecture:
    # JIS コード（1〜47）
    code: int
    # 都道府県名（例: 東京都）
    name: str
    # 短い名前（例: 東京）
    short_name: str
    # ふりがな（平仮名）
    kana: str
    # 地方区分
    region: str


# 表から Prefecture の一覧を作る（コード順。表の並びをそのまま使う）
_PREFECTURES = tuple(Prefecture(*row) for row in _TABLE)

# コードから Prefecture を引く辞書
_BY_CODE = {p.code: p for p in _PREFECTURES}


# {
#   "責務": {"_normalize": "文字列を NFKC で正規化し、前後の空白を取り除く"},
#   "処理": ["NFKC で全角英数字・半角カナを標準形にする", "前後の空白を取り除く"],
#   "引数": {"text": "正規化する文字列"},
#   "戻り値": {"normalized": "正規化後の文字列"},
#   "補足": ["全角の空白（U+3000）も NFKC で半角の空白になり、strip で取り除かれる"]
# }
def _normalize(text: str) -> str:
    # 全角英数字・半角カナなどを標準の形にする
    normalized = unicodedata.normalize("NFKC", text)
    # 前後の空白を取り除く
    return normalized.strip()


# {
#   "責務": {"_to_hiragana": "カタカナを平仮名に直す（他の文字は変えない）"},
#   "処理": ["ァ（U+30A1）からヶ（U+30F6）の範囲を 0x60 だけ減らして平仮名にする", "それ以外の文字はそのまま残す"],
#   "引数": {"text": "変換する文字列"},
#   "戻り値": {"hiragana": "カタカナを平仮名に変えた文字列"}
# }
def _to_hiragana(text: str) -> str:
    # 1 文字ずつ見て、カタカナの範囲だけ平仮名に直す
    return "".join(
        chr(ord(ch) - 0x60) if "ァ" <= ch <= "ヶ" else ch
        for ch in text
    )


# {
#   "責務": {"_strip_suffix": "末尾の語尾（都府県・けん・ふ・と など）を 1 つ外す"},
#   "処理": ["候補の語尾を順に調べる", "末尾に一致し、残りが空にならなければ外して返す", "一致しなければ元の文字列を返す"],
#   "引数": {"text": "外す対象の文字列", "suffixes": "外してよい語尾の並び"},
#   "戻り値": {"stripped": "語尾を外した文字列（外せない時は text のまま）"},
#   "補足": ["「東京都」は「東京」になる。「都」1 文字だけの入力は外さない（残りが空になるため）"]
# }
def _strip_suffix(text: str, suffixes: tuple) -> str:
    # 語尾の候補を 1 つずつ確かめる
    for suffix in suffixes:
        # 末尾が一致し、外した後も文字が残る時だけ外す
        if text.endswith(suffix) and len(text) > len(suffix):
            return text[: -len(suffix)]
    # 外せなければそのまま返す
    return text


# {
#   "責務": {"_require_code_number": "整数のコードが 1〜47 の範囲にあることを確かめる"},
#   "処理": ["範囲外なら ValueError を送出する"],
#   "引数": {"number": "確かめる整数のコード"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"ValueError": "1 より小さい、または 47 より大きい"}
# }
def _require_code_number(number: int) -> None:
    # JIS の都道府県コードは 1〜47 の範囲に限る
    if number < 1 or number > 47:
        raise ValueError("code は 1 から 47 の範囲である必要があります")


# {
#   "責務": {"from_code": "JIS コードから都道府県を返す"},
#   "処理": [
#     "bool なら TypeError を送出する",
#     "int ならそのまま番号として使う",
#     "str なら NFKC で正規化し、2 桁の数字でなければ ValueError を送出する",
#     "それ以外の型なら TypeError を送出する",
#     "1〜47 の範囲を確かめ、範囲外なら ValueError を送出する",
#     "コードに対応する Prefecture を返す"
#   ],
#   "引数": {"code": "整数（1〜47）または 2 桁の数字文字列（\"01\"〜\"47\"）"},
#   "戻り値": {"prefecture": "コードに対応する Prefecture"},
#   "エラー": {
#     "TypeError": "bool・整数・文字列以外の型",
#     "ValueError": "範囲外の整数、または 2 桁の数字でない文字列"
#   },
#   "補足": ["文字列は前後の空白を外さない（\"01 \" は ValueError）", "全角数字（\"０１\"）は NFKC で半角になるので受け付ける"]
# }
def from_code(code) -> Prefecture:
    # bool は int の一種だが、コードとしては受け付けない
    if isinstance(code, bool):
        raise TypeError("code は整数または文字列である必要があります（bool は不可）")
    # 整数はそのまま番号にする
    if isinstance(code, int):
        number = code
    # 文字列は全角数字を半角にしてから 2 桁の数字か確かめる
    elif isinstance(code, str):
        text = unicodedata.normalize("NFKC", code)
        if not re.fullmatch(r"[0-9]{2}", text):
            raise ValueError("code の文字列は 2 桁の数字（例: \"01\"）である必要があります")
        number = int(text)
    # それ以外の型は受け付けない
    else:
        raise TypeError("code は整数または文字列である必要があります")
    # 1〜47 の範囲を確かめる
    _require_code_number(number)
    # コードに対応する都道府県を返す
    return _BY_CODE[number]


# {
#   "責務": {"from_name": "都道府県名（表記の揺れを含む）から都道府県を返す"},
#   "処理": [
#     "str でなければ TypeError を送出する",
#     "NFKC と前後の空白の除去で正規化する",
#     "空なら ValueError を送出する",
#     "ふりがなはカタカナを平仮名に直す",
#     "北海道は「北海道」「ほっかいどう」だけを受け付ける",
#     "他の都道府県は、入力そのものと末尾の都府県（または語尾）を外した形の両方で名称・短い名前・ふりがなと比べる",
#     "一致した Prefecture を返す",
#     "どれにも一致しなければ ValueError を送出する"
#   ],
#   "引数": {"name": "都道府県名（「東京都」「東京」「とうきょう」「トウキョウ」など）"},
#   "戻り値": {"prefecture": "名前に対応する Prefecture"},
#   "エラー": {
#     "TypeError": "文字列でない",
#     "ValueError": "空文字・空白だけ、または対応する都道府県がない"
#   },
#   "補足": [
#     "「都」「府」「県」の有無は区別しない（「京都」「京都府」は同じ）",
#     "北海道の「道」は外さない。「北海」は北海道にならない"
#   ]
# }
def from_name(name) -> Prefecture:
    # 文字列以外は受け付けない
    if not isinstance(name, str):
        raise TypeError("name は文字列（str）である必要があります")
    # 全角英数字と前後の空白を正規化する
    text = _normalize(name)
    # 空の入力は対応がない
    if text == "":
        raise ValueError("name が空です")
    # ふりがなは平仮名で比べる（カタカナ入力も受け付ける）
    kana_text = _to_hiragana(text)
    # 入力そのものと、語尾を外した形の両方を候補にする
    kanji_forms = {text, _strip_suffix(text, _KANJI_SUFFIXES)}
    kana_forms = {kana_text, _strip_suffix(kana_text, _KANA_SUFFIXES)}
    # 47 件を順に確かめる
    for p in _PREFECTURES:
        # 北海道は「北海道」「ほっかいどう」だけを受け付ける（「道」を外さない）
        if p.code == _HOKKAIDO_CODE:
            if text == p.name or kana_text == p.kana:
                return p
            continue
        # 名称・短い名前、またはふりがな（語尾を外した形を含む）のどちらかが一致すれば返す
        kanji_keys = {p.name, p.short_name}
        kana_keys = {p.kana, _strip_suffix(p.kana, _KANA_SUFFIXES)}
        if kanji_forms & kanji_keys or kana_forms & kana_keys:
            return p
    # どの都道府県にも一致しなかった
    raise ValueError(f"対応する都道府県がありません: {name!r}")


# {
#   "責務": {"all_prefectures": "全 47 件の都道府県を JIS コード順のリストで返す"},
#   "処理": ["表の並び（コード順）から新しいリストを作る", "リストを返す"],
#   "戻り値": {"prefectures": "Prefecture の list（1 から 47 の順）"},
#   "副作用": {"呼び出し元のリスト": "毎回新しいリストを返すため、変更しても内部の表には影響しない"},
#   "補足": ["要素の Prefecture は不変なので、リストを変えても値は壊れない"]
# }
def all_prefectures() -> list:
    # 内部の表から新しいリストを作って返す
    return list(_PREFECTURES)


# {
#   "責務": {"region_of": "都道府県の地方区分を返す"},
#   "処理": ["引数が Prefecture か確かめる", "地方区分の文字列を返す"],
#   "引数": {"prefecture": "地方区分を調べる Prefecture"},
#   "戻り値": {"region": "地方区分（北海道・東北・関東・中部・近畿・中国・四国・九州・沖縄）"},
#   "エラー": {"TypeError": "Prefecture でない値を渡した場合"}
# }
def region_of(prefecture: Prefecture) -> str:
    # Prefecture 以外は地方区分を持たない
    if not isinstance(prefecture, Prefecture):
        raise TypeError("prefecture は Prefecture である必要があります")
    # 表に入っている地方区分を返す
    return prefecture.region
