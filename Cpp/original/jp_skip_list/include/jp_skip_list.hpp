#ifndef OLJ_JP_SKIP_LIST_HPP
#define OLJ_JP_SKIP_LIST_HPP

#include <array>
#include <cstddef>
#include <cstdint>
#include <memory>
#include <optional>
#include <utility>
#include <vector>

namespace jp_skip_list {

/*
{
  "責務": { "skip_list": "順序付きの辞書を、確率的な多段の連結リストで管理する（Pugh 1990）" },
  "フィールド": {
    "head_": "全段に共通する先頭の番兵ノード。skip_list が所有する",
    "level_": "現在使っている段の数（1以上 kMaxLevel 以下）",
    "size_": "格納している要素の数",
    "state_": "乱数の内部状態。seed から決まり、同じ seed なら同じ列になる"
  },
  "処理": [
    "番兵ノードを kMaxLevel 段で作る",
    "挿入・検索・削除では各段で直前のノードを探す（上の段から下の段へ反復で降りる）",
    "新しいノードの段数は確率 1/2 の反復で決める",
    "破棄時は level 0 の鎖を先頭から1つずつ外して解放する（再帰を使わない）"
  ],
  "補足": [
    "K は operator< で比較できる型。V は既定構築と代入ができる型",
    "所有は std::unique_ptr で行う。level 0 の次ノードは直前のノードが所有し、上の段の連結は生ポインタの観測のみ",
    "コピーと移動は禁止する（番兵の所有関係を保つため）"
  ]
}
*/
template <typename K, typename V>
class skip_list {
public:
    /* 段の数の上限。 */
    static constexpr std::size_t kMaxLevel = 32;

private:
    /*
    {
      "責務": { "Node": "1つの要素（または番兵）と、各段の次のノードへの連結を保持する" },
      "フィールド": {
        "key": "要素のキー。番兵では空（比較しない）",
        "value": "要素の値。番兵では既定値",
        "forward": "各段の次のノードを指す観測用の生ポインタ。長さは段の数",
        "next": "level 0 の次のノードを所有する。forward[0] と同じノードを指す"
      },
      "処理": ["段の数ぶんの forward 配列を作る"],
      "補足": ["番兵は kMaxLevel 段、通常のノードは決めた段数を持つ"]
    }
    */
    struct Node {
        std::optional<K> key;
        V value;
        std::vector<Node*> forward;
        std::unique_ptr<Node> next;

        /*
        {
          "責務": { "Node": "番兵ノードを作る" },
          "処理": ["キーを空にし、値を既定構築し、height 段の forward を nullptr で作る"],
          "引数": { "height": "持つ段の数" },
          "戻り値": {},
          "補足": ["K を既定構築しないため、キーは std::optional で持つ"]
        }
        */
        explicit Node(std::size_t height)
            : key(), value(), forward(height, nullptr), next() {}

        /*
        {
          "責務": { "Node": "キーと値を持つ通常のノードを作る" },
          "処理": ["キーと値を移し、height 段の forward を nullptr で作る"],
          "引数": {
            "k": "キー（移される）",
            "v": "値（移される）",
            "height": "持つ段の数"
          },
          "戻り値": {},
          "補足": ["例外は値の移動から出る場合だけ。呼び出し側はリンクを変える前に作る"]
        }
        */
        Node(K k, V v, std::size_t height)
            : key(std::move(k)), value(std::move(v)), forward(height, nullptr), next() {}
    };

public:
    /*
    {
      "責務": { "skip_list": "空の辞書を作る" },
      "処理": ["番兵ノードを作る", "段数を1、要素数を0にする", "seed から乱数の状態を決める"],
      "引数": { "seed": "乱数の初期値。同じ値なら同じ段の決まり方になる（既定値 0）" },
      "戻り値": {},
      "副作用": { "head_": "番兵ノードを確保する" },
      "エラー": { "std::bad_alloc": "番兵の確保に失敗した場合（この場合は何も残らない）" },
      "補足": ["explicit。既定引数により skip_list<K, V> s; と書ける"]
    }
    */
    explicit skip_list(std::uint64_t seed = 0)
        : head_(std::make_unique<Node>(kMaxLevel)), level_(1), size_(0), state_(seed) {}

