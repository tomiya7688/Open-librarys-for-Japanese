#include <cstdio>
#include <optional>
#include <string>

#include "jp_ring_buffer.hpp"

/*
{
  "責務": { "main": "循環バッファの基本的な使い方を示す" },
  "処理": [
    "容量 3 の循環バッファを作り、文字列を 4 個 push する（4 個目は満杯のため失敗する）",
    "1 個取り出してから再度 push し、先頭から順に取り出して表示する"
  ],
  "引数": {},
  "戻り値": { "status": "常に 0" },
  "副作用": { "標準出力": "push の結果と取り出した値を表示する" },
  "例外": { "std::invalid_argument": "容量が 0 のときに投げられるが、この例では容量 3 のため起きない" },
  "補足": ["日本語の別名 循環バッファ<T> も同じ型を指す"]
}
*/
int main() {
    jp_ring_buffer::循環バッファ<std::string> buf(3);

    const char* words[] = {"りんご", "みかん", "いちご", "ぶどう"};
    for (const char* w : words) {
        // 満杯のときは false が返り、値は入らない
        const bool ok = buf.push(w);
        std::printf("push %s: %s\n", w, ok ? "ok" : "満杯");
    }

    // 先頭を 1 個取り出すと空きができ、次の push が成功する
    std::optional<std::string> first = buf.pop();
    if (first.has_value()) {
        std::printf("pop: %s\n", first->c_str());
    }
    std::printf("push ぶどう: %s\n", buf.push("ぶどう") ? "ok" : "満杯");

    // 残りを先頭から順に取り出す
    while (!buf.empty()) {
        std::optional<std::string> v = buf.pop();
        std::printf("pop: %s\n", v->c_str());
    }
    return 0;
}
