# jp_cuckoo_filter（C++17）

## 要約

削除ができる近似所属判定（Cuckoo フィルタ）のヘッダライブラリです。偽陽性はあり、偽陰性はありません。

## 状態

- 文書の状態: 作成中（設計の段階。実装は未着手）
- 最終確認日: 2026-12-23

## 目的

Bloom フィルタと違い、要素の削除ができる所属判定を、少ない記憶量で行います。

## 公開する関数

| 関数 | 戻り値 | 役割 |
|---|---|---|
| `cuckoo_filter(capacity, fingerprint_bits=8, seed=0)` | class | 容量と指紋の長さを指定して作る |
| `cuckoo_filter::insert(key)` | bool | 追加する。満杯の時は false |
| `cuckoo_filter::contains(key)` | bool | 含まれるかを判定する（偽陽性あり） |
| `cuckoo_filter::erase(key)` | bool | 削除する。見つかれば true |

## 出典と方針

- 出典: Fan, Andersen, Kaminsky & Mitzenmacher, "Cuckoo Filter: Practically Better Than Bloom" (2014)
- 方針: 出典の手法の説明だけから式と手順を自前で実装します。既存の実装のコードは読みません。ライセンスの確認が要るデータは使いません。

## 規則

- capacity は 1 以上、fingerprint_bits は 1〜16 です。範囲外は std::invalid_argument です。
- 最大の押し出し回数に達したら insert は false を返し、既存の要素は失いません。
- ハッシュは 64 ビットの自前の混合関数を使い、seed で決まります。
- 所有権は標準コンテナだけを使います。

## テスト方針

- 追加した要素が必ず contains で真になること（偽陰性がないこと）。
- 削除後に contains が偽になること。
- 偽陽性率が設計の目安の範囲に入ること（固定 seed）。
- ASan・UBSan と clang-tidy の検査を通すこと。

## 実装での判断

- （実装後に記入します）
