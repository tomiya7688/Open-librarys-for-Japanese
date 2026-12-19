#pragma once

#include <cstddef>
#include <functional>
#include <memory>
#include <utility>
#include <vector>

namespace olj {

/*
{
  "責務": { "BinarySearchTree": "重複のない値を整列順に保持し、探索と走査を提供する二分探索木" },
  "フィールド": {
    "root_": "木の根ノード。空の木では nullptr",
    "size_": "格納されている要素数",
    "compare_": "要素の大小関係を判定する比較関数オブジェクト"
  },
  "処理": [
    "値の挿入・削除・検索を行う",
    "inorder・preorder・postorder で要素を列挙する",
    "コピー時は木構造を深くコピーする"
  ],
  "補足": [
    "比較上等価な値は重複して格納しない",
    "Compare の既定値は std::less<T>"
  ]
}
*/
template <typename T, typename Compare = std::less<T>>
class BinarySearchTree {
private:
    /*
    {
      "責務": { "Node": "木の1要素を保持し、左右の子ノードを unique_ptr で所有する" },
      "フィールド": {
        "value": "保持する値",
        "left": "左の子ノード（より小さい値の部分木）",
        "right": "右の子ノード（より大きい値の部分木）"
      },
      "補足": ["子ノードの所有権は親が持つ"]
    }
    */
    struct Node {
        T value;
        std::unique_ptr<Node> left;
        std::unique_ptr<Node> right;

        /*
        {
          "責務": { "Node": "const な左辺値から要素を作る" },
          "処理": ["引数の値を value へコピーする"],
          "引数": { "value": "格納する値（コピー元）" },
          "戻り値": []
        }
        */
        explicit Node(const T& value) : value(value) {}

        /*
        {
          "責務": { "Node": "右辺値から要素を作る" },
          "処理": ["引数の値を value へムーブする"],
          "引数": { "value": "格納する値（ムーブ元）" },
          "戻り値": []
        }
        */
        explicit Node(T&& value) : value(std::move(value)) {}
    };

    std::unique_ptr<Node> root_;
    std::size_t size_ = 0;
    Compare compare_{};

    /*
    {
      "責務": { "clone": "部分木を深くコピーする" },
      "処理": [
        "空なら nullptr を返す",
        "値を複製して新しいノードを作る",
        "左右の部分木を再帰的に複製する"
      ],
      "引数": { "node": "複製元の部分木の根" },
      "戻り値": { "copy": "複製された部分木の根。空なら nullptr" },
      "補足": ["再帰で複製するため、非常に深い木ではスタックを多く使う"]
    }
    */
    static std::unique_ptr<Node> clone(const std::unique_ptr<Node>& node) {
        // 空の部分木は複製する必要がない
        if (!node) {
            return nullptr;
        }

        // 値だけ複製した新しいノードを作る
        auto copy = std::make_unique<Node>(node->value);
        // 左右の子も同様に再帰的に複製する
        copy->left = clone(node->left);
        copy->right = clone(node->right);
        return copy;
    }

    /*
    {
      "責務": { "equals": "2つの値が比較上等価かを判定する" },
      "処理": ["a が b より小さくなく、b が a より小さくないかを判定する"],
      "引数": {
        "a": "比較する左側の値",
        "b": "比較する右側の値"
      },
      "戻り値": { "bool": "比較上等価なら true" }
    }
    */
    bool equals(const T& a, const T& b) const {
        return !compare_(a, b) && !compare_(b, a);
    }

    /*
    {
      "責務": { "insert_impl": "値を適切な位置へ挿入する共通処理" },
      "処理": [
        "根から比較しながら、挿入先の空リンクを探す",
        "同値の要素が見つかったら挿入せず false を返す",
        "空リンクに新しいノードを作って接続し、サイズを増やす"
      ],
      "引数": { "value": "挿入する値（左辺値または右辺値参照）" },
      "戻り値": { "bool": "挿入できたら true、重複していたら false" },
      "副作用": {
        "root_ と子ノードのリンク": "新しいノードを接続する",
        "size_": "挿入時に1増やす"
      },
      "補足": ["テンプレートで受けて std::forward により値の種類を保つ"]
    }
    */
    template <typename U>
    bool insert_impl(U&& value) {
        // 現在調べているリンク（最初は根）
        std::unique_ptr<Node>* current = &root_;

        while (*current) {
            // 同じ値が既にあれば挿入しない
            if (equals(value, (*current)->value)) {
                return false;
            }

            // 小さければ左、大きければ右へ進む
            current = compare_(value, (*current)->value)
                ? &((*current)->left)
                : &((*current)->right);
        }

        // 空いた位置に新しいノードを接続する
        *current = std::make_unique<Node>(std::forward<U>(value));
        ++size_;
        return true;
    }

