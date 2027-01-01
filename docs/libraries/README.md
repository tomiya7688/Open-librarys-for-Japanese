# 日本語ライブラリ（並行開発の4件）

## 目的

日本語向けの小さなライブラリを、同時に4件開発します。

## 要約

このリポジトリで、同時に開発する日本語向けのライブラリ 4 件の設計書の親ページです。Python 3 件（`Python/original/`）と C++ 1 件（`Cpp/original/`）を、それぞれ独立に進めます。各ライブラリは、README の方針に従い Issue に紐づけてから実装します。

## 対象の4件

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `japanese_text` | Python | 全角・半角の変換、ひらがな・カタカナの変換 | [japanese-text.md](japanese-text.md) |
| `wareki` | Python | 西暦と和暦（元号）の相互変換 | [wareki.md](wareki.md) |
| `utf8_text` | C++ | UTF-8 の文字数の数え方、全角・半角の表示幅 | [utf8-text.md](utf8-text.md) |
| `kanji_numeral` | Python | 算用数字と漢数字の相互変換 | [kanji-numeral.md](kanji-numeral.md) |

## 共通の方針

- 外部のライブラリに依存せず、標準ライブラリ（Python）または標準の C++ だけで作ります。
- 公開する関数名と型は英語を正とし、日本語名の別名を `日本語` 形式で用意します（既存の `tools/日本語/` と同じ方式）。
- 関数・クラスには日本語の JSON 風コメントを付けます（規則は `.claude/cloud-rules/COMMENT_RULES.md`）。
- 各ライブラリには単体テストを付けます。
- 作業は Issue ごとに分け、1 件ずつ PR でマージします。

## 状態

- 文書の状態: 実装済み（4件すべて main に反映）
- 最終確認日: 2026-12-18

## 次の4件（並行開発の2回目）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `jp_phone` | Python | 日本の電話番号の検査と整形 | [jp-phone.md](jp-phone.md) |
| `jp_postal` | Python | 郵便番号（7桁）の検査と表記の統一 | [jp-postal.md](jp-postal.md) |
| `kana_romaji` | Python | ひらがな・カタカナのヘボン式ローマ字変換 | [kana-romaji.md](kana-romaji.md) |
| `char_class` | C++ | 文字（コードポイント）の種類の判定 | [char-class.md](char-class.md) |

2回目の4件は実装済みです（ブランチ `library-batch-2`）。Issue は #59〜#62 に紐づけています。

## 次の4件（並行開発の3回目）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `jp_holiday` | Python | 国民の祝日の判定（振替・国民の休日を含む） | [jp-holiday.md](jp-holiday.md) |
| `corp_number` | Python | 法人番号（13桁）の検査数字の検証 | [corp-number.md](corp-number.md) |
| `yen_format` | Python | 金額の円表記（3桁区切り）と解析 | [yen-format.md](yen-format.md) |
| `width_convert` | C++ | 全角・半角の英数字・記号・空白の変換 | [width-convert.md](width-convert.md) |

3回目の4件は設計書の段階です（実装は未着手）。Issue を起票してから実装します。

## 次の4件（並行開発の4回目）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `kanji_eto` | Python | 西暦から干支（十干・十二支）を求める | [kanji-eto.md](kanji-eto.md) |
| `jp_age` | Python | 満年齢・数え年・年齢区分の計算 | [jp-age.md](jp-age.md) |
| `jp_business_day` | Python | 営業日の判定と加算・計数（`jp_holiday` を使う） | [jp-business-day.md](jp-business-day.md) |
| `kana_width` | C++ | 半角カタカナと全角カタカナの相互変換 | [kana-width.md](kana-width.md) |

4回目の4件は設計書の段階です（実装は未着手）。Issue を起票してから実装します。

## 5回目の4件（並行開発）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `yomi_sort_key` | Python | 読みの順で並べるためのキーを作る | [yomi-sort-key.md](yomi-sort-key.md) |
| `jp_tax` | Python | 消費税の税込・税抜の計算と端数処理 | [jp-tax.md](jp-tax.md) |
| `jp_csv_encoding` | Python | 日本語 CSV の文字コード（UTF-8・BOM・CP932）の判定と読み込み | [jp-csv-encoding.md](jp-csv-encoding.md) |
| `jp_line_break` | C++ | 日本語の禁則処理（行頭・行末禁止の文字）の判定 | [jp-line-break.md](jp-line-break.md) |

5回目の4件は実装済みです（それぞれの設計書の状態を参照）。PR で Issue #74〜#77 に紐づけ、マージ後に閉じます。

