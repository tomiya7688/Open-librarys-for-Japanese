#pragma once

#include <algorithm>
#include <any>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <memory>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <typeindex>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

namespace olj::game {

/*
{
  "責務": { "Vec3": "位置・速度・加速度などに使う3次元ベクトルを表す" },
  "フィールド": {
    "x": "X成分",
    "y": "Y成分",
    "z": "Z成分（既定値 0.0）"
  },
  "処理": ["加減算・スカラー倍・内積・外積・正規化などの演算を提供する"],
  "補足": [
    "各成分は float で保持する",
    "代入系の演算子（+=など）は自身を変更し、それ以外は新しい値を返す"
  ]
}
*/
struct Vec3 {
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;

    /*
    {
      "責務": { "Vec3": "全成分が 0.0 のベクトルを作る" },
      "処理": ["各成分を既定値 0.0 で初期化する"],
      "引数": {},
      "戻り値": []
    }
    */
    constexpr Vec3() = default;

    /*
    {
      "責務": { "Vec3": "3つの成分を指定してベクトルを作る" },
      "処理": ["引数の値を x、y、z へ設定する"],
      "引数": {
        "x_value": "X成分",
        "y_value": "Y成分",
        "z_value": "Z成分（省略時は 0.0）"
      },
      "戻り値": []
    }
    */
    constexpr Vec3(float x_value, float y_value, float z_value = 0.0f)
        : x(x_value), y(y_value), z(z_value) {}

    /*
    {
      "責務": { "operator+": "単項プラスを適用した値を返す" },
      "処理": ["自身のコピーをそのまま返す"],
      "引数": {},
      "戻り値": { "result": "自身と同じ成分のベクトル" }
    }
    */
    [[nodiscard]] constexpr Vec3 operator+() const noexcept { return *this; }

    /*
    {
      "責務": { "operator-": "単項マイナスで符号を反転したベクトルを返す" },
      "処理": ["各成分の符号を反転した新しいベクトルを返す"],
      "引数": {},
      "戻り値": { "result": "符号を反転したベクトル" }
    }
    */
    [[nodiscard]] constexpr Vec3 operator-() const noexcept { return {-x, -y, -z}; }

    /*
    {
      "責務": { "operator+": "2つのベクトルの和を返す" },
      "処理": ["各成分を other の対応する成分と加算した新しいベクトルを返す"],
      "引数": { "other": "加算するベクトル" },
      "戻り値": { "result": "和のベクトル" }
    }
    */
    [[nodiscard]] constexpr Vec3 operator+(const Vec3& other) const noexcept {
        return {x + other.x, y + other.y, z + other.z};
    }

    /*
    {
      "責務": { "operator-": "2つのベクトルの差を返す" },
      "処理": ["各成分から other の対応する成分を引いた新しいベクトルを返す"],
      "引数": { "other": "引くベクトル" },
      "戻り値": { "result": "差のベクトル" }
    }
    */
    [[nodiscard]] constexpr Vec3 operator-(const Vec3& other) const noexcept {
        return {x - other.x, y - other.y, z - other.z};
    }

    /*
    {
      "責務": { "operator*": "ベクトルをスカラー倍した値を返す" },
      "処理": ["各成分に scalar を掛けた新しいベクトルを返す"],
      "引数": { "scalar": "倍率" },
      "戻り値": { "result": "スカラー倍されたベクトル" }
    }
    */
    [[nodiscard]] constexpr Vec3 operator*(float scalar) const noexcept {
        return {x * scalar, y * scalar, z * scalar};
    }

    /*
    {
      "責務": { "operator/": "ベクトルをスカラーで割った値を返す" },
      "処理": [
        "scalar が 0.0 なら例外を投げる",
        "各成分を scalar で割った新しいベクトルを返す"
      ],
      "引数": { "scalar": "除数" },
      "戻り値": { "result": "割られたベクトル" },
      "エラー": { "std::invalid_argument": "scalar が 0.0 のとき" }
    }
    */
    [[nodiscard]] Vec3 operator/(float scalar) const {
        // 0 による除算は許可しない
        if (scalar == 0.0f) {
            throw std::invalid_argument("Vec3 division by zero");
        }
        return {x / scalar, y / scalar, z / scalar};
    }

    /*
    {
      "責務": { "operator+=": "other を加算して自身を更新する" },
      "処理": ["各成分に other の対応する成分を加算する", "自身への参照を返す"],
      "引数": { "other": "加算するベクトル" },
      "戻り値": { "*this": "更新後の自身への参照" },
      "副作用": { "this": "各成分が変化する" }
    }
    */
    constexpr Vec3& operator+=(const Vec3& other) noexcept {
        x += other.x;
        y += other.y;
        z += other.z;
        return *this;
    }

    /*
    {
      "責務": { "operator-=": "other を減算して自身を更新する" },
      "処理": ["各成分から other の対応する成分を減算する", "自身への参照を返す"],
      "引数": { "other": "減算するベクトル" },
      "戻り値": { "*this": "更新後の自身への参照" },
      "副作用": { "this": "各成分が変化する" }
    }
    */
    constexpr Vec3& operator-=(const Vec3& other) noexcept {
        x -= other.x;
        y -= other.y;
        z -= other.z;
        return *this;
    }

    /*
    {
      "責務": { "operator*=": "スカラー倍で自身を更新する" },
      "処理": ["各成分に scalar を掛ける", "自身への参照を返す"],
      "引数": { "scalar": "倍率" },
      "戻り値": { "*this": "更新後の自身への参照" },
      "副作用": { "this": "各成分が変化する" }
    }
    */
    constexpr Vec3& operator*=(float scalar) noexcept {
        x *= scalar;
        y *= scalar;
        z *= scalar;
        return *this;
    }