    /*
    {
      "責務": { "erase_impl": "部分木から値を探して削除する" },
      "処理": [
        "値が小さければ左部分木、大きければ右部分木へ再帰する",
        "見つかったノードの子の数に応じてリンクを付け替える",
        "子が2つある場合は、右部分木の最小ノード（後続）で置き換える",
        "削除できたらサイズを1減らす"
      ],
      "引数": {
        "node": "探索対象の部分木を指すリンク（削除に応じて書き換えられる）",
        "value": "削除する値"
      },
      "戻り値": { "bool": "削除できたら true、見つからなければ false" },
      "副作用": {
        "node": "削除に応じてリンクが書き換わり、ノードが破棄される",
        "size_": "削除時に1減らす"
      }
    }
    */
    bool erase_impl(std::unique_ptr<Node>& node, const T& value) {
        if (!node) {
            return false;
        }

        // 値が小さければ左部分木で探す
        if (compare_(value, node->value)) {
            return erase_impl(node->left, value);
        }

        // 値が大きければ右部分木で探す
        if (compare_(node->value, value)) {
            return erase_impl(node->right, value);
        }

        // 左の子が無い場合は右の子で置き換える
        if (!node->left) {
            node = std::move(node->right);
        } else if (!node->right) {
            // 右の子が無い場合は左の子で置き換える
            node = std::move(node->left);
        } else {
            // 子が2つある場合: 両方の部分木を退避する
            auto left = std::move(node->left);
            auto right = std::move(node->right);

            // 右部分木の最小ノード（後続）を探す
            std::unique_ptr<Node>* successor_link = &right;
            while ((*successor_link)->left) {
                successor_link = &((*successor_link)->left);
            }

            // 後続を取り出し、その右の子を後続の位置へ繋ぎ直す
            auto successor = std::move(*successor_link);
            *successor_link = std::move(successor->right);
            // 後続に元の左右の部分木を移して、削除したノードの位置に置く
            successor->left = std::move(left);
            successor->right = std::move(right);
            node = std::move(successor);
        }

        --size_;
        return true;
    }

    /*
    {
      "責務": { "inorder_impl": "部分木を中間順（左、根、右）で走査して値を集める" },
      "処理": ["左部分木、根、右部分木の順に再帰して値を追加する"],
      "引数": {
        "node": "走査する部分木の根",
        "out": "値を追加する出力先"
      },
      "戻り値": [],
      "副作用": { "out": "走査順に値を追加する" }
    }
    */
    static void inorder_impl(const std::unique_ptr<Node>& node, std::vector<T>& out) {
        if (!node) {
            return;
        }

        inorder_impl(node->left, out);
        out.push_back(node->value);
        inorder_impl(node->right, out);
    }

    /*
    {
      "責務": { "preorder_impl": "部分木を前順（根、左、右）で走査して値を集める" },
      "処理": ["根を追加してから、左部分木、右部分木の順に再帰する"],
      "引数": {
        "node": "走査する部分木の根",
        "out": "値を追加する出力先"
      },
      "戻り値": [],
      "副作用": { "out": "走査順に値を追加する" }
    }
    */
    static void preorder_impl(const std::unique_ptr<Node>& node, std::vector<T>& out) {
        if (!node) {
            return;
        }

        out.push_back(node->value);
        preorder_impl(node->left, out);
        preorder_impl(node->right, out);
    }

    /*
    {
      "責務": { "postorder_impl": "部分木を後順（左、右、根）で走査して値を集める" },
      "処理": ["左部分木、右部分木の順に再帰してから根を追加する"],
      "引数": {
        "node": "走査する部分木の根",
        "out": "値を追加する出力先"
      },
      "戻り値": [],
      "副作用": { "out": "走査順に値を追加する" }
    }
    */
    static void postorder_impl(const std::unique_ptr<Node>& node, std::vector<T>& out) {
        if (!node) {
            return;
        }

        postorder_impl(node->left, out);
        postorder_impl(node->right, out);
        out.push_back(node->value);
    }

public:
    /*
    {
      "責務": { "BinarySearchTree": "既定の比較関数で空の木を作る" },
      "処理": ["既定構築された比較関数を使い、空の状態で初期化する"],
      "引数": {},
      "戻り値": []
    }
    */
    BinarySearchTree() = default;

    /*
    {
      "責務": { "BinarySearchTree": "指定の比較関数で空の木を作る" },
      "処理": ["比較関数を compare_ に保存して空の木とする"],
      "引数": { "compare": "要素の大小判定に使う比較関数オブジェクト" },
      "戻り値": [],
      "補足": ["explicit のため、比較関数からの暗黙変換は行われない"]
    }
    */
    explicit BinarySearchTree(Compare compare)
        : compare_(std::move(compare)) {}