    /*
    {
      "責務": { "~skip_list": "全ての要素を解放する" },
      "処理": [
        "level 0 の先頭の次ノードを取り出し、その次のノードを番兵に付け替える",
        "取り出したノードを1つずつ解放する（再帰を使わない）"
      ],
      "副作用": { "全ノード": "解放される" },
      "補足": ["要素数が多くても深い再帰が起きない"]
    }
    */
    ~skip_list() {
        // 先頭から1つずつ外して解放する。番兵の next は常に1つだけ指す
        while (head_->next) {
            std::unique_ptr<Node> victim = std::move(head_->next);
            head_->next = std::move(victim->next);
        }
    }

    /* コピーは禁止する。 */
    skip_list(const skip_list&) = delete;

    /* コピー代入は禁止する。 */
    skip_list& operator=(const skip_list&) = delete;

    /* 移動は禁止する。 */
    skip_list(skip_list&&) = delete;

    /* 移動代入は禁止する。 */
    skip_list& operator=(skip_list&&) = delete;

    /*
    {
      "責務": { "insert": "キーと値を挿入する。同じキーが既にあれば値を置き換える" },
      "処理": [
        "各段で直前のノードを探す",
        "同じキーがあれば値を代入して false を返す",
        "無ければ段数を決めてノードを作る",
        "各段の連結をつなぎ替える（level 0 は所有権も移す）",
        "段数と要素数を更新する"
      ],
      "引数": {
        "key": "挿入するキー",
        "value": "格納する値（移される）"
      },
      "戻り値": { "bool": "新しく挿入した場合は true。既存の値を置き換えた場合は false" },
      "副作用": { "リスト": "要素が増えるか、既存の値が変わる" },
      "エラー": { "std::bad_alloc": "ノードの確保に失敗した場合（リストは変わらない）" },
      "補足": ["既存キーの置き換えでは要素数は変わらない"]
    }
    */
    bool insert(const K& key, V value) {
        std::array<Node*, kMaxLevel> update{};
        locate(key, update);

        // 同じキーが既にあれば値だけ置き換える
        Node* candidate = update[0]->forward[0];
        if (candidate != nullptr && !(key < *candidate->key)) {
            candidate->value = std::move(value);
            return false;
        }

        // 新しいノードの段数を決め、確保する（リンクを変える前に行う）
        const std::size_t height = random_height();
        auto node = std::make_unique<Node>(key, std::move(value), height);
        Node* raw = node.get();

        // 新ノードの次のノードを、挿入位置の次として設定する
        for (std::size_t i = 0; i < height; ++i) {
            raw->forward[i] = update[i]->forward[i];
        }

        // level 0 の所有権を、直前のノードから新ノードへ移す
        raw->next = std::move(update[0]->next);

        // 直前のノードの各段を新ノードへ向ける
        for (std::size_t i = 0; i < height; ++i) {
            update[i]->forward[i] = raw;
        }
        update[0]->next = std::move(node);

        if (height > level_) {
            level_ = height;
        }
        ++size_;
        return true;
    }

    /*
    {
      "責務": { "find": "キーに対応する値を指す" },
      "処理": ["各段で直前のノードを探す", "level 0 の次のノードのキーが一致すれば値のアドレスを返す"],
      "引数": { "key": "探すキー" },
      "戻り値": { "V*": "値を指すポインタ。無ければ nullptr" },
      "補足": [
        "返すポインタは借用。次の insert や erase の後は無効になる場合がある",
        "値を書き換えると、この辞書の中の値も変わる"
      ]
    }
    */
    V* find(const K& key) {
        std::array<Node*, kMaxLevel> update{};
        locate(key, update);

        Node* candidate = update[0]->forward[0];
        if (candidate == nullptr || key < *candidate->key) {
            return nullptr;
        }
        return &candidate->value;
    }

    /*
    {
      "責務": { "erase": "キーに対応する要素を削除する" },
      "処理": [
        "各段で直前のノードを探す",
        "一致するノードが無ければ false を返す",
        "各段の連結を飛ばして付け替える",
        "level 0 の所有権を外し、ノードを解放する",
        "空になった上の段を減らし、要素数を更新する"
      ],
      "引数": { "key": "削除するキー" },
      "戻り値": { "bool": "削除した場合は true。無かった場合は false" },
      "副作用": { "リスト": "要素が1つ減る（見つかった場合）" },
      "補足": ["削除したノードを指していた find の戻り値は無効になる"]
    }
    */
    bool erase(const K& key) {
        std::array<Node*, kMaxLevel> update{};
        locate(key, update);

        Node* target = update[0]->forward[0];
        if (target == nullptr || key < *target->key) {
            return false;
        }

        // 直前のノードの各段を、削除するノードの次へ付け替える
        for (std::size_t i = 0; i < level_; ++i) {
            if (update[i]->forward[i] == target) {
                update[i]->forward[i] = target->forward[i];
            }
        }

        // level 0 の所有権を外す。victim の破棄でノードが解放される
        std::unique_ptr<Node> victim = std::move(update[0]->next);
        update[0]->next = std::move(victim->next);

        --size_;
        // 要素が無くなった上の段を減らす
        while (level_ > 1 && head_->forward[level_ - 1] == nullptr) {
            --level_;
        }
        return true;
    }