    /*
    {
      "責務": { "operator/=": "スカラーで割って自身を更新する" },
      "処理": [
        "operator/ で割った結果を自身へ代入する",
        "自身への参照を返す"
      ],
      "引数": { "scalar": "除数" },
      "戻り値": { "*this": "更新後の自身への参照" },
      "副作用": { "this": "各成分が変化する" },
      "エラー": { "std::invalid_argument": "scalar が 0.0 のとき（operator/ に従う）" }
    }
    */
    Vec3& operator/=(float scalar) {
        *this = *this / scalar;
        return *this;
    }

    /*
    {
      "責務": { "operator==": "2つのベクトルの成分が完全に一致するかを判定する" },
      "処理": ["x、y、z の各成分を == で比較し、すべて一致するかを返す"],
      "引数": { "other": "比較するベクトル" },
      "戻り値": { "bool": "全成分が一致すれば true" },
      "補足": ["浮動小数点を完全一致で比べるため、誤差を許容しない。近似判定には nearly_equals を使う"]
    }
    */
    [[nodiscard]] constexpr bool operator==(const Vec3& other) const noexcept {
        return x == other.x && y == other.y && z == other.z;
    }

    /*
    {
      "責務": { "operator!=": "2つのベクトルが異なるかを判定する" },
      "処理": ["operator== の結果を反転して返す"],
      "引数": { "other": "比較するベクトル" },
      "戻り値": { "bool": "いずれかの成分が異なれば true" }
    }
    */
    [[nodiscard]] constexpr bool operator!=(const Vec3& other) const noexcept {
        return !(*this == other);
    }

    /*
    {
      "責務": { "length_squared": "ベクトルの長さの2乗を返す" },
      "処理": ["x*x + y*y + z*z を計算して返す（平方根を取らない）"],
      "引数": {},
      "戻り値": { "result": "長さの2乗" }
    }
    */
    [[nodiscard]] constexpr float length_squared() const noexcept {
        return x * x + y * y + z * z;
    }

    /*
    {
      "責務": { "length": "ベクトルの長さ（ノルム）を返す" },
      "処理": ["length_squared の平方根を返す"],
      "引数": {},
      "戻り値": { "result": "ベクトルの長さ" }
    }
    */
    [[nodiscard]] float length() const noexcept {
        return std::sqrt(length_squared());
    }

    /*
    {
      "責務": { "normalized": "同じ向きで長さ1の単位ベクトルを返す" },
      "処理": [
        "長さを求める",
        "長さが 0 なら零ベクトルを返す",
        "各成分を長さで割った新しいベクトルを返す"
      ],
      "引数": {},
      "戻り値": { "result": "同じ向きの単位ベクトル。零ベクトルの場合は零ベクトル" },
      "補足": ["自身は変更しない"]
    }
    */
    [[nodiscard]] Vec3 normalized() const noexcept {
        const float len = length();
        // 長さが 0 の場合は割り算を避けて零ベクトルを返す
        if (len == 0.0f) {
            return {};
        }
        return {x / len, y / len, z / len};
    }

    /*
    {
      "責務": { "dot": "other との内積を返す" },
      "処理": ["対応する成分の積を求め、その和を返す"],
      "引数": { "other": "相手のベクトル" },
      "戻り値": { "result": "内積" }
    }
    */
    [[nodiscard]] constexpr float dot(const Vec3& other) const noexcept {
        return x * other.x + y * other.y + z * other.z;
    }

    /*
    {
      "責務": { "cross": "other との外積を返す" },
      "処理": ["右手系の外積の公式で各成分を計算し、新しいベクトルを返す"],
      "引数": { "other": "相手のベクトル" },
      "戻り値": { "result": "外積のベクトル" }
    }
    */
    [[nodiscard]] constexpr Vec3 cross(const Vec3& other) const noexcept {
        return {
            y * other.z - z * other.y,
            z * other.x - x * other.z,
            x * other.y - y * other.x,
        };
    }

    /*
    {
      "責務": { "nearly_equals": "2つのベクトルが誤差 epsilon の範囲で等しいかを判定する" },
      "処理": [
        "各成分の差の絶対値を求める",
        "3成分すべてが epsilon 以下なら true を返す"
      ],
      "引数": {
        "other": "比較するベクトル",
        "epsilon": "許容誤差（省略時は 1.0e-5）"
      },
      "戻り値": { "bool": "全成分の差が epsilon 以下なら true" }
    }
    */
    [[nodiscard]] bool nearly_equals(
        const Vec3& other,
        float epsilon = 1.0e-5f
    ) const noexcept {
        return std::fabs(x - other.x) <= epsilon &&
               std::fabs(y - other.y) <= epsilon &&
               std::fabs(z - other.z) <= epsilon;
    }
};

/*
{
  "責務": { "operator*": "スカラーとベクトルの積（スカラーが左側）を返す" },
  "処理": ["ベクトル側の operator* へ委譲する"],
  "引数": {
    "scalar": "倍率",
    "value": "掛けられるベクトル"
  },
  "戻り値": { "result": "スカラー倍されたベクトル" }
}
*/
[[nodiscard]] constexpr inline Vec3 operator*(float scalar, const Vec3& value) noexcept {
    return value * scalar;
}

/*
{
  "責務": { "Transform": "オブジェクトの位置・回転・拡大率をまとめて表す" },
  "フィールド": {
    "position": "ワールド座標の位置",
    "rotation": "回転角（度）。x=pitch、y=yaw、z=roll",
    "scale": "各軸の拡大率（既定値は 1.0）"
  },
  "処理": ["位置の移動と回転角の加算を行う"]
}
*/
struct Transform {
    Vec3 position{};
    Vec3 rotation{};  // degrees: x=pitch, y=yaw, z=roll
    Vec3 scale{1.0f, 1.0f, 1.0f};

    /*
    {
      "責務": { "translate": "位置を delta だけ移動する" },
      "処理": ["position に delta を加算する"],
      "引数": { "delta": "移動量" },
      "戻り値": [],
      "副作用": { "position": "delta 分移動する" }
    }
    */
    constexpr void translate(const Vec3& delta) noexcept { position += delta; }

