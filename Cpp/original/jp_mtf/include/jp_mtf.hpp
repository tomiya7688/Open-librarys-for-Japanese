#pragma once

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

namespace jp_mtf {

namespace detail {

/*
{
  "責務": { "make_initial_list": "move-to-front のリストを、0〜255 の昇順で作る"
}, "処理": [ "256 個の配列を用意する", "先頭から順に 0, 1, ..., 255 を入れる"
  ],
  "引数": {},
  "戻り値": { "list": "0〜255 の昇順に並んだリスト（大きさは常に 256）" },
  "副作用": {},
  "エラー": {},
  "補足": ["符号化と復号は、どちらもこの初期状態から始める"]
}
*/
inline std::array<std::uint8_t, 256> make_initial_list() {
  std::array<std::uint8_t, 256> list{};
  for (std::size_t i = 0; i < list.size(); ++i) {
    list[i] = static_cast<std::uint8_t>(i);
  }
  return list;
}

/*
{
  "責務": { "move_to_front": "リストの指定位置の値を先頭へ移し、それより前の値を
1 つずつ後ろへずらす" }, "処理": [ "指定位置の値を一時的に保存する",
    "指定位置から先頭へ向かって、各要素を 1 つ後ろへずらす",
    "保存した値を先頭へ入れる"
  ],
  "引数": {
    "list": "更新するリスト（大きさ 256）",
    "pos": "先頭へ移す値の位置（0 以上 255 以下）"
  },
  "戻り値": [],
  "副作用": { "list": "指定位置の値を先頭へ移し、他の値の並びを変える" },
  "エラー": {},
  "補足": ["pos が 256 以上になると範囲外を読むため、呼び出し側で必ず 0〜255
に収める"]
}
*/
inline void move_to_front(std::array<std::uint8_t, 256> &list,
                          std::size_t pos) {
  // 先頭へ移す値
  const std::uint8_t value = list[pos];
  // 先頭までの要素を 1 つずつ後ろへずらす
  for (std::size_t i = pos; i > 0; --i) {
    list[i] = list[i - 1];
  }
  list[0] = value;
}

} // namespace detail

/*
{
  "責務": { "mtf_encode": "バイト列を move-to-front
符号化し、各バイトのリスト内の位置の列を返す" }, "処理": [ "0〜255
の昇順のリストを用意する",
    "各バイトについて、リスト内の位置を符号として記録する",
    "そのバイトをリストの先頭へ移す",
    "全バイトを処理した符号の列を返す"
  ],
  "引数": {
    "text": "符号化するバイト列（UTF-8 など、バイト単位で扱う）"
  },
  "戻り値": { "codes": "符号の列。大きさは text と同じで、各値は 0〜255
の範囲に収まる" }, "副作用": {}, "エラー": {}, "補足": [ "同じバイトが続くと、2
回目以降の符号は 0 になる", "計算量は O(256 n)。n は text の大きさ"
  ]
}
*/
inline std::vector<std::uint8_t> mtf_encode(std::string_view text) {
  std::vector<std::uint8_t> codes;
  codes.reserve(text.size());
  // move-to-front のリスト。最初は 0〜255 の昇順
  auto list = detail::make_initial_list();
  for (char ch : text) {
    // 符号化する値（符号による影響を避けるため unsigned char で読む）
    const auto value = static_cast<std::uint8_t>(ch);
    // リストの中の位置。リストは 0〜255 の順列なので必ず見つかる
    const auto it = std::find(list.begin(), list.end(), value);
    const auto pos = static_cast<std::size_t>(it - list.begin());
    codes.push_back(static_cast<std::uint8_t>(pos));
    detail::move_to_front(list, pos);
  }
  return codes;
}

/*
{
  "責務": { "mtf_decode": "move-to-front の符号の列から、元のバイト列を復元する"
}, "処理": [ "0〜255 の昇順のリストを用意する",
    "各符号を位置とみなし、リストのその位置の値を出力する",
    "その値をリストの先頭へ移す",
    "全符号を処理したバイト列を返す"
  ],
  "引数": {
    "codes": "mtf_encode が返した符号の列"
  },
  "戻り値": { "text": "復元したバイト列。大きさは codes と同じ" },
  "副作用": {},
  "エラー": {},
  "補足": [
    "符号は uint8_t なので 255 以下であり、範囲外の例外は投げない",
    "計算量は O(256 n)。n は codes の大きさ"
  ]
}
*/
inline std::string mtf_decode(const std::vector<std::uint8_t> &codes) {
  std::string text;
  text.reserve(codes.size());
  // move-to-front のリスト。最初は 0〜255 の昇順
  auto list = detail::make_initial_list();
  for (std::uint8_t code : codes) {
    // 符号は 0〜255 なので、リストの位置として常に有効
    const auto pos = static_cast<std::size_t>(code);
    text.push_back(static_cast<char>(list[pos]));
    detail::move_to_front(list, pos);
  }
  return text;
}

/*
{
  "責務": { "前向き符号化": "mtf_encode の日本語の別名" },
  "処理": [ "mtf_encode に引数を渡し、結果をそのまま返す" ],
  "引数": {
    "text": "符号化するバイト列"
  },
  "戻り値": { "codes": "mtf_encode と同じ符号の列" },
  "副作用": {},
  "エラー": {},
  "補足": ["処理の内容は mtf_encode と同じ"]
}
*/
inline std::vector<std::uint8_t> 前向き符号化(std::string_view text) {
  return mtf_encode(text);
}

/*
{
  "責務": { "復号": "mtf_decode の日本語の別名" },
  "処理": [ "mtf_decode に引数を渡し、結果をそのまま返す" ],
  "引数": {
    "codes": "mtf_encode が返した符号の列"
  },
  "戻り値": { "text": "mtf_decode と同じバイト列" },
  "副作用": {},
  "エラー": {},
  "補足": ["処理の内容は mtf_decode と同じ"]
}
*/
inline std::string 復号(const std::vector<std::uint8_t> &codes) {
  return mtf_decode(codes);
}

} // namespace jp_mtf