    /*
    {
      "責務": { "BinarySearchTree": "他の木を深くコピーして新しい木を作る" },
      "処理": [
        "other の根を clone で複製して root_ に設定する",
        "size_ と compare_ をコピーする"
      ],
      "引数": { "other": "コピー元の木" },
      "戻り値": []
    }
    */
    BinarySearchTree(const BinarySearchTree& other)
        : root_(clone(other.root_)),
          size_(other.size_),
          compare_(other.compare_) {}

    /*
    {
      "責務": { "operator=": "他の木の内容をコピーして代入する" },
      "処理": [
        "自己代入なら何もしない",
        "other のコピーを一時オブジェクトとして作る",
        "一時オブジェクトと内容を入れ替える"
      ],
      "引数": { "other": "代入元の木" },
      "戻り値": { "*this": "代入後の自身への参照" },
      "副作用": { "this": "内容が other のコピーに置き換わる" },
      "エラー": { "std::bad_alloc": "ノードの複製に失敗した場合（既存の内容は変わらない）" },
      "補足": ["コピーが成功してから入れ替えるため、途中で失敗しても元の内容を保つ"]
    }
    */
    BinarySearchTree& operator=(const BinarySearchTree& other) {
        // 自分自身への代入は何もしない
        if (this == &other) {
            return *this;
        }

        // 先にコピーを作り、成功したら入れ替える
        BinarySearchTree copy(other);
        swap(copy);
        return *this;
    }

    /*
    {
      "責務": { "BinarySearchTree": "他の木の内容を移動して構築する" },
      "処理": [
        "other の root_ を unique_ptr のムーブで受け取る",
        "size_ と compare_ を移す",
        "other の size_ を 0 にする"
      ],
      "引数": { "other": "移動元の木（移動後は空の木になる）" },
      "戻り値": [],
      "副作用": { "other": "根を失い、size_ が 0 になる" },
      "補足": [
        "移動元は空の木になり、size_ も 0 になる",
        "移動元は空の木として再利用できる"
      ]
    }
    */
    BinarySearchTree(BinarySearchTree&& other) noexcept
        : root_(std::move(other.root_)),
          size_(other.size_),
          compare_(std::move(other.compare_)) {
        // 移動元は空の木として扱えるよう size_ を 0 にする
        other.size_ = 0;
    }

    /*
    {
      "責務": { "operator=": "他の木の内容を移動して代入する" },
      "処理": [
        "自己代入なら何もしない",
        "other の root_ を unique_ptr のムーブで受け取る",
        "size_ と compare_ を移す",
        "other の size_ を 0 にする"
      ],
      "引数": { "other": "移動元の木（移動後は空の木になる）" },
      "戻り値": { "*this": "代入後の自身への参照" },
      "副作用": {
        "this": "内容が other の内容に置き換わる",
        "other": "根を失い、size_ が 0 になる"
      },
      "補足": [
        "移動元は空の木になり、size_ も 0 になる",
        "移動元は空の木として再利用できる"
      ]
    }
    */
    BinarySearchTree& operator=(BinarySearchTree&& other) noexcept {
        // 自分自身への移動代入は何もしない
        if (this == &other) {
            return *this;
        }

        root_ = std::move(other.root_);
        size_ = other.size_;
        compare_ = std::move(other.compare_);
        // 移動元は空の木として扱えるよう size_ を 0 にする
        other.size_ = 0;
        return *this;
    }

    /*
    {
      "責務": { "~BinarySearchTree": "木を破棄する（既定の破棄処理に任せる）" },
      "処理": ["root_ の unique_ptr により全ノードを既定の破棄処理で解放する"],
      "引数": {},
      "戻り値": []
    }
    */
    ~BinarySearchTree() = default;

    /*
    {
      "責務": { "swap": "2つの木の内容（根、サイズ、比較関数）を入れ替える" },
      "処理": ["root_、size_、compare_ をそれぞれ other と入れ替える"],
      "引数": { "other": "入れ替える相手の木" },
      "戻り値": [],
      "副作用": { "this と other": "各メンバの値が入れ替わる" }
    }
    */
    void swap(BinarySearchTree& other) {
        using std::swap;
        swap(root_, other.root_);
        swap(size_, other.size_);
        swap(compare_, other.compare_);
    }

    /*
    {
      "責務": { "insert": "左辺値の値を木に挿入する" },
      "処理": ["insert_impl へ値を渡して挿入する"],
      "引数": { "value": "挿入する値" },
      "戻り値": { "bool": "挿入できたら true、同じ値が既にあれば false" },
      "副作用": { "木の内容": "値が追加される場合がある" }
    }
    */
    bool insert(const T& value) {
        return insert_impl(value);
    }