    /*
    {
      "責務": { "rotate": "回転角を delta_degrees だけ加算する" },
      "処理": ["rotation に delta_degrees を加算する"],
      "引数": { "delta_degrees": "回転量（度）" },
      "戻り値": [],
      "副作用": { "rotation": "回転角が変化する" }
    }
    */
    constexpr void rotate(const Vec3& delta_degrees) noexcept {
        rotation += delta_degrees;
    }
};

/*
{
  "責務": { "AABB": "軸に平行な境界ボックス（最小点と最大点）を表す" },
  "フィールド": {
    "min": "各軸の最小座標を持つ点",
    "max": "各軸の最大座標を持つ点"
  },
  "処理": ["点がボックス内にあるかを判定する"]
}
*/
struct AABB {
    Vec3 min{};
    Vec3 max{};

    /*
    {
      "責務": { "contains": "点がボックスの内側（境界を含む）にあるかを判定する" },
      "処理": ["各軸で min 以上 max 以下かを確認する", "3軸すべてを満たせば true を返す"],
      "引数": { "point": "判定する点" },
      "戻り値": { "bool": "点が含まれれば true（境界上も含む）" }
    }
    */
    [[nodiscard]] constexpr bool contains(const Vec3& point) const noexcept {
        return point.x >= min.x && point.x <= max.x &&
               point.y >= min.y && point.y <= max.y &&
               point.z >= min.z && point.z <= max.z;
    }
};

/*
{
  "責務": { "intersects": "2つの AABB が重なっているかを判定する" },
  "処理": ["各軸で2つの区間が重なるかを確認する", "3軸すべてで重なれば true を返す"],
  "引数": {
    "a": "1つ目の AABB",
    "b": "2つ目の AABB"
  },
  "戻り値": { "bool": "重なっていれば true" },
  "補足": ["面や辺で接しているだけの場合も true になる"]
}
*/
[[nodiscard]] constexpr inline bool intersects(
    const AABB& a,
    const AABB& b
) noexcept {
    return a.min.x <= b.max.x && a.max.x >= b.min.x &&
           a.min.y <= b.max.y && a.max.y >= b.min.y &&
           a.min.z <= b.max.z && a.max.z >= b.min.z;
}

/*
{
  "責務": { "BoxCollider": "箱型の当たり判定の半サイズと中心からのずれを表す" },
  "フィールド": {
    "half_extents": "各軸の半分の大きさ（既定値は 0.5）",
    "offset": "オブジェクト中心からのずれ（既定値は零ベクトル）"
  },
  "処理": ["ワールド座標の AABB を求める際に使われる"]
}
*/
struct BoxCollider {
    Vec3 half_extents{0.5f, 0.5f, 0.5f};
    Vec3 offset{};

    /*
    {
      "責務": { "BoxCollider": "既定の半サイズ（0.5）とずれ（零）で作る" },
      "処理": ["既定値の half_extents と offset を使う"],
      "引数": {},
      "戻り値": []
    }
    */
    constexpr BoxCollider() = default;

    /*
    {
      "責務": { "BoxCollider": "半サイズと中心からのずれを指定して作る" },
      "処理": ["引数の値を half_extents と offset へ設定する"],
      "引数": {
        "half_extents_value": "各軸の半分の大きさ",
        "offset_value": "中心からのずれ（省略時は零ベクトル）"
      },
      "戻り値": [],
      "補足": ["explicit のため、暗黙変換では作られない"]
    }
    */
    constexpr explicit BoxCollider(
        Vec3 half_extents_value,
        Vec3 offset_value = {}
    )
        : half_extents(half_extents_value), offset(offset_value) {}
};

/*
{
  "責務": { "GameObject": "シーン内の1つのゲームオブジェクトを表し、位置・速度・タグ・コンポーネントを保持する" },
  "フィールド": {
    "transform": "位置・回転・拡大率",
    "velocity": "速度ベクトル",
    "acceleration": "加速度ベクトル",
    "active": "false の場合は更新の対象外になる",
    "on_update": "毎ステップ呼ばれる更新コールバック（未設定可）",
    "id_": "シーン内で一意な ID",
    "name_": "オブジェクト名",
    "tags_": "付与されたタグの集合",
    "components_": "型ごとに保持されるコンポーネント"
  },
  "処理": [
    "Scene::create からのみ生成される",
    "タグの追加・削除・判定を行う",
    "型をキーとしてコンポーネントを追加・取得・削除する"
  ]
}
*/
class GameObject {
public:
    using Id = std::uint64_t;
    using UpdateCallback = std::function<void(GameObject&, float)>;

    Transform transform{};
    Vec3 velocity{};
    Vec3 acceleration{};
    bool active = true;
    UpdateCallback on_update{};

    /*
    {
      "責務": { "id": "オブジェクトの ID を返す" },
      "処理": ["id_ をそのまま返す"],
      "引数": {},
      "戻り値": { "id": "オブジェクトの ID" }
    }
    */
    [[nodiscard]] Id id() const noexcept { return id_; }

    /*
    {
      "責務": { "name": "オブジェクト名を返す" },
      "処理": ["name_ への参照を返す"],
      "引数": {},
      "戻り値": { "name": "オブジェクト名への参照" }
    }
    */
    [[nodiscard]] const std::string& name() const noexcept { return name_; }

    /*
    {
      "責務": { "set_name": "オブジェクト名を変更する" },
      "処理": ["引数の名前を移動して name_ に設定する"],
      "引数": { "name": "新しいオブジェクト名" },
      "戻り値": [],
      "副作用": { "name_": "名前が変わる" }
    }
    */
    void set_name(std::string name) { name_ = std::move(name); }

    /*
    {
      "責務": { "add_tag": "タグを付与する" },
      "処理": ["tags_ に tag を挿入する（同じタグは重複しない）"],
      "引数": { "tag": "付与するタグ" },
      "戻り値": [],
      "副作用": { "tags_": "タグが追加される場合がある" }
    }
    */
    void add_tag(std::string tag) { tags_.insert(std::move(tag)); }

