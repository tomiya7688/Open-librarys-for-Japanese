#!/usr/bin/env bash
# C++ ライブラリの所有権・メモリ安全性を検査する。
#
# 使い方:
#   tools/check_cpp_ownership.sh sanitize   # ASan・UBSan でテストを実行（解放漏れ・不正アクセスを検出）
#   tools/check_cpp_ownership.sh tidy       # clang-tidy で所有権・move 後の使用・解放を静的に検査
#
# 対象は Cpp/original/*/ のうち CMakeLists.txt があるライブラリです。
# 検出が1件でもあれば終了コードは 1 になります。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODE="${1:?sanitize か tidy を指定してください}"

# clang-tidy で有効にする検査。所有権・move 後の使用・解放・特殊メンバ関数に絞る。
TIDY_CHECKS='-*,bugprone-use-after-move,bugprone-dangling-handle,bugprone-double-free,cppcoreguidelines-owning-memory,cppcoreguidelines-no-malloc,cppcoreguidelines-special-member-functions,clang-analyzer-core.*,clang-analyzer-cplusplus.*,clang-analyzer-unix.Malloc'

status=0
for dir in "$ROOT"/Cpp/original/*/; do
  dir="${dir%/}"
  name="$(basename "$dir")"
  [ -f "$dir/CMakeLists.txt" ] || continue

  # 各ライブラリのテスト用オプション名（例: OLJ_BINARY_TREE_BUILD_TESTS）を CMakeLists.txt から読む。
  opt="$(grep -o 'option(OLJ_[A-Z0-9_]*_BUILD_TESTS' "$dir/CMakeLists.txt" | head -1 | sed 's/option(//')"
  build="$ROOT/build/ownership/$MODE/$name"

  case "$MODE" in
    sanitize)
      echo "== sanitize: $name"
      cmake -S "$dir" -B "$build" -D"$opt"=ON -DCMAKE_BUILD_TYPE=Debug \
        -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer -g" \
        -DCMAKE_EXE_LINKER_FLAGS="-fsanitize=address,undefined" >/dev/null
      cmake --build "$build" --parallel 2 >/dev/null
      if ! ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 \
           UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1 \
           ctest --test-dir "$build" --output-on-failure; then
        status=1
      fi
      ;;
    tidy)
      echo "== tidy: $name"
      mapfile -t files < <(find "$dir/include" "$dir/tests" \( -name '*.hpp' -o -name '*.cpp' \) | sort)
      if ! clang-tidy --quiet -checks="$TIDY_CHECKS" -warnings-as-errors='*' \
           "${files[@]}" -- -std=c++17 -I"$dir/include"; then
        status=1
      fi
      ;;
    *)
      echo "不明なモード: $MODE（sanitize か tidy）" >&2
      exit 2
      ;;
  esac
done

exit "$status"