## 6回目の4件（並行開発）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `jp_prefecture` | Python | 都道府県のコード・名称・地方区分 | [jp-prefecture.md](jp-prefecture.md) |
| `jp_fiscal_year` | Python | 会計年度（4月始まり）と四半期 | [jp-fiscal-year.md](jp-fiscal-year.md) |
| `jp_mora` | Python | 仮名の拍（モーラ）への分割と拍数 | [jp-mora.md](jp-mora.md) |
| `jp_text_wrap` | C++ | 表示幅による折り返し位置の計算 | [jp-text-wrap.md](jp-text-wrap.md) |

6回目の4件は実装済みです（それぞれの設計書の状態を参照）。PR で Issue #79〜#82 に紐づけ、マージ後に閉じます。`jp_text_wrap` は行頭禁止の規則に既知の制約があります（設計書を参照）。

## 7回目の4件（並行開発）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `jp_school_year` | Python | 生年月日から学年（4月始まり）と学校区分 | [jp-school-year.md](jp-school-year.md) |
| `jp_ruby` | Python | 振り仮名（ruby タグ）の HTML を作る（エスケープ付き） | [jp-ruby.md](jp-ruby.md) |
| `jp_constellation` | Python | 誕生日から星座を求める | [jp-constellation.md](jp-constellation.md) |
| `jp_manuscript` | C++ | 字数から原稿用紙の枚数・行数を求める | [jp-manuscript.md](jp-manuscript.md) |

7回目の4件は実装済みです（テストは各ライブラリで通過）。

## 8回目の4件（並行開発）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `jp_bank_code` | Python | 金融機関コード（4 桁）と支店コード（3 桁）の形式検査と整形 | [jp-bank-code.md](jp-bank-code.md) |
| `jp_isbn` | Python | ISBN の検査、ISBN-10 と ISBN-13 の相互変換、日本の ISBN の判定 | [jp-isbn.md](jp-isbn.md) |
| `jp_numeral_reading` | Python | 整数を日本語の読み（ひらがな）に変える | [jp-numeral-reading.md](jp-numeral-reading.md) |
| `kana_gojuon` | C++ | ひらがな・カタカナの五十音の行と段を判定する | [kana-gojuon.md](kana-gojuon.md) |

8回目の4件は実装済みです（テストは各ライブラリで通過）。

## 9回目の4件（並行開発）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `jp_furigana` | Python | フリガナの検査、ひらがなとカタカナの相互変換 | [jp-furigana.md](jp-furigana.md) |
| `jp_time_ja` | Python | 日本語の時刻表記（午前・午後）と 24 時間制の相互変換 | [jp-time-ja.md](jp-time-ja.md) |
| `jp_weekday` | Python | 日付から日本語の曜日を求め、週末かどうかを判定する | [jp-weekday.md](jp-weekday.md) |
| `char_ngram` | C++ | 文字単位の n-gram を取り出す | [char-ngram.md](char-ngram.md) |

9回目の4件は実装済みです（テストは各ライブラリで通過）。

## 10回目の4件（並行開発）

| ライブラリ | 言語 | 何をするか | 設計書 |
| --- | --- | --- | --- |
| `jp_daiji` | Python | 金額を大字（壱・弐・参）の漢数字にする | [jp-daiji.md](jp-daiji.md) |
| `jp_month_name` | Python | 和風の月名（睦月〜師走）と季節を求める | [jp-month-name.md](jp-month-name.md) |
| `jp_sentence_split` | Python | 日本語の文章を、句点・感嘆符・疑問符で文に分ける（かぎ括弧の中は分けない） | [jp-sentence-split.md](jp-sentence-split.md) |
| `utf8_validate` | C++ | バイト列が正しい UTF-8 かを検査し、不正な位置を返す | [utf8-validate.md](utf8-validate.md) |

10回目の4件は実装済みです（テスト通過）。

## 11回目の4件（並行開発）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_email` | Python | [jp-email.md](jp-email.md) |
| `jp_moon_phase` | Python | [jp-moon-phase.md](jp-moon-phase.md) |
| `jp_address_normalize` | Python | [jp-address-normalize.md](jp-address-normalize.md) |
| `jp_truncate` | C++17 | [jp-truncate.md](jp-truncate.md) |

11回目の4件は実装済みです（テスト通過）。

## 12回目の4件（並行開発）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_slug` | Python | [jp-slug.md](jp-slug.md) |
| `jp_char_count` | Python | [jp-char-count.md](jp-char-count.md) |
| `jp_ruby_strip` | Python | [jp-ruby-strip.md](jp-ruby-strip.md) |
| `jp_bracket_check` | C++17 | [jp-bracket-check.md](jp-bracket-check.md) |