    /*
    {
      "責務": { "remove_tag": "タグを取り除く" },
      "処理": ["tags_ から tag を削除する（無ければ何もしない）"],
      "引数": { "tag": "取り除くタグ" },
      "戻り値": [],
      "副作用": { "tags_": "タグが削除される場合がある" }
    }
    */
    void remove_tag(const std::string& tag) { tags_.erase(tag); }

    /*
    {
      "責務": { "has_tag": "指定のタグを持つかを判定する" },
      "処理": ["tags_ 内を検索し、見つかれば true を返す"],
      "引数": { "tag": "判定するタグ" },
      "戻り値": { "bool": "タグを持っていれば true" }
    }
    */
    [[nodiscard]] bool has_tag(const std::string& tag) const {
        return tags_.find(tag) != tags_.end();
    }

    /*
    {
      "責務": { "add_component": "型 T のコンポーネントを構築して保持し、その参照を返す" },
      "処理": [
        "同じ型のコンポーネントが無ければ、T を args から構築して新しく登録する",
        "同じ型が既にあり T が代入可能なら、構築した値を既存の値へ代入して同じ場所を保つ",
        "同じ型が既にあり T が代入可能でなければ、構築した値で置き換える",
        "保持している値への T& を返す"
      ],
      "引数": { "args": "T のコンストラクタへ渡す引数（可変長）" },
      "戻り値": { "T&": "登録されたコンポーネントへの参照" },
      "副作用": { "components_": "同じ型は値を更新（代入または置き換え）、無ければ追加する" },
      "エラー": { "static_assert": "T が参照型のとき" },
      "補足": [
        "代入可能な型を再登録しても、以前に取得した参照は同じ値を指したまま有効になる",
        "代入できない型は従来どおり置き換えるため、以前に取得した参照は無効になる",
        "std::any は値を保持するため、T はコピー構築可能である必要がある"
      ]
    }
    */
    template <typename T, typename... Args>
    T& add_component(Args&&... args) {
        static_assert(
            !std::is_reference_v<T>,
            "Component type must not be a reference"
        );

        // 型情報をキーにして、コンポーネントを識別する
        const std::type_index key(typeid(T));
        auto it = components_.find(key);

        // 未登録なら新しく追加して、その値への参照を返す
        if (it == components_.end()) {
            it = components_.emplace(
                key,
                std::any(T(std::forward<Args>(args)...))
            ).first;
            return std::any_cast<T&>(it->second);
        }

        // 代入可能な型は既存の値へ代入し、参照のアドレスを保つ
        if constexpr (std::is_move_assignable_v<T>) {
            T& existing = *std::any_cast<T>(&it->second);
            existing = T(std::forward<Args>(args)...);
            return existing;
        } else {
            // 代入できない型は値を置き換える
            it->second = std::any(T(std::forward<Args>(args)...));
            return std::any_cast<T&>(it->second);
        }
    }

    /*
    {
      "責務": { "has_component": "型 T のコンポーネントを持つかを判定する" },
      "処理": ["components_ に型 T のキーがあるかを確認する"],
      "引数": {},
      "戻り値": { "bool": "持っていれば true" }
    }
    */
    template <typename T>
    [[nodiscard]] bool has_component() const {
        return components_.find(std::type_index(typeid(T))) != components_.end();
    }

    /*
    {
      "責務": { "get_component": "型 T のコンポーネントへのポインタを返す" },
      "処理": [
        "型 T のキーを検索する",
        "無ければ nullptr を返す",
        "あれば std::any_cast で T* を取り出して返す"
      ],
      "引数": {},
      "戻り値": { "result": "コンポーネントへのポインタ。無ければ nullptr" }
    }
    */
    template <typename T>
    [[nodiscard]] T* get_component() noexcept {
        const auto it = components_.find(std::type_index(typeid(T)));
        // 該当するコンポーネントが無い
        if (it == components_.end()) {
            return nullptr;
        }
        return std::any_cast<T>(&it->second);
    }

    /*
    {
      "責務": { "get_component": "型 T のコンポーネントへの const ポインタを返す" },
      "処理": [
        "型 T のキーを検索する",
        "無ければ nullptr を返す",
        "あれば std::any_cast で const T* を取り出して返す"
      ],
      "引数": {},
      "戻り値": { "result": "const なコンポーネントへのポインタ。無ければ nullptr" }
    }
    */
    template <typename T>
    [[nodiscard]] const T* get_component() const noexcept {
        const auto it = components_.find(std::type_index(typeid(T)));
        // 該当するコンポーネントが無い
        if (it == components_.end()) {
            return nullptr;
        }
        return std::any_cast<T>(&it->second);
    }

    /*
    {
      "責務": { "remove_component": "型 T のコンポーネントを削除する" },
      "処理": ["components_ から型 T のキーを削除する"],
      "引数": {},
      "戻り値": { "bool": "削除できたら true、元から無ければ false" },
      "副作用": { "components_": "該当するコンポーネントが破棄される場合がある" }
    }
    */
    template <typename T>
    bool remove_component() {
        return components_.erase(std::type_index(typeid(T))) != 0;
    }

private:
    friend class Scene;

    /*
    {
      "責務": { "GameObject": "ID と名前を指定して生成する（Scene 専用）" },
      "処理": ["id と name を id_ と name_ へ設定する"],
      "引数": {
        "id": "Scene が割り当てた ID",
        "name": "オブジェクト名"
      },
      "戻り値": [],
      "補足": ["private のため外部から直接生成できず、friend の Scene だけが作る"]
    }
    */
    explicit GameObject(Id id, std::string name)
        : id_(id), name_(std::move(name)) {}