    /*
    {
      "責務": { "insert": "右辺値の値を木にムーブして挿入する" },
      "処理": ["insert_impl へムーブした値を渡して挿入する"],
      "引数": { "value": "挿入する値（ムーブされる）" },
      "戻り値": { "bool": "挿入できたら true、同じ値が既にあれば false" },
      "副作用": { "木の内容": "値が追加される場合がある" }
    }
    */
    bool insert(T&& value) {
        return insert_impl(std::move(value));
    }

    /*
    {
      "責務": { "contains": "指定の値が木に含まれるかを判定する" },
      "処理": [
        "根から比較しながら探索する",
        "等価な値が見つかったら true を返す",
        "末端に達したら false を返す"
      ],
      "引数": { "value": "探す値" },
      "戻り値": { "bool": "含まれていれば true" },
      "補足": ["const 関数で木の内容は変更しない"]
    }
    */
    [[nodiscard]] bool contains(const T& value) const {
        const Node* current = root_.get();

        while (current) {
            // 等価な値が見つかった
            if (equals(value, current->value)) {
                return true;
            }

            // 小さければ左、大きければ右へ進む
            current = compare_(value, current->value)
                ? current->left.get()
                : current->right.get();
        }

        return false;
    }

    /*
    {
      "責務": { "erase": "指定の値を木から削除する" },
      "処理": ["根のリンクを渡して erase_impl で削除する"],
      "引数": { "value": "削除する値" },
      "戻り値": { "bool": "削除できたら true、見つからなければ false" },
      "副作用": { "木の内容": "該当ノードが削除され、サイズが1減る場合がある" }
    }
    */
    bool erase(const T& value) {
        return erase_impl(root_, value);
    }

    /*
    {
      "責務": { "clear": "全要素を破棄して空の木にする" },
      "処理": ["根の unique_ptr を解放して全ノードを破棄する", "size_ を 0 にする"],
      "引数": {},
      "戻り値": [],
      "副作用": {
        "root_": "全ノードを破棄する",
        "size_": "0 にする"
      },
      "補足": ["noexcept で宣言されている"]
    }
    */
    void clear() noexcept {
        root_.reset();
        size_ = 0;
    }

    /*
    {
      "責務": { "size": "格納されている要素数を返す" },
      "処理": ["size_ をそのまま返す"],
      "引数": {},
      "戻り値": { "size": "要素数" }
    }
    */
    [[nodiscard]] std::size_t size() const noexcept {
        return size_;
    }

    /*
    {
      "責務": { "empty": "木が空かを判定する" },
      "処理": ["size_ が 0 かどうかを返す"],
      "引数": {},
      "戻り値": { "bool": "要素が無ければ true" }
    }
    */
    [[nodiscard]] bool empty() const noexcept {
        return size_ == 0;
    }

    /*
    {
      "責務": { "inorder": "全要素を中間順（昇順）で並べたベクトルを返す" },
      "処理": [
        "結果のベクトルに要素数分の領域を確保する",
        "inorder_impl で根から走査して値を集める"
      ],
      "引数": {},
      "戻り値": { "result": "整列済みの値の配列" }
    }
    */
    [[nodiscard]] std::vector<T> inorder() const {
        std::vector<T> result;
        result.reserve(size_);
        inorder_impl(root_, result);
        return result;
    }

    /*
    {
      "責務": { "preorder": "全要素を前順（根、左、右）で並べたベクトルを返す" },
      "処理": [
        "結果のベクトルに要素数分の領域を確保する",
        "preorder_impl で根から走査して値を集める"
      ],
      "引数": {},
      "戻り値": { "result": "前順の値の配列" }
    }
    */
    [[nodiscard]] std::vector<T> preorder() const {
        std::vector<T> result;
        result.reserve(size_);
        preorder_impl(root_, result);
        return result;
    }

    /*
    {
      "責務": { "postorder": "全要素を後順（左、右、根）で並べたベクトルを返す" },
      "処理": [
        "結果のベクトルに要素数分の領域を確保する",
        "postorder_impl で根から走査して値を集める"
      ],
      "引数": {},
      "戻り値": { "result": "後順の値の配列" }
    }
    */
    [[nodiscard]] std::vector<T> postorder() const {
        std::vector<T> result;
        result.reserve(size_);
        postorder_impl(root_, result);
        return result;
    }
};

/*
{
  "責務": { "swap": "2つの二分探索木の内容を入れ替える自由関数" },
  "処理": ["メンバ関数 swap へ委譲する"],
  "引数": {
    "a": "入れ替える木の1つ目",
    "b": "入れ替える木の2つ目"
  },
  "戻り値": [],
  "副作用": { "a と b": "内容が入れ替わる" }
}
*/
template <typename T, typename Compare>
void swap(BinarySearchTree<T, Compare>& a, BinarySearchTree<T, Compare>& b) {
    a.swap(b);
}

}  // namespace olj
