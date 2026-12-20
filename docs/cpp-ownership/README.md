# C++ の所有権チェック CI

## 要約

`Cpp/original/` の全ライブラリを、2 種類の検査で毎回確かめる仕組みです。ASan・UBSan・LSan でテストを実行して解放漏れや不正なメモリアクセスを見つけ、clang-tidy で所有権・move 後の使用・解放の誤りを静的に見つけます。どちらも `tools/check_cpp_ownership.sh` にまとめ、CI と手元で同じ結果になります。

## 状態

- 文書の状態: 実装済み（テストは実装時に確認済み）
- 最終確認日: 2026-12-19

## 目的

C++ は所有権（誰がメモリを解放するか）と move 後の状態を、人が目で追うと見落としやすい言語です。既存の CI は binary-tree のテストだけを見ていたため、他のライブラリの不具合を検出できませんでした。全ライブラリを同じ基準で検査し、規則として固定します。

## 検査の内容

| 検査 | 何を見つけるか | 実行方法 |
| --- | --- | --- |
| sanitize | 解放漏れ（LSan）、範囲外・解放後の読み書き（ASan）、未定義動作（UBSan） | テストを ASan・UBSan 付きでビルドして実行する |
| tidy | move 後の使用、ダングリング、二重解放、所有権の取り違え、特殊メンバ関数の書き忘れ | clang-tidy を所有権に絞った検査で実行する |

tidy で有効にする検査（`TIDY_CHECKS`）は次のとおりです。

- `bugprone-use-after-move`・`bugprone-dangling-handle`・`bugprone-double-free`
- `cppcoreguidelines-owning-memory`・`cppcoreguidelines-no-malloc`・`cppcoreguidelines-special-member-functions`
- `clang-analyzer-core.*`・`clang-analyzer-cplusplus.*`・`clang-analyzer-unix.Malloc`

## 仕組み

- `tools/check_cpp_ownership.sh sanitize` と `tools/check_cpp_ownership.sh tidy` が、`Cpp/original/*/` の `CMakeLists.txt` を持つ全ライブラリを検査します。
- CI は `.github/workflows/cpp-ownership.yml` の 2 つのジョブ（`sanitize`・`tidy`）で、このスクリプトを呼びます。
- 検出が 1 件でもあれば、終了コードは 1 になり CI は失敗します。
- 作業フォルダは `build/ownership/` で、`.gitignore` の対象です。

## 既知の不具合と対応

- `binary_tree`: 移動の後も移動元の要素数（`size_`）が 0 に戻らず、空の木と食い違っていました。ムーブ構築・ムーブ代入を明示的に定義して 0 にし、テストを追加しました。デストラクタも明示し、clang-tidy の指摘（特殊メンバ関数の書き忘れ）を解消しました。

## テスト方針

- 既存の各ライブラリのテストが、sanitize モードで通ることを確かめます。
- 故意に解放漏れや move 後の使用を書いたサンプル（`tools/cpp_ownership_samples/` の `leak.cpp` と `use_after_move.cpp`）で、検査が検出することを確かめます。`tools/check_cpp_ownership.sh selftest` が、LSan の失敗と clang-tidy の指摘を自動で確かめ、CI の `selftest` ジョブで毎回実行します。

## 判断記録

- 検査は既存コードを壊さない範囲で、所有権・解放に絞りました。書式や命名の検査は対象外です（別の規則で扱います）。
- clang-tidy のバージョンは CI の `ubuntu-latest` の標準パッケージに従います。
- `binary_tree` のテストで移動元の状態（`size()` が 0 であること）を確かめる行は、`bugprone-use-after-move` の指摘になります。これは移動後の状態を検証する意図的な使用なので、その 2 行に `NOLINTNEXTLINE` と理由を書いて抑止しています。
