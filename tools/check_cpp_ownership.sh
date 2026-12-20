#!/usr/bin/env bash
# C++ ライブラリの所有権・メモリ安全性を検査する。
#
# 使い方:
#   tools/check_cpp_ownership.sh sanitize   # ASan・UBSan でテストを実行（解放漏れ・不正アクセスを検出）
#   tools/check_cpp_ownership.sh tidy       # clang-tidy で所有権・move 後の使用・解放を静的に検査
#   tools/check_cpp_ownership.sh selftest   # 故意に不具合を含むサンプルで、検査が実際に検出することを確かめる
#
# 対象は Cpp/original/*/ のうち CMakeLists.txt があるライブラリです。
# 検出が1件でもあれば終了コードは 1 になります。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODE="${1:?sanitize か tidy を指定してください}"

# clang-tidy で有効にする検査。所有権・move 後の使用・解放・特殊メンバ関数に絞る。
TIDY_CHECKS='-*,bugprone-use-after-move,bugprone-dangling-handle,bugprone-double-free,cppcoreguidelines-owning-memory,cppcoreguidelines-no-malloc,cppcoreguidelines-special-member-functions,clang-analyzer-core.*,clang-analyzer-cplusplus.*,clang-analyzer-unix.Malloc'

# {
#   "責務": {"selftest_run": "故意に不具合を含むサンプルで、sanitize（解放漏れ）と tidy（move 後の使用）の検査が検出することを確かめる"},
#   "処理": ["leak.cpp を ASan 付きでビルドして実行し、LSan の失敗を確かめる", "use_after_move.cpp を clang-tidy で検査し、bugprone-use-after-move の指摘を確かめる", "両方が検出できた時だけ成功にする"],
#   "引数": {"なし": "サンプルの場所は ROOT から決める"},
#   "戻り値": {"終了コード": "検出できた場合は 0、検出できなかった場合や準備に失敗した場合は 1"},
#   "副作用": {"build/ownership/selftest/": "サンプルのビルド結果を置く"},
#   "エラー": {"検出できない": "実行は成功したのに LSan や clang-tidy の指摘が無い場合は 1"},
#   "補足": ["ビルドに失敗した場合は set -e によりスクリプトが止まる"]
# }
selftest_run() {
  local samples="$ROOT/tools/cpp_ownership_samples"
  local build="$ROOT/build/ownership/selftest"
  local ok=0 run_rc=0 tidy_rc=0 run_out tidy_out

  mkdir -p "$build"

  # sanitize 相当: 解放漏れのあるプログラムが LSan の失敗で終了することを確かめる。
  echo "== selftest: sanitize（解放漏れの検出）"
  g++ -std=c++17 -fsanitize=address -g "$samples/leak.cpp" -o "$build/leak"
  run_out="$(ASAN_OPTIONS=detect_leaks=1 "$build/leak" 2>&1)" || run_rc=$?
  if [ "$run_rc" -eq 0 ] || ! grep -q 'LeakSanitizer' <<<"$run_out"; then
    echo "検出できませんでした: leak.cpp の解放漏れ（LSan）" >&2
    ok=1
  fi

  # tidy 相当: move 後の使用に clang-tidy が指摘を出すことを確かめる。
  echo "== selftest: tidy（move 後の使用の検出）"
  tidy_out="$(clang-tidy --quiet -checks='-*,bugprone-use-after-move' -warnings-as-errors='*' \
    "$samples/use_after_move.cpp" -- -std=c++17 2>&1)" || tidy_rc=$?
  if [ "$tidy_rc" -eq 0 ] || ! grep -q 'bugprone-use-after-move' <<<"$tidy_out"; then
    echo "検出できませんでした: use_after_move.cpp の move 後の使用（clang-tidy）" >&2
    ok=1
  fi

  if [ "$ok" -eq 0 ]; then
    echo "自己テスト OK"
  fi
  return "$ok"
}

# selftest はライブラリを対象にしないため、ライブラリの走査より前に処理して終了する。
if [ "$MODE" = "selftest" ]; then
  selftest_run
  exit $?
fi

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
      echo "不明なモード: $MODE（sanitize・tidy・selftest のいずれか）" >&2
      exit 2
      ;;
  esac
done

exit "$status"
