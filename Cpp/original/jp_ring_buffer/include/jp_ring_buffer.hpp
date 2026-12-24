#pragma once

#include <cstddef>
#include <optional>
#include <stdexcept>
#include <utility>
#include <vector>

namespace jp_ring_buffer {

/*
{
  "責務": { "ring_buffer": "容量が固定の先入れ先出し（FIFO）の循環バッファを提供する" },
  "処理": [
    "構築時に std::vector<T> を容量の大きさで一度だけ確保する",
    "先頭の添字と要素数で格納範囲を管理し、末尾の位置は剰余ではなく加算と比較で求める",
    "満杯の push は値を変えずに false を返し、上書きしない",
    "空の pop は std::nullopt を返す"
  ],
  "引数": { "T": "格納する要素の型（コピーまたはムーブができること）" },
  "戻り値": {},
  "例外": { "std::invalid_argument": "容量が 0 のとき、構築時に投げる" },
  "副作用": { "動的確保": "構築時に一度だけ std::vector の領域を確保し、以降は再確保しない" },
  "補足": [
    "push と pop は例外を投げない（T のコピー・ムーブを除く）",
    "日本語の別名は 循環バッファ（名前空間スコープの別名テンプレート）"
  ]
}
*/
template <typename T>
class ring_buffer {
public:
    /*
    {
      "責務": { "ring_buffer": "指定した容量の空の循環バッファを作る" },
      "処理": [
        "容量の大きさの std::vector<T> を確保する",
        "容量が 0 なら std::invalid_argument を投げる"
      ],
      "引数": { "capacity": "格納できる要素の最大数（1 以上）" },
      "戻り値": {},
      "例外": { "std::invalid_argument": "capacity が 0 のとき" },
      "副作用": { "動的確保": "std::vector の領域を 1 回確保する" },
      "補足": ["explicit のため、暗黙の変換では作られない"]
    }
    */
    explicit ring_buffer(std::size_t capacity) : buf_(capacity), head_(0), count_(0) {
        if (capacity == 0) {
            throw std::invalid_argument("jp_ring_buffer: 容量は 1 以上である必要があります");
        }
    }

    /*
    {
      "責務": { "push": "満杯でなければ値を末尾へ追加する" },
      "処理": [
        "要素数が容量と等しければ、値を変えずに false を返す",
        "末尾の位置（先頭 + 要素数、容量を超えたら容量を引く）へ値をコピーする",
        "要素数を 1 増やし、true を返す"
      ],
      "引数": { "value": "末尾へ追加する値（参照の先は変更しない）" },
      "戻り値": { "result": "追加できたら true、満杯で追加できなければ false" },
      "例外": {},
      "副作用": { "格納": "満杯でないとき、内部の要素を 1 つ書き換える" },
      "補足": ["T のコピー代入だけを使い、例外は投げない（T のコピーを除く）"]
    }
    */
    [[nodiscard]] bool push(const T& value) {
        if (full()) {
            return false;
        }
        // 末尾の位置は先頭から要素数だけ進めた位置で、容量を超えたら先頭側へ折り返す
        std::size_t tail = head_ + count_;
        if (tail >= buf_.size()) {
            tail -= buf_.size();
        }
        buf_[tail] = value;
        ++count_;
        return true;
    }

    /*
    {
      "責務": { "pop": "先頭の要素を取り出して取り除く" },
      "処理": [
        "要素数が 0 なら std::nullopt を返す",
        "先頭の要素をムーブして std::optional に入れる",
        "先頭の添字を 1 つ進め（容量で折り返す）、要素数を 1 減らす"
      ],
      "引数": {},
      "戻り値": { "value": "取り出した先頭の要素。空なら std::nullopt" },
      "例外": {},
      "副作用": { "取り除き": "要素が 1 つあれば先頭を取り除き、先頭の添字と要素数を更新する" },
      "補足": ["取り除いた位置の値は移動後の状態になり、以後は読まない"]
    }
    */
    [[nodiscard]] std::optional<T> pop() {
        if (empty()) {
            return std::nullopt;
        }
        std::optional<T> out(std::move(buf_[head_]));
        ++head_;
        if (head_ == buf_.size()) {
            head_ = 0;
        }
        --count_;
        return out;
    }

    /*
    {
      "責務": { "size": "今入っている要素の数を返す" },
      "処理": ["要素数をそのまま返す"],
      "引数": {},
      "戻り値": { "count": "格納されている要素数（0 から容量まで）" },
      "例外": {},
      "副作用": {},
      "補足": []
    }
    */
    [[nodiscard]] std::size_t size() const noexcept {
        return count_;
    }

    /*
    {
      "責務": { "capacity": "格納できる要素の最大数を返す" },
      "処理": ["確保済みの領域の大きさを返す"],
      "引数": {},
      "戻り値": { "capacity": "構築時に指定した容量" },
      "例外": {},
      "副作用": {},
      "補足": []
    }
    */
    [[nodiscard]] std::size_t capacity() const noexcept {
        return buf_.size();
    }

    /*
    {
      "責務": { "full": "要素数が容量と等しいかを調べる" },
      "処理": ["要素数と容量を比べる"],
      "引数": {},
      "戻り値": { "result": "満杯なら true、そうでなければ false" },
      "例外": {},
      "副作用": {},
      "補足": []
    }
    */
    [[nodiscard]] bool full() const noexcept {
        return count_ == buf_.size();
    }

    /*
    {
      "責務": { "empty": "要素が 1 つもないかを調べる" },
      "処理": ["要素数が 0 かを調べる"],
      "引数": {},
      "戻り値": { "result": "空なら true、そうでなければ false" },
      "例外": {},
      "副作用": {},
      "補足": []
    }
    */
    [[nodiscard]] bool empty() const noexcept {
        return count_ == 0;
    }

private:
    // 要素を格納する領域。構築時に一度だけ確保する
    std::vector<T> buf_;
    // 先頭の要素の添字
    std::size_t head_;
    // 格納されている要素の数
    std::size_t count_;
};

}  // namespace jp_ring_buffer

/*
{
  "責務": { "循環バッファ": "日本語の別名。ring_buffer<T> と同じ型を指す" },
  "処理": ["別名テンプレートとして jp_ring_buffer::ring_buffer<T> を宣言する"],
  "引数": { "T": "格納する要素の型" },
  "戻り値": {},
  "例外": {},
  "副作用": {},
  "補足": ["クラスの別名のみで、メンバの別名は作らない"]
}
*/
namespace jp_ring_buffer {
template <typename T>
using 循環バッファ = ring_buffer<T>;
}  // namespace jp_ring_buffer