    Id id_ = 0;
    std::string name_;
    std::unordered_set<std::string> tags_;
    std::unordered_map<std::type_index, std::any> components_;
};

/*
{
  "責務": { "world_aabb": "オブジェクトの位置と当たり判定から、ワールド座標の AABB を求める" },
  "処理": [
    "拡大率の絶対値を求める",
    "半サイズに拡大率を掛けて、ワールド上の半サイズを求める",
    "中心を position + offset として求める",
    "中心から半サイズを引いた点と足した点で AABB を作って返す"
  ],
  "引数": {
    "object": "基準となるゲームオブジェクト",
    "collider": "そのオブジェクトの BoxCollider"
  },
  "戻り値": { "result": "ワールド座標の AABB" }
}
*/
[[nodiscard]] inline AABB world_aabb(
    const GameObject& object,
    const BoxCollider& collider
) noexcept {
    // 負の拡大率でも大きさが正しく出るように絶対値を使う
    const Vec3 abs_scale{
        std::fabs(object.transform.scale.x),
        std::fabs(object.transform.scale.y),
        std::fabs(object.transform.scale.z),
    };

    // 半サイズに拡大率を掛けてワールド上の大きさにする
    const Vec3 half{
        collider.half_extents.x * abs_scale.x,
        collider.half_extents.y * abs_scale.y,
        collider.half_extents.z * abs_scale.z,
    };

    // 中心はオブジェクト位置にずれを足したもの
    const Vec3 center = object.transform.position + collider.offset;
    return {center - half, center + half};
}

/*
{
  "責務": { "collides_with": "2つのゲームオブジェクトの BoxCollider が重なっているかを判定する" },
  "処理": [
    "両方のオブジェクトから BoxCollider を取得する",
    "どちらかが無ければ false を返す",
    "両者のワールド AABB を求めて intersects で判定する"
  ],
  "引数": {
    "a": "1つ目のゲームオブジェクト",
    "b": "2つ目のゲームオブジェクト"
  },
  "戻り値": { "bool": "衝突していれば true" },
  "補足": ["BoxCollider を持たないオブジェクトとは衝突しない"]
}
*/
[[nodiscard]] inline bool collides_with(
    const GameObject& a,
    const GameObject& b
) noexcept {
    const auto* a_collider = a.get_component<BoxCollider>();
    const auto* b_collider = b.get_component<BoxCollider>();

    // どちらかに BoxCollider が無ければ衝突しない
    if (a_collider == nullptr || b_collider == nullptr) {
        return false;
    }

    return intersects(
        world_aabb(a, *a_collider),
        world_aabb(b, *b_collider)
    );
}

/*
{
  "責務": { "Scene": "ゲームオブジェクトの生成・検索・削除と、更新ループを管理する" },
  "フィールド": {
    "objects_": "所有するゲームオブジェクトの一覧（unique_ptr で保持）",
    "pending_destroy_": "update 中に削除予約されたIDの集合",
    "next_id_": "次に割り当てる ID（1 から始まる）",
    "updating_": "update の実行中かどうか"
  },
  "処理": [
    "オブジェクトを生成して所有する",
    "update 中の削除は予約し、更新の後にまとめて反映する"
  ]
}
*/
class Scene {
public:
    using Id = GameObject::Id;

    /*
    {
      "責務": { "create": "新しいゲームオブジェクトを作ってシーンへ追加する" },
      "処理": [
        "next_id_ を使って GameObject を生成する",
        "objects_ へ所有権を移す",
        "追加したオブジェクトへの参照を返す"
      ],
      "引数": { "name": "オブジェクト名（省略時は空文字）" },
      "戻り値": { "result": "作成されたオブジェクトへの参照" },
      "副作用": {
        "objects_": "新しいオブジェクトが追加される",
        "next_id_": "1 増える"
      },
      "補足": [
        "objects_ は unique_ptr の配列なので、追加してもオブジェクトの参照は変わらない",
        "参照はそのオブジェクトが破棄されるまで有効"
      ]
    }
    */
    GameObject& create(std::string name = {}) {
        // 所有権を unique_ptr で持ち、ID は連番で割り当てる
        auto object = std::unique_ptr<GameObject>(
            new GameObject(next_id_++, std::move(name))
        );
        auto& reference = *object;
        objects_.push_back(std::move(object));
        return reference;
    }

    /*
    {
      "責務": { "find": "ID でゲームオブジェクトを検索する" },
      "処理": [
        "objects_ を先頭から走査する",
        "ID が一致するものへのポインタを返す",
        "見つからなければ nullptr を返す"
      ],
      "引数": { "id": "検索する ID" },
      "戻り値": { "result": "見つかったオブジェクトへのポインタ。無ければ nullptr" }
    }
    */
    [[nodiscard]] GameObject* find(Id id) noexcept {
        for (auto& object : objects_) {
            if (object->id() == id) {
                return object.get();
            }
        }
        return nullptr;
    }

    /*
    {
      "責務": { "find": "ID でゲームオブジェクトを検索する（const 版）" },
      "処理": [
        "objects_ を先頭から走査する",
        "ID が一致するものへの const ポインタを返す",
        "見つからなければ nullptr を返す"
      ],
      "引数": { "id": "検索する ID" },
      "戻り値": { "result": "見つかったオブジェクトへの const ポインタ。無ければ nullptr" }
    }
    */
    [[nodiscard]] const GameObject* find(Id id) const noexcept {
        for (const auto& object : objects_) {
            if (object->id() == id) {
                return object.get();
            }
        }
        return nullptr;
    }

    /*
    {
      "責務": { "find": "名前でゲームオブジェクトを検索する" },
      "処理": [
        "objects_ を先頭から走査する",
        "名前が一致する最初のオブジェクトへのポインタを返す",
        "見つからなければ nullptr を返す"
      ],
      "引数": { "name": "検索するオブジェクト名" },
      "戻り値": { "result": "見つかったオブジェクトへのポインタ。無ければ nullptr" },
      "補足": ["同じ名前が複数ある場合は、先に作られたものを返す"]
    }
    */
    [[nodiscard]] GameObject* find(const std::string& name) noexcept {
        for (auto& object : objects_) {
            if (object->name() == name) {
                return object.get();
            }
        }
        return nullptr;
    }