    /*
    {
      "責務": { "size": "格納している要素の数を返す" },
      "処理": ["要素数を返す"],
      "引数": {},
      "戻り値": { "std::size_t": "要素の数" },
      "補足": ["計算量は O(1)"]
    }
    */
    std::size_t size() const noexcept {
        return size_;
    }

    /*
    {
      "責務": { "for_each": "キーの昇順に、全ての要素を読み取り専用で訪問する" },
      "処理": ["level 0 の鎖を先頭から末尾まで反復する", "各要素について f(key, value) を呼ぶ"],
      "引数": { "f": "呼び出し可能な値。f(const K&, const V&) を受け付ける" },
      "戻り値": {},
      "副作用": { "f": "f の内部の副作用だけが起きる。辞書は変わらない" },
      "補足": ["再帰を使わない", "f の中で辞書を変更してはならない"]
    }
    */
    template <typename F>
    void for_each(F&& f) const {
        for (const Node* n = head_->forward[0]; n != nullptr; n = n->forward[0]) {
            const V& value = n->value;
            f(*n->key, value);
        }
    }

private:
    /*
    {
      "責務": { "locate": "キー以上で最初のノードを探し、各段の直前のノードを記録する" },
      "処理": [
        "update の全段を番兵で初期化する",
        "上の段から下の段へ、次のノードのキーが key より小さい間は進む",
        "各段で止まったノードを update に記録する"
      ],
      "引数": {
        "key": "探すキー",
        "update": "各段の直前のノードを受け取る配列（出力）"
      },
      "戻り値": {},
      "副作用": { "update": "各段の直前のノードで上書きされる" },
      "補足": ["update[0]->forward[0] が key 以上で最初のノード（無ければ nullptr）になる"]
    }
    */
    void locate(const K& key, std::array<Node*, kMaxLevel>& update) const {
        // 空の段は番兵を直前のノードにしておく
        update.fill(head_.get());

        Node* pred = head_.get();
        for (std::size_t i = level_; i-- > 0;) {
            while (pred->forward[i] != nullptr && *pred->forward[i]->key < key) {
                pred = pred->forward[i];
            }
            update[i] = pred;
        }
    }

    /*
    {
      "責務": { "random_height": "新しいノードの段数を確率 1/2 の反復で決める" },
      "処理": [
        "乱数の下位ビットが 1 である間、段数を1つ増やす",
        "段数は kMaxLevel を超えない"
      ],
      "引数": {},
      "戻り値": { "std::size_t": "1 以上 kMaxLevel 以下の段数" },
      "副作用": { "state_": "乱数の状態が1つ進む" },
      "補足": ["同じ seed なら同じ段数の列になる"]
    }
    */
    std::size_t random_height() {
        std::uint64_t bits = next_random();
        std::size_t height = 1;
        while (height < kMaxLevel && (bits & 1U) != 0U) {
            bits >>= 1U;
            ++height;
        }
        return height;
    }

    /*
    {
      "責務": { "next_random": "決定的な 64 ビット乱数を1つ返す（splitmix64）" },
      "処理": [
        "状態を黄金比の定数だけ進める",
        "ビットを混ぜる定数で撹拌して返す"
      ],
      "引数": {},
      "戻り値": { "std::uint64_t": "乱数の値" },
      "副作用": { "state_": "状態が進む" },
      "補足": ["符号なし整数の演算のみを使うため、オーバーフローは定義された動作になる"]
    }
    */
    std::uint64_t next_random() {
        state_ += 0x9E3779B97F4A7C15ULL;
        std::uint64_t z = state_;
        z = (z ^ (z >> 30U)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27U)) * 0x94D049BB133111EBULL;
        return z ^ (z >> 31U);
    }

    /* 番兵ノードを先頭とする辞書の本体。 */
    std::unique_ptr<Node> head_;
    /* 現在使っている段の数。 */
    std::size_t level_;
    /* 格納している要素の数。 */
    std::size_t size_;
    /* 乱数の内部状態。 */
    std::uint64_t state_;
};

}  // namespace jp_skip_list

#endif  // OLJ_JP_SKIP_LIST_HPP
