#include "jp_json_escape.hpp"

#include <cstdio>
#include <string>
#include <string_view>

namespace {

// 失敗した検査の数
int g_failures = 0;
// 実行した検査の数
int g_checks = 0;

/*
{
  "責務": { "expect_equal": "文字列が期待どおりかを検査する" },
  "処理": [
    "検査数を1増やす",
    "実際の値と期待値が違えば失敗数を増やし、標準エラーに両方の値を表示する"
  ],
  "引数": {
    "actual": "実際の値",
    "expected": "期待する値",
    "label": "失敗時に表示する検査の名前"
  },
  "戻り値": [],
  "副作用": {
    "標準エラー": "失敗時に検査名と値を表示する",
    "検査カウンタ": "検査数と失敗数を更新する"
  }
}
*/
void expect_equal(const std::string& actual, const std::string& expected, const char* label) {
    ++g_checks;
    if (actual != expected) {
        ++g_failures;
        std::fprintf(stderr, "FAIL: %s (actual: [%s], expected: [%s])\n",
                     label, actual.c_str(), expected.c_str());
    }
}

/*
{
  "責務": { "run_tests": "エスケープと引用符付けの全検査をまとめて実行する" },
  "処理": [
    "日本語・引用符と円記号・改行とタブ・制御文字・0x7F・不正な UTF-8 を escape_json_string で検査する",
    "同じ入力を quote_json_string で検査し、前後の引用符を確かめる",
    "失敗が1件でもあれば 1 を返し、なければ 0 を返す"
  ],
  "引数": {},
  "戻り値": { "int": "成功なら 0、失敗があれば 1" },
  "副作用": { "標準出力": "全件 OK の時に件数を表示する", "標準エラー": "失敗時に検査名を表示する" },
  "エラー": {},
  "補足": ["期待値はすべて手で計算して決めた値だけを使う"]
}
*/
int run_tests() {
    namespace jj = jp_json_escape;

    // 日本語はそのまま残る（UTF-8 の多バイト文字）
    expect_equal(jj::escape_json_string("あいう"), "あいう", "日本語: あいう はそのまま");
    expect_equal(jj::quote_json_string("あいう"), "\"あいう\"", "日本語: quote は前後に引用符");

    // 引用符と円記号（バックスラッシュ）
    expect_equal(jj::escape_json_string("a\"b"), "a\\\"b", "引用符: \" は \\\" になる");
    expect_equal(jj::escape_json_string("a\\b"), "a\\\\b", "円記号: \\ は \\\\ になる");
    expect_equal(jj::escape_json_string("\"\\"), "\\\"\\\\", "引用符と円記号が並ぶ場合");
    expect_equal(jj::quote_json_string("a\"\\"), "\"a\\\"\\\\\"", "quote で引用符と円記号を囲む");

    // 改行・復帰・タブ・バックスペース・改頁
    expect_equal(jj::escape_json_string("\n"), "\\n", "改行: LF は \\n");
    expect_equal(jj::escape_json_string("\r"), "\\r", "復帰: CR は \\r");
    expect_equal(jj::escape_json_string("\t"), "\\t", "タブ: HT は \\t");
    expect_equal(jj::escape_json_string("\b"), "\\b", "バックスペース: BS は \\b");
    expect_equal(jj::escape_json_string("\f"), "\\f", "改頁: FF は \\f");
    expect_equal(jj::escape_json_string("a\nb\tc"), "a\\nb\\tc", "改行とタブが混ざる文字列");

    // 0x00〜0x1F のその他の制御文字は \u00XX（小文字の 16 進 2 桁）
    expect_equal(jj::escape_json_string(std::string(1, '\x01')), "\\u0001", "制御文字: 0x01 は \\u0001");
    expect_equal(jj::escape_json_string(std::string(1, '\x00')), "\\u0000", "制御文字: 0x00 は \\u0000");
    expect_equal(jj::escape_json_string(std::string(1, '\x0b')), "\\u000b", "制御文字: 0x0B は小文字の \\u000b");
    expect_equal(jj::escape_json_string(std::string(1, '\x1b')), "\\u001b", "制御文字: 0x1B は \\u001b");
    expect_equal(jj::escape_json_string(std::string(1, '\x1f')), "\\u001f", "制御文字: 0x1F は \\u001f");

    // 0x7F はそのまま残す
    expect_equal(jj::escape_json_string(std::string(1, '\x7f')), std::string(1, '\x7f'), "DEL: 0x7F はそのまま");

    // 不正な UTF-8 は検査せず、バイトをそのまま残す
    expect_equal(jj::escape_json_string(std::string("\xff\xfe", 2)), std::string("\xff\xfe", 2),
                 "不正な UTF-8: 0xFF 0xFE はそのまま");

    // 混ざった文字列
    expect_equal(jj::escape_json_string("あ\n\"い\""), "あ\\n\\\"い\\\"", "日本語と改行と引用符が混ざる");

    // 範囲は string_view の長さまで（終端の NUL を読まない）
    const std::string buffer = "abc";
    expect_equal(jj::escape_json_string(std::string_view(buffer.data(), 2)), "ab",
                 "範囲: string_view の長さだけを読む");

    // 空文字
    expect_equal(jj::escape_json_string(""), "", "空文字: escape は空文字");
    expect_equal(jj::quote_json_string(""), "\"\"", "空文字: quote は 2 文字の引用符");

    if (g_failures != 0) {
        std::fprintf(stderr, "jp_json_escape_test: %d 件中 %d 件が失敗\n", g_checks, g_failures);
        return 1;
    }
    std::printf("jp_json_escape_test: %d 件すべて OK\n", g_checks);
    return 0;
}

}  // namespace

/*
{
  "責務": { "main": "テストを実行し、結果を終了コードで返す" },
  "処理": ["run_tests を呼ぶ"],
  "引数": {},
  "戻り値": { "int": "run_tests の結果（成功 0、失敗 1）" },
  "副作用": { "標準出力・標準エラー": "run_tests の表示を行う" }
}
*/
int main() {
    return run_tests();
}