    /*
    {
      "責務": { "find": "名前でゲームオブジェクトを検索する（const 版）" },
      "処理": [
        "objects_ を先頭から走査する",
        "名前が一致する最初のオブジェクトへの const ポインタを返す",
        "見つからなければ nullptr を返す"
      ],
      "引数": { "name": "検索するオブジェクト名" },
      "戻り値": { "result": "見つかったオブジェクトへの const ポインタ。無ければ nullptr" },
      "補足": ["同じ名前が複数ある場合は、先に作られたものを返す"]
    }
    */
    [[nodiscard]] const GameObject* find(
        const std::string& name
    ) const noexcept {
        for (const auto& object : objects_) {
            if (object->name() == name) {
                return object.get();
            }
        }
        return nullptr;
    }

    /*
    {
      "責務": { "with_tag": "指定のタグを持つゲームオブジェクトを集める" },
      "処理": ["objects_ を走査し、タグを持つオブジェクトへのポインタを集める"],
      "引数": { "tag": "検索するタグ" },
      "戻り値": { "result": "該当オブジェクトへのポインタの一覧" }
    }
    */
    [[nodiscard]] std::vector<GameObject*> with_tag(
        const std::string& tag
    ) {
        std::vector<GameObject*> result;
        for (auto& object : objects_) {
            if (object->has_tag(tag)) {
                result.push_back(object.get());
            }
        }
        return result;
    }

    /*
    {
      "責務": { "with_tag": "指定のタグを持つゲームオブジェクトを const で集める" },
      "処理": ["objects_ を走査し、タグを持つオブジェクトの const ポインタを集める"],
      "引数": { "tag": "検索するタグ" },
      "戻り値": { "result": "該当オブジェクトの const ポインタの一覧" }
    }
    */
    [[nodiscard]] std::vector<const GameObject*> with_tag(
        const std::string& tag
    ) const {
        std::vector<const GameObject*> result;
        for (const auto& object : objects_) {
            if (object->has_tag(tag)) {
                result.push_back(object.get());
            }
        }
        return result;
    }

    /*
    {
      "責務": { "destroy": "ID で指定したゲームオブジェクトを削除する" },
      "処理": [
        "update 中なら、存在を確認してから削除予約集合へ ID を入れる",
        "update 中でなければ erase_now で即時に削除する"
      ],
      "引数": { "id": "削除するオブジェクトの ID" },
      "戻り値": { "bool": "削除（または削除予約）できたら true、存在しなければ false" },
      "副作用": {
        "pending_destroy_": "update 中は ID が追加される",
        "objects_": "update 中でなければ即時に削除される"
      }
    }
    */
    bool destroy(Id id) {
        // update 中は走査を壊さないように削除を予約だけする
        if (updating_) {
            if (find(id) == nullptr) {
                return false;
            }
            pending_destroy_.insert(id);
            return true;
        }
        return erase_now(id);
    }

    /*
    {
      "責務": { "destroy": "指定のゲームオブジェクトを削除する" },
      "処理": ["object.id() を使って destroy(Id) へ委譲する"],
      "引数": { "object": "削除するゲームオブジェクト" },
      "戻り値": { "bool": "削除（または削除予約）できたら true、存在しなければ false" },
      "副作用": { "objects_ または pending_destroy_": "destroy(Id) と同じ変更が起きる" }
    }
    */
    bool destroy(GameObject& object) { return destroy(object.id()); }

    /*
    {
      "責務": { "clear": "全オブジェクトを削除する" },
      "処理": [
        "update 中なら全 ID を削除予約する",
        "update 中でなければ objects_ と削除予約集合を空にする"
      ],
      "引数": {},
      "戻り値": [],
      "副作用": {
        "objects_": "update 中でなければ全オブジェクトが破棄される",
        "pending_destroy_": "update 中は全 ID が追加される"
      }
    }
    */
    void clear() {
        // update 中は全 ID を予約し、更新後にまとめて消す
        if (updating_) {
            for (const auto& object : objects_) {
                pending_destroy_.insert(object->id());
            }
            return;
        }

        objects_.clear();
        pending_destroy_.clear();
    }

    /*
    {
      "責務": { "update": "全オブジェクトを dt 秒だけ更新し、予約された削除を反映する" },
      "処理": [
        "dt が負なら例外を投げる",
        "updating_ を true にするガードを作る",
        "更新開始時点の件数を数え、添字で先頭から順に各オブジェクトを処理する",
        "有効で削除予約されていないオブジェクトについて on_update を呼ぶ",
        "速度に加速度 * dt を加え、位置に速度 * dt を加える",
        "正常終了時はガードが updating_ を false に戻した後、flush_destroyed で予約された削除を反映する"
      ],
      "引数": { "dt": "経過時間（秒）。0 以上" },
      "戻り値": [],
      "副作用": {
        "各オブジェクト": "速度・位置・on_update の処理で状態が変わる",
        "objects_": "正常終了時に予約された削除が反映される"
      },
      "エラー": {
        "std::invalid_argument": "dt が負のとき",
        "on_update からの例外": "ガードが updating_ を false に戻したうえで再送出する。flush_destroyed は呼ばれず、予約された削除は次の update の後に反映される"
      },
      "補足": [
        "update 中に create されたオブジェクトは、その更新では処理せず次の update から処理する",
        "オブジェクトは unique_ptr の先の GameObject を添字ごとに参照し、ベクタの要素の参照は保持しない",
        "update 中の create で objects_ が再配置されても、反復は添字で行うため安全である"
      ]
    }
    */
    void update(float dt) {
        if (dt < 0.0f) {
            throw std::invalid_argument("Scene::update dt must be >= 0");
        }

        {
            // 例外が出ても updating_ を false に戻すガード
            UpdateGuard guard(updating_);

            // update 開始時点の件数だけを処理し、途中で作られたものは次の update に回す
            const std::size_t count = objects_.size();
            for (std::size_t index = 0; index < count; ++index) {
                // ベクタの要素ではなく unique_ptr の先の GameObject を参照する
                GameObject& object = *objects_[index];

                // 無効または削除予約済みのオブジェクトは更新しない
                if (!object.active ||
                    pending_destroy_.count(object.id()) != 0) {
                    continue;
                }

                // ユーザー定義の更新処理を先に呼ぶ
                if (object.on_update) {
                    object.on_update(object, dt);
                }

                // 速度と位置を積分する（簡易的な前進オイラー法）
                object.velocity += object.acceleration * dt;
                object.transform.position += object.velocity * dt;
            }
        }

        // 正常終了時のみ、ガードの解除後に予約された削除を反映する
        flush_destroyed();
    }