12回目の4件は実装済みです（テスト通過）。

## 13回目の4件（並行開発）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_seasonal_greeting` | Python | [jp-seasonal-greeting.md](jp-seasonal-greeting.md) |
| `jp_counter` | Python | [jp-counter.md](jp-counter.md) |
| `jp_honorific` | Python | [jp-honorific.md](jp-honorific.md) |
| `jp_json_escape` | C++17 | [jp-json-escape.md](jp-json-escape.md) |

13回目の4件は実装済みです（テスト通過）。

## 14回目の4件（研究手法寄り・並行開発）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_solar_terms` | Python | [jp-solar-terms.md](jp-solar-terms.md) |
| `jp_readability` | Python | [jp-readability.md](jp-readability.md) |
| `jp_mojibake` | Python | [jp-mojibake.md](jp-mojibake.md) |
| `jp_eaw_width` | C++17 | [jp-eaw-width.md](jp-eaw-width.md) |

14回目の4件は実装済みです（テスト通過）。

## 15回目の4件（研究手法寄り・並行開発）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_kuten` | Python | [jp-kuten.md](jp-kuten.md) |
| `jp_text_entropy` | Python | [jp-text-entropy.md](jp-text-entropy.md) |
| `jp_char_similarity` | Python | [jp-char-similarity.md](jp-char-similarity.md) |
| `jp_edit_distance` | C++17 | [jp-edit-distance.md](jp-edit-distance.md) |

15回目の4件は実装済みです（テスト通過）。

## 16回目の4件（研究手法寄り・並行開発）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_bm25` | Python | [jp-bm25.md](jp-bm25.md) |
| `jp_lexical_diversity` | Python | [jp-lexical-diversity.md](jp-lexical-diversity.md) |
| `jp_zipf_fit` | Python | [jp-zipf-fit.md](jp-zipf-fit.md) |
| `jp_grapheme_count` | C++17 | [jp-grapheme-count.md](jp-grapheme-count.md) |

16回目の4件は実装済みです（テスト通過）。

## 20回目の8件（研究手法寄り・並行開発の目安8件）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_jaro_winkler` | Python | [jp-jaro-winkler.md](jp-jaro-winkler.md) |
| `jp_rake` | Python | [jp-rake.md](jp-rake.md) |
| `jp_dbscan` | Python | [jp-dbscan.md](jp-dbscan.md) |
| `jp_perplexity` | Python | [jp-perplexity.md](jp-perplexity.md) |
| `jp_aho_corasick` | C++17 | [jp-aho-corasick.md](jp-aho-corasick.md) |
| `jp_tdigest` | C++17 | [jp-tdigest.md](jp-tdigest.md) |
| `jp_cuckoo_filter` | C++17 | [jp-cuckoo-filter.md](jp-cuckoo-filter.md) |
| `jp_skip_list` | C++17 | [jp-skip-list.md](jp-skip-list.md) |

20回目の8件は実装済みです（テスト通過）。
## 19回目の8件（研究手法寄り・並行開発の目安8件）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_collocation` | Python | [jp-collocation.md](jp-collocation.md) |
| `jp_compression_ratio` | Python | [jp-compression-ratio.md](jp-compression-ratio.md) |
| `jp_markov_chain` | Python | [jp-markov-chain.md](jp-markov-chain.md) |
| `jp_bpe` | Python | [jp-bpe.md](jp-bpe.md) |
| `jp_huffman` | C++17 | [jp-huffman.md](jp-huffman.md) |
| `jp_lz77` | C++17 | [jp-lz77.md](jp-lz77.md) |
| `jp_lcs` | C++17 | [jp-lcs.md](jp-lcs.md) |
| `jp_shift_and` | C++17 | [jp-shift-and.md](jp-shift-and.md) |

19回目の8件は実装済みです（テスト通過）。
## 18回目の8件（研究手法寄り・並行開発の目安8件）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_entropy_rate` | Python | [jp-entropy-rate.md](jp-entropy-rate.md) |
| `jp_naive_bayes` | Python | [jp-naive-bayes.md](jp-naive-bayes.md) |
| `jp_kmeans` | Python | [jp-kmeans.md](jp-kmeans.md) |
| `jp_heaps_fit` | Python | [jp-heaps-fit.md](jp-heaps-fit.md) |
| `jp_count_min_sketch` | C++17 | [jp-count-min-sketch.md](jp-count-min-sketch.md) |
| `jp_suffix_array` | C++17 | [jp-suffix-array.md](jp-suffix-array.md) |
| `jp_reservoir_sample` | C++17 | [jp-reservoir-sample.md](jp-reservoir-sample.md) |
| `jp_rabin_karp` | C++17 | [jp-rabin-karp.md](jp-rabin-karp.md) |

