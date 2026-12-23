#pragma once

#include <cstddef>
#include <cstdint>
#include <string_view>
#include <vector>

namespace jp_grapheme_count {

namespace detail {

/*
{
  "責務": { "Kind": "1 つの文字が、クラスタの区切り判定でどの分類に入るかを表す"
}, "処理": [], "引数": {}, "戻り値": {}, "副作用": [], "エラー": {}, "補足":
["Other 以外は、区切り判定（is_boundary）で特別に扱う"]
}
*/
enum class Kind {
  Other,   // 通常の文字。前後の関係で区切りを決める
  Control, // 制御文字（改行など）。前後で必ず区切る
  Extend, // 結合文字・異体字セレクタ。直前のクラスタに含める
  Zwj,    // ZWJ（U+200D）。直前と直後を 1 クラスタにする
  Invalid // 不正な UTF-8 の 1 バイト。必ず単独のクラスタになる
};

/*
{
  "責務": { "Decoded": "UTF-8 の 1 文字を、コードポイント・バイト長・妥当性で表す" }, "処理": [], "引数": {},
  "戻り値": {},
  "副作用": [],
  "エラー": {},
  "補足": ["不正な場合は、先頭の 1 バイトだけを 1 文字として扱う"]
}
*/
struct Decoded {
  std::uint32_t cp; // コードポイント。不正な場合は 0（判定には使わない）
  std::size_t length; // この文字が占めるバイト数（必ず 1 以上）
  bool valid; // 妥当な UTF-8 の文字なら true、不正な 1 バイトなら false
};

/*
{
  "責務": { "Range": "連続するコードポイントの範囲（両端を含む）を表す" },
  "処理": [],
  "引数": {},
  "戻り値": {},
  "副作用": [],
  "エラー": {},
  "補足": ["範囲の表を、初期化子リストで書けるようにするための型"]
}
*/
struct Range {
  std::uint32_t first; // 範囲の先頭のコードポイント
  std::uint32_t last; // 範囲の末尾のコードポイント（この値を含む）
};

/*
{
  "責務": { "extend_ranges":
"Extend（結合文字・異体字セレクタ）に分類するコードポイントの範囲の表" },
  "処理": [],
  "引数": {},
  "戻り値": {},
  "副作用": [],
  "エラー": {},
  "補足": [
    "0300〜036F は結合分音記号（結合文字）",
    "3099〜309A は仮名の結合濁点・結合半濁点（「か」+ 結合点 を 1 クラスタにするため）", "FE00〜FE0F は異体字セレクタ", "UAX #29 の全 Extend は含まない（対象外）"
  ]
}
*/
inline constexpr Range extend_ranges[] = {
    {0x0300, 0x036F}, // 結合分音記号
    {0x3099, 0x309A}, // 仮名の結合濁点・結合半濁点
    {0xFE00, 0xFE0F}, // 異体字セレクタ
};

/*
{
  "責務": { "decode_at": "指定位置の UTF-8 文字を 1 つ取り出す" },
  "処理": [
    "ASCII は 1 バイトでそのまま返す",
    "先頭バイトから続きバイト数と最小値を決める（過剰な長さの符号化を防ぐため）",
    "続きバイトが足りない、形式が 10xxxxxx でない、過剰な長さ・サロゲート・上限超えなら、先頭 1 バイトを不正として返す",
    "妥当ならコードポイントと長さを返す"
  ],
  "引数": {
    "text": "UTF-8 文字列",
    "pos": "取り出す位置のバイト番号（text.size() 未満であること）"
  },
  "戻り値": { "Decoded": "取り出した文字の情報。pos は変更しない" },
  "副作用": [],
  "エラー": {},
  "補足": ["例外は投げない", "戻り値の length は必ず 1 以上なので、呼び出し側は必ず前に進む"]
}
*/
inline Decoded decode_at(std::string_view text, std::size_t pos) {
  const unsigned char lead = static_cast<unsigned char>(text[pos]);

  // ASCII は 1 バイトでそのまま返す
  if (lead < 0x80) {
    return Decoded{lead, 1, true};
  }

  // 先頭バイトから、続きバイト数と最小値を決める
  std::size_t extra = 0;
  std::uint32_t cp = 0;
  std::uint32_t min_cp = 0;
  if (lead >= 0xC2 && lead <= 0xDF) {
    extra = 1;
    cp = lead & 0x1F;
    min_cp = 0x80;
  } else if (lead >= 0xE0 && lead <= 0xEF) {
    extra = 2;
    cp = lead & 0x0F;
    min_cp = 0x800;
  } else if (lead >= 0xF0 && lead <= 0xF4) {
    extra = 3;
    cp = lead & 0x07;
    min_cp = 0x10000;
  } else {
    // 続きバイトだけ、または使われない先頭バイトは不正
    return Decoded{0, 1, false};
  }

  // 続きバイトが足りなければ不正
  if (pos + extra >= text.size()) {
    return Decoded{0, 1, false};
  }

  // 続きバイトを順に取り込み、形式（10xxxxxx）を確かめる
  for (std::size_t i = 1; i <= extra; ++i) {
    const unsigned char b = static_cast<unsigned char>(text[pos + i]);
    if ((b & 0xC0) != 0x80) {
      return Decoded{0, 1, false};
    }
    cp = (cp << 6) | (b & 0x3F);
  }

  // 過剰な長さの符号化、サロゲート、Unicode の上限超えは不正
  if (cp < min_cp || cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) {
    return Decoded{0, 1, false};
  }

  return Decoded{cp, extra + 1, true};
}

/*
{
  "責務": { "is_extend": "コードポイントが extend_ranges のいずれかの範囲に入るかを調べる" }, "処理": [ "表の各範囲について、first 以上 last 以下かを確かめる", "1 つでも入れば true を返す"
  ],
  "引数": {
    "cp": "調べるコードポイント"
  },
  "戻り値": { "is_extend": "Extend の範囲に入るなら true" },
  "副作用": [],
  "エラー": {},
  "補足": []
}
*/
inline bool is_extend(std::uint32_t cp) {
  for (const Range &r : extend_ranges) {
    if (cp >= r.first && cp <= r.last) {
      return true;
    }
  }
  return false;
}

/*
{
  "責務": { "classify": "取り出した 1 文字を、区切り判定の分類へ写す" },
  "処理": [
    "妥当でない文字は Invalid",
    "U+200D は Zwj",
    "制御文字（0x00〜0x1F、0x7F、0x80〜0x9F）は Control",
    "extend_ranges に入るコードポイントは Extend",
    "それ以外は Other"
  ],
  "引数": {
    "ch": "decode_at で取り出した文字の情報"
  },
  "戻り値": { "kind": "文字の分類" },
  "副作用": [],
  "エラー": {},
  "補足": ["判定の順序は、不正 → ZWJ → 制御 → Extend → その他"]
}
*/
inline Kind classify(const Decoded &ch) {
  if (!ch.valid) {
    return Kind::Invalid;
  }
  if (ch.cp == 0x200D) {
    return Kind::Zwj;
  }
  if (ch.cp < 0x20 || (ch.cp >= 0x7F && ch.cp <= 0x9F)) {
    return Kind::Control;
  }
  if (is_extend(ch.cp)) {
    return Kind::Extend;
  }
  return Kind::Other;
}

/*
{
  "責務": { "is_boundary":
"直前の文字の分類と次の文字の分類の間で、クラスタを区切るかを決める" }, "処理":
[ "どちらかが Invalid なら区切る（不正な 1 バイトは単独のクラスタ）",
    "どちらかが Control なら区切る（制御文字は単独のクラスタ）",
    "直前が Zwj なら区切らない（ZWJ の直後を直前と連結する）",
    "次が Extend か Zwj なら区切らない（直前のクラスタに含める）",
    "それ以外は区切る"
  ],
  "引数": {
    "prev": "直前の文字の分類",
    "cur": "次の文字の分類"
  },
  "戻り値": { "boundary": "区切る（次の文字がクラスタの開始になる）なら true" },
  "副作用": [],
  "エラー": {},
  "補足": ["UAX #29 の一部。CR と LF の連結（GB3）は含めず、制御文字は常に単独とする"]
}
*/
inline bool is_boundary(Kind prev, Kind cur) {
  if (prev == Kind::Invalid || cur == Kind::Invalid) {
    return true;
  }
  if (prev == Kind::Control || cur == Kind::Control) {
    return true;
  }
  if (prev == Kind::Zwj) {
    return false;
  }
  if (cur == Kind::Extend || cur == Kind::Zwj) {
    return false;
  }
  return true;
}

/*
{
  "責務": { "for_each_cluster":
"文字列を先頭から走査し、各クラスタの開始バイト位置を順に関数へ渡す" }, "処理":
[ "空文字列なら何もしない", "先頭の位置を、最初のクラスタの開始として渡す",
    "以降は文字ごとに分類し、is_boundary が真なら、その文字の位置を渡す",
    "位置は文字の長さ分だけ進むので、必ず終わる"
  ],
  "引数": {
    "text": "走査する UTF-8 文字列",
    "on_start": "クラスタの開始バイト位置（std::size_t）を 1 つずつ受け取る関数オブジェクト"
  },
  "戻り値": [],
  "副作用": { "on_start": "クラスタの開始ごとに呼ばれる" },
  "エラー": {},
  "補足": ["テンプレートなので、呼び出し側のラムダを直接使える"]
}
*/
template <typename OnStart>
inline void for_each_cluster(std::string_view text, OnStart on_start) {
  if (text.empty()) {
    return;
  }

  // 先頭の文字は必ずクラスタの開始になる
  std::size_t pos = 0;
  const Decoded first = decode_at(text, pos);
  on_start(pos);
  Kind prev_kind = classify(first);
  pos += first.length;

  while (pos < text.size()) {
    const Decoded cur = decode_at(text, pos);
    const Kind cur_kind = classify(cur);
    if (is_boundary(prev_kind, cur_kind)) {
      on_start(pos);
    }
    prev_kind = cur_kind;
    pos += cur.length;
  }
}

} // namespace detail

/*
{
  "責務": { "grapheme_boundaries": "UTF-8 文字列の各書記素クラスタの開始バイト位置を、先頭から順に返す" }, "処理": [
    "detail::for_each_cluster で各クラスタの開始位置を走査する",
    "開始位置を順に vector へ追加する"
  ],
  "引数": {
    "text": "数える UTF-8 文字列（不正なバイトを含んでもよい）"
  },
  "戻り値": { "starts": "開始バイト位置の列。先頭は 0 で、空文字列なら空の列" },
  "副作用": [],
  "エラー": {},
  "補足": [
    "例外は投げない（vector の確保で std::bad_alloc は起こりうる）",
    "設計書の list は、C++ では std::vector で表す"
  ]
}
*/
inline std::vector<std::size_t> grapheme_boundaries(std::string_view text) {
  std::vector<std::size_t> starts;
  detail::for_each_cluster(
      text, [&starts](std::size_t start) { starts.push_back(start); });
  return starts;
}

/*
{
  "責務": { "grapheme_count": "UTF-8 文字列の書記素クラスタの数を返す" },
  "処理": [
    "detail::for_each_cluster で走査し、クラスタの開始ごとに数を 1 増やす",
    "vector は作らない"
  ],
  "引数": {
    "text": "数える UTF-8 文字列（不正なバイトを含んでもよい）"
  },
  "戻り値": { "count": "クラスタの数。空文字列なら 0" },
  "副作用": [],
  "エラー": {},
  "補足": ["例外は投げない", "不正な 1 バイトは、それぞれ 1 クラスタとして数える"]
}
*/
inline std::size_t grapheme_count(std::string_view text) {
  std::size_t count = 0;
  detail::for_each_cluster(text, [&count](std::size_t) { ++count; });
  return count;
}

} // namespace jp_grapheme_count