    /*
    {
      "責務": { "for_each": "削除予約されていない全オブジェクトに関数を適用する" },
      "処理": ["objects_ を走査し、削除予約されていないオブジェクトについて fn を呼ぶ"],
      "引数": { "fn": "各オブジェクトに適用する呼び出し可能オブジェクト（GameObject& を受け取る）" },
      "戻り値": []
    }
    */
    template <typename Fn>
    void for_each(Fn&& fn) {
        for (auto& object : objects_) {
            if (pending_destroy_.count(object->id()) == 0) {
                fn(*object);
            }
        }
    }

    /*
    {
      "責務": { "size": "削除予約分を除いた有効なオブジェクト数を返す" },
      "処理": ["objects_ の数から削除予約の数を引いた値を返す"],
      "引数": {},
      "戻り値": { "result": "有効なオブジェクトの数" }
    }
    */
    [[nodiscard]] std::size_t size() const noexcept {
        return objects_.size() - pending_destroy_.size();
    }

    /*
    {
      "責務": { "empty": "有効なオブジェクトが無いかを判定する" },
      "処理": ["size() が 0 かどうかを返す"],
      "引数": {},
      "戻り値": { "bool": "有効なオブジェクトが無ければ true" }
    }
    */
    [[nodiscard]] bool empty() const noexcept {
        return size() == 0;
    }

private:
    /*
    {
      "責務": { "UpdateGuard": "update 実行中を示すフラグを RAII で管理し、正常終了でも例外でも解除する" },
      "フィールド": { "flag_": "管理対象の updating_ への参照" },
      "処理": [
        "生成時に flag_ を true にする",
        "破棄時に flag_ を false に戻す"
      ],
      "引数": { "flag": "管理する bool への参照" },
      "戻り値": [],
      "副作用": { "flag": "生成時に true、破棄時に false になる" },
      "補足": ["コピーと代入は禁止する。スタック上の寿命で使う"]
    }
    */
    class UpdateGuard {
    public:
        /*
        {
          "責務": { "UpdateGuard": "flag を true にして更新中の状態を始める" },
          "処理": ["flag を参照で保持し、true を設定する"],
          "引数": { "flag": "管理する bool への参照" },
          "戻り値": [],
          "副作用": { "flag": "true になる" }
        }
        */
        explicit UpdateGuard(bool& flag) noexcept : flag_(flag) {
            flag_ = true;
        }

        /*
        {
          "責務": { "~UpdateGuard": "更新中の状態を終わらせる" },
          "処理": ["flag を false に戻す"],
          "引数": {},
          "戻り値": [],
          "副作用": { "flag": "false になる" },
          "補足": ["例外による巻き戻しの途中でも呼ばれるため、noexcept で値だけを変える"]
        }
        */
        ~UpdateGuard() { flag_ = false; }

        UpdateGuard(const UpdateGuard&) = delete;
        UpdateGuard& operator=(const UpdateGuard&) = delete;
        UpdateGuard(UpdateGuard&&) = delete;
        UpdateGuard& operator=(UpdateGuard&&) = delete;

    private:
        bool& flag_;
    };

    /*
    {
      "責務": { "erase_now": "ID のオブジェクトを即時に削除する" },
      "処理": [
        "objects_ から ID が一致する要素を探す",
        "見つからなければ false を返す",
        "見つかれば objects_ から削除し、削除予約集合からも除く",
        "true を返す"
      ],
      "引数": { "id": "削除するオブジェクトの ID" },
      "戻り値": { "bool": "削除できたら true、存在しなければ false" },
      "副作用": {
        "objects_": "該当オブジェクトが破棄される",
        "pending_destroy_": "同じ ID が取り除かれる"
      }
    }
    */
    bool erase_now(Id id) {
        const auto it = std::find_if(
            objects_.begin(),
            objects_.end(),
            [id](const std::unique_ptr<GameObject>& object) {
                return object->id() == id;
            }
        );

        // 該当する ID が無い
        if (it == objects_.end()) {
            return false;
        }

        objects_.erase(it);
        pending_destroy_.erase(id);
        return true;
    }

    /*
    {
      "責務": { "flush_destroyed": "削除予約されたオブジェクトをまとめて破棄する" },
      "処理": [
        "削除予約が空なら何もしない",
        "remove_if で予約 ID のオブジェクトを後ろへ寄せ、erase で取り除く",
        "削除予約集合を空にする"
      ],
      "引数": {},
      "戻り値": [],
      "副作用": {
        "objects_": "予約されたオブジェクトが破棄される",
        "pending_destroy_": "空になる"
      }
    }
    */
    void flush_destroyed() {
        // 予約が無ければ何もしない
        if (pending_destroy_.empty()) {
            return;
        }

        // 予約された要素を後ろへ寄せてから削除する
        objects_.erase(
            std::remove_if(
                objects_.begin(),
                objects_.end(),
                [this](const std::unique_ptr<GameObject>& object) {
                    return pending_destroy_.count(object->id()) != 0;
                }
            ),
            objects_.end()
        );

        pending_destroy_.clear();
    }