18回目の8件は実装済みです（テスト通過）。
## 17回目の8件（研究手法寄り・並行開発の目安8件）

| ライブラリ | 言語 | 設計書 |
| --- | --- | --- |
| `jp_simhash` | Python | [jp-simhash.md](jp-simhash.md) |
| `jp_minhash` | Python | [jp-minhash.md](jp-minhash.md) |
| `jp_textrank` | Python | [jp-textrank.md](jp-textrank.md) |
| `jp_tfidf` | Python | [jp-tfidf.md](jp-tfidf.md) |
| `jp_char_lm` | Python | [jp-char-lm.md](jp-char-lm.md) |
| `jp_space_saving` | C++17 | [jp-space-saving.md](jp-space-saving.md) |
| `jp_bloom_filter` | C++17 | [jp-bloom-filter.md](jp-bloom-filter.md) |
| `jp_hyperloglog` | C++17 | [jp-hyperloglog.md](jp-hyperloglog.md) |

17回目の8件は実装済みです（テスト通過）。

## 21回目の8件（研究手法寄り・並行開発の目安8件）

21回目の8件は実装済みです（テスト通過）。

| ライブラリ | 言語 | 役割 | 設計書 |
| --- | --- | --- | --- |
| `jp_pagerank` | Python | PageRank による重要度の順位付け | [jp-pagerank.md](jp-pagerank.md) |
| `jp_lof` | Python | 局所外れ値因子（LOF）による外れ値の検出 | [jp-lof.md](jp-lof.md) |
| `jp_otsu` | Python | Otsu の方法による閾値と二群への分割 | [jp-otsu.md](jp-otsu.md) |
| `jp_knn` | Python | k 近傍法による分類 | [jp-knn.md](jp-knn.md) |
| `jp_bwt` | C++17 | Burrows-Wheeler 変換と逆変換 | [jp-bwt.md](jp-bwt.md) |
| `jp_mtf` | C++17 | move-to-front 符号化と復号 | [jp-mtf.md](jp-mtf.md) |
| `jp_kasai_lcp` | C++17 | 接尾辞配列からの LCP 配列の計算 | [jp-kasai-lcp.md](jp-kasai-lcp.md) |
| `jp_union_find` | C++17 | Union-Find（素集合データ構造） | [jp-union-find.md](jp-union-find.md) |
## 22回目の8件（研究手法寄り・並行開発の目安8件）

22回目の8件は実装済みです（テスト通過）。

| ライブラリ | 言語 | 役割 | 設計書 |
| --- | --- | --- | --- |
| `jp_viterbi` | Python | Viterbi による最尤状態系列 | [jp-viterbi.md](jp-viterbi.md) |
| `jp_dtw` | Python | 動的時間伸縮（DTW）による距離 | [jp-dtw.md](jp-dtw.md) |
| `jp_kneser_ney` | Python | Kneser-Ney 平滑化の n-gram モデル | [jp-kneser-ney.md](jp-kneser-ney.md) |
| `jp_isolation_forest` | Python | 孤立化森による外れ値スコア | [jp-isolation-forest.md](jp-isolation-forest.md) |
| `jp_fenwick` | C++17 | Fenwick 木による加算と区間和 | [jp-fenwick.md](jp-fenwick.md) |
| `jp_sparse_table` | C++17 | Sparse table による区間最小値 | [jp-sparse-table.md](jp-sparse-table.md) |
| `jp_bit_rank` | C++17 | ビット列の rank と select | [jp-bit-rank.md](jp-bit-rank.md) |
| `jp_lz78` | C++17 | LZ78 の辞書符号化と復号 | [jp-lz78.md](jp-lz78.md) |

## 26回目の8件（研究手法寄り・並行開発の目安8件）

26回目の8件は実装済みです（テスト通過）。

| ライブラリ | 言語 | 役割 | 設計書 |
| --- | --- | --- | --- |
| `jp_average_precision` | Python | 平均適合率（AP） | [jp-average-precision.md](jp-average-precision.md) |
| `jp_hits` | Python | HITS（Hub と Authority） | [jp-hits.md](jp-hits.md) |
| `jp_kendall_w` | Python | ケンドールの W（順位の一致度） | [jp-kendall-w.md](jp-kendall-w.md) |
| `jp_pearson_chi2` | Python | カイ二乗独立性検定 | [jp-pearson-chi2.md](jp-pearson-chi2.md) |
| `jp_sanitize_text` | Python | HTML の危険要素の除去 | [jp-sanitize-text.md](jp-sanitize-text.md) |
| `jp_crc8` | C++17 | CRC-8（ATM 方式） | [jp-crc8.md](jp-crc8.md) |
| `jp_adler32` | C++17 | Adler-32 チェックサム | [jp-adler32.md](jp-adler32.md) |
| `jp_elias_gamma` | C++17 | Elias γ 符号 | [jp-elias-gamma.md](jp-elias-gamma.md) |
## 24回目の8件（研究手法寄り・並行開発の目安8件）