    std::vector<std::unique_ptr<GameObject>> objects_;
    std::unordered_set<Id> pending_destroy_;
    Id next_id_ = 1;
    bool updating_ = false;
};

/*
{
  "責務": { "Engine": "シーンを保持し、時間倍率・一時停止・経過時間・フレーム数を管理して1ステップずつ進める" },
  "フィールド": {
    "scene_": "管理対象の Scene",
    "time_scale_": "時間の倍率（既定値 1.0）",
    "paused_": "true の間はシーンを更新しない",
    "frame_": "step が呼ばれた回数",
    "elapsed_seconds_": "時間倍率と一時停止を反映した経過秒数の合計",
    "before_step": "step の更新前に呼ばれるコールバック（未設定可）",
    "after_step": "step の更新後に呼ばれるコールバック（未設定可）"
  },
  "処理": ["ステップごとに before_step、シーン更新、after_step の順に処理する"]
}
*/
class Engine {
public:
    using StepCallback = std::function<void(Engine&, float)>;

    /*
    {
      "責務": { "scene": "管理しているシーンへの参照を返す" },
      "処理": ["scene_ への参照を返す"],
      "引数": {},
      "戻り値": { "result": "Scene への参照" }
    }
    */
    [[nodiscard]] Scene& scene() noexcept { return scene_; }

    /*
    {
      "責務": { "scene": "管理しているシーンへの const 参照を返す" },
      "処理": ["scene_ への const 参照を返す"],
      "引数": {},
      "戻り値": { "result": "const な Scene への参照" }
    }
    */
    [[nodiscard]] const Scene& scene() const noexcept { return scene_; }

    /*
    {
      "責務": { "step": "時間を dt 秒進めて1フレーム分の処理を行う" },
      "処理": [
        "dt が負なら例外を投げる",
        "一時停止中は 0、それ以外は dt に時間倍率を掛けた scaled_dt を求める",
        "before_step があれば scaled_dt で呼ぶ",
        "停止中でなければ scene_ を更新し、経過時間を加算する",
        "after_step があれば scaled_dt で呼ぶ",
        "frame_ を 1 増やす"
      ],
      "引数": { "dt": "経過時間（秒）。0 以上" },
      "戻り値": [],
      "副作用": {
        "scene_": "停止中でなければ更新される",
        "elapsed_seconds_": "停止中でなければ scaled_dt 分増える",
        "frame_": "1 増える"
      },
      "エラー": { "std::invalid_argument": "dt が負のとき" },
      "補足": ["一時停止中も frame_ は増え、before_step と after_step は scaled_dt = 0 で呼ばれる"]
    }
    */
    void step(float dt) {
        if (dt < 0.0f) {
            throw std::invalid_argument("Engine::step dt must be >= 0");
        }

        // 一時停止中は経過時間を 0 として扱う
        const float scaled_dt = paused_ ? 0.0f : dt * time_scale_;

        if (before_step) {
            before_step(*this, scaled_dt);
        }

        // 停止していなければシーンを進めて経過時間を積む
        if (!paused_) {
            scene_.update(scaled_dt);
            elapsed_seconds_ += static_cast<double>(scaled_dt);
        }

        if (after_step) {
            after_step(*this, scaled_dt);
        }

        ++frame_;
    }

    /*
    {
      "責務": { "set_time_scale": "時間の倍率を設定する" },
      "処理": [
        "scale が負なら例外を投げる",
        "time_scale_ に scale を保存する"
      ],
      "引数": { "scale": "時間の倍率（0 以上。0 で時間が止まる）" },
      "戻り値": [],
      "副作用": { "time_scale_": "倍率が変わる" },
      "エラー": { "std::invalid_argument": "scale が負のとき" }
    }
    */
    void set_time_scale(float scale) {
        if (scale < 0.0f) {
            throw std::invalid_argument("time scale must be >= 0");
        }
        time_scale_ = scale;
    }

    /*
    {
      "責務": { "time_scale": "現在の時間倍率を返す" },
      "処理": ["time_scale_ をそのまま返す"],
      "引数": {},
      "戻り値": { "result": "時間の倍率" }
    }
    */
    [[nodiscard]] float time_scale() const noexcept { return time_scale_; }

    /*
    {
      "責務": { "set_paused": "一時停止の状態を設定する" },
      "処理": ["paused_ に paused を保存する"],
      "引数": { "paused": "true で一時停止、false で再開" },
      "戻り値": [],
      "副作用": { "paused_": "状態が変わる" }
    }
    */
    void set_paused(bool paused) noexcept { paused_ = paused; }

    /*
    {
      "責務": { "paused": "一時停止中かを返す" },
      "処理": ["paused_ をそのまま返す"],
      "引数": {},
      "戻り値": { "bool": "一時停止中なら true" }
    }
    */
    [[nodiscard]] bool paused() const noexcept { return paused_; }

    /*
    {
      "責務": { "frame": "step が呼ばれた回数を返す" },
      "処理": ["frame_ をそのまま返す"],
      "引数": {},
      "戻り値": { "result": "フレーム数" }
    }
    */
    [[nodiscard]] std::uint64_t frame() const noexcept { return frame_; }

    /*
    {
      "責務": { "elapsed_seconds": "時間倍率と一時停止を反映した経過秒数を返す" },
      "処理": ["elapsed_seconds_ をそのまま返す"],
      "引数": {},
      "戻り値": { "result": "経過秒数の合計" }
    }
    */
    [[nodiscard]] double elapsed_seconds() const noexcept {
        return elapsed_seconds_;
    }

    StepCallback before_step{};
    StepCallback after_step{};

private:
    Scene scene_{};
    float time_scale_ = 1.0f;
    bool paused_ = false;
    std::uint64_t frame_ = 0;
    double elapsed_seconds_ = 0.0;
};

}  // namespace olj::game