24回目の8件は実装済みです（テスト通過）。

| ライブラリ | 言語 | 役割 | 設計書 |
| --- | --- | --- | --- |
| `jp_cohen_kappa` | Python | コーエンのカッパ（一致度） | [jp-cohen-kappa.md](jp-cohen-kappa.md) |
| `jp_bleu` | Python | BLEU（機械翻訳の評価） | [jp-bleu.md](jp-bleu.md) |
| `jp_roc_auc` | Python | ROC 曲線下面積（AUC） | [jp-roc-auc.md](jp-roc-auc.md) |
| `jp_f_measure` | Python | 適合率・再現率・F 値 | [jp-f-measure.md](jp-f-measure.md) |
| `jp_fnv1a` | C++17 | FNV-1a ハッシュ | [jp-fnv1a.md](jp-fnv1a.md) |
| `jp_rle` | C++17 | ランレングス符号化 | [jp-rle.md](jp-rle.md) |
| `jp_radix_sort` | C++17 | 基数ソート（uint32_t） | [jp-radix-sort.md](jp-radix-sort.md) |
| `jp_bitpack` | C++17 | 固定幅ビットパッキング | [jp-bitpack.md](jp-bitpack.md) |
## 23回目の8件（研究手法寄り・並行開発の目安8件）

23回目の8件は実装済みです（テスト通過）。

| ライブラリ | 言語 | 役割 | 設計書 |
| --- | --- | --- | --- |
| `jp_rank_correlation` | Python | スピアマンの順位相関・ケンドールの τ-b | [jp-rank-correlation.md](jp-rank-correlation.md) |
| `jp_mann_whitney` | Python | マン・ホイットニーの U 検定（正規近似） | [jp-mann-whitney.md](jp-mann-whitney.md) |
| `jp_bootstrap_ci` | Python | ブートストラップ法の信頼区間 | [jp-bootstrap-ci.md](jp-bootstrap-ci.md) |
| `jp_ppmi` | Python | 正の相互情報量（PPMI） | [jp-ppmi.md](jp-ppmi.md) |
| `jp_crc32` | C++17 | CRC-32 の検査値 | [jp-crc32.md](jp-crc32.md) |
| `jp_vbyte` | C++17 | 可変長バイト（VByte）の符号化 | [jp-vbyte.md](jp-vbyte.md) |
| `jp_pcg32` | C++17 | PCG-XSH-RR の乱数生成器 | [jp-pcg32.md](jp-pcg32.md) |
| `jp_interval_tree` | C++17 | 静的な区間木（点・重なりの問い合わせ） | [jp-interval-tree.md](jp-interval-tree.md) |

## 27回目の8件（研究手法寄り・並行開発の目安8件）

27回目の8件は実装済みです（テスト通過）。

| ライブラリ | 言語 | 役割 | 設計書 |
| --- | --- | --- | --- |
| `jp_wilcoxon_signed` | Python | ウィルコクソン符号順位検定 | [jp-wilcoxon-signed.md](jp-wilcoxon-signed.md) |
| `jp_ks_test` | Python | コルモゴロフ・スミルノフ検定 | [jp-ks-test.md](jp-ks-test.md) |
| `jp_fisher_exact` | Python | フィッシャーの正確検定 | [jp-fisher-exact.md](jp-fisher-exact.md) |
| `jp_bayes_ab` | Python | ベイズA_B比較 | [jp-bayes-ab.md](jp-bayes-ab.md) |
| `jp_xxhash32` | C++17 | xxHash32 | [jp-xxhash32.md](jp-xxhash32.md) |
| `jp_zigzag_varint` | C++17 | ZigZag と LEB128 の可変長整数 | [jp-zigzag-varint.md](jp-zigzag-varint.md) |
| `jp_ring_buffer` | C++17 | 固定容量の循環バッファ | [jp-ring-buffer.md](jp-ring-buffer.md) |
| `jp_lzw` | C++17 | LZW 可逆圧縮 | [jp-lzw.md](jp-lzw.md) |
