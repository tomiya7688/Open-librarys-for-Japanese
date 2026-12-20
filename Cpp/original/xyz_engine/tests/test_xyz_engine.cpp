#include "xyz_engine.hpp"

#include <cassert>
#include <stdexcept>

/*
{
  "責務": { "Health": "テスト用のコンポーネントとして体力の値を保持する" },
  "フィールド": { "value": "現在の体力値" },
  "処理": ["コンストラクタで初期値を設定する"]
}
*/
struct Health {
    int value;

    /*
    {
      "責務": { "Health": "初期体力を指定して作る" },
      "処理": ["引数の値を value へ設定する"],
      "引数": { "initial": "初期の体力値" },
      "戻り値": [],
      "補足": ["explicit のため、整数からの暗黙変換は行われない"]
    }
    */
    explicit Health(int initial) : value(initial) {}
};

/*
{
  "責務": { "main": "xyz_engine の Vec3、Scene、Engine、衝突判定の動作を assert で検証するテスト" },
  "処理": [
    "Vec3 の加算・内積・外積・正規化を検証する",
    "Engine の1ステップ後の位置、フレーム数、経過時間を検証する",
    "ID・名前・タグによる検索と衝突判定を検証する",
    "更新中の削除予約、時間倍率、一時停止、コンポーネントの削除を検証する",
    "update 中の大量の create で既存オブジェクトが1回ずつ更新され、新規分は次の update から更新されることを検証する",
    "on_update が例外を投げた後も、destroy が即時に反映されることを検証する",
    "同じ型の add_component を2回呼んでも、最初の参照で新しい値が見えることを検証する"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（失敗時は assert により異常終了する）" },
  "副作用": {},
  "エラー": { "assert 失敗": "期待値と異なる結果があった場合に異常終了する" }
}
*/
int main() {
    using namespace olj::game;

    // Vec3 の基本演算を検証する
    {
        const Vec3 a{1.0f, 2.0f, 3.0f};
        const Vec3 b{4.0f, 5.0f, 6.0f};

        assert((a + b) == Vec3(5.0f, 7.0f, 9.0f));
        assert(a.dot(b) == 32.0f);
        assert(a.cross(b) == Vec3(-3.0f, 6.0f, -3.0f));
        assert(
            Vec3(3.0f, 0.0f, 4.0f)
                .normalized()
                .nearly_equals({0.6f, 0.0f, 0.8f})
        );
    }

    Engine engine;

    // プレイヤーを作り、速度・加速度・更新処理を設定する
    auto& player = engine.scene().create("player");
    const auto player_id = player.id();
    player.add_tag("player");
    player.velocity = {2.0f, 0.0f, 0.0f};
    player.acceleration = {0.0f, 2.0f, 0.0f};

    player.on_update = [](GameObject& self, float dt) {
        self.transform.position.z += 3.0f * dt;
    };

    // コンポーネントの追加と取得を検証する
    auto& health = player.add_component<Health>(100);
    assert(health.value == 100);
    assert(player.has_component<Health>());
    assert(player.get_component<Health>()->value == 100);

    // 0.5 秒進めた結果の位置・速度・フレーム数・経過時間を検証する
    engine.step(0.5f);

    assert(
        player.transform.position.nearly_equals(
            {1.0f, 0.5f, 1.5f}
        )
    );
    assert(player.velocity.nearly_equals({2.0f, 1.0f, 0.0f}));
    assert(engine.frame() == 1);
    assert(engine.elapsed_seconds() == 0.5);

    // ID・名前・タグによる検索を検証する
    assert(engine.scene().find(player_id) == &player);
    assert(engine.scene().find("player") == &player);
    assert(engine.scene().with_tag("player").size() == 1);

    // 壁を作り、衝突判定を検証する
    auto& wall = engine.scene().create("wall");
    wall.transform.position = {2.0f, 0.5f, 1.5f};

    player.add_component<BoxCollider>(
        Vec3{0.5f, 0.5f, 0.5f}
    );
    wall.add_component<BoxCollider>(
        Vec3{0.5f, 0.5f, 0.5f}
    );

    assert(collides_with(player, wall));

    // 壁を遠くへ動かすと衝突しなくなる
    wall.transform.position.x = 10.0f;
    assert(!collides_with(player, wall));

    // テスト用のローカル型（コンポーネント）
    struct Marker {
        int value;

        /*
        {
          "責務": { "Marker": "テスト用のマーカー値を作る" },
          "処理": ["引数の値を value へ設定する"],
          "引数": { "v": "マーカーの値" },
          "戻り値": [],
          "補足": ["explicit のため、整数からの暗黙変換は行われない"]
        }
        */
        explicit Marker(int v) : value(v) {}
    };

    // 更新中に自分自身を削除すると、更新後に消えることを検証する
    auto& doomed = engine.scene().create("doomed");
    const auto doomed_id = doomed.id();
    doomed.add_component<Marker>(1);

    doomed.on_update = [&engine, doomed_id](GameObject&, float) {
        engine.scene().destroy(doomed_id);
    };

    engine.step(0.1f);
    assert(engine.scene().find(doomed_id) == nullptr);

    // 時間倍率 2.0 で進めると、プレイヤーは右へ進む
    engine.set_time_scale(2.0f);
    const float before = player.transform.position.x;
    engine.step(0.25f);
    assert(player.transform.position.x > before);

    // 一時停止中は位置が変わらないことを検証する
    engine.set_paused(true);
    const auto paused_position = player.transform.position;
    engine.step(1.0f);
    assert(player.transform.position == paused_position);

    // コンポーネントの削除を検証する
    assert(player.remove_component<Health>());
    assert(!player.has_component<Health>());

    // 壁を ID で削除し、見つからなくなることを検証する
    const auto wall_id = wall.id();
    assert(engine.scene().destroy(wall_id));
    assert(engine.scene().find(wall_id) == nullptr);

    // update 中に多数の create が起きても、既存のオブジェクトが1回ずつ更新されることを検証する
    {
        Scene scene;
        int creator_updates = 0;
        int base_updates = 0;
        int spawned_updates = 0;
        int spawn_calls = 0;

        // 先頭の creator が、最初の update の途中で 200 件作る（容量が再配置される）
        auto& creator = scene.create("creator");
        creator.on_update = [&scene, &creator_updates, &spawned_updates, &spawn_calls](GameObject&, float) {
            ++creator_updates;
            if (spawn_calls == 0) {
                for (int i = 0; i < 200; ++i) {
                    auto& spawned = scene.create("spawned");
                    spawned.on_update = [&spawned_updates](GameObject&, float) {
                        ++spawned_updates;
                    };
                }
            }
            ++spawn_calls;
        };

        // creator の後ろにある既存オブジェクトも、再配置の影響を受けずに更新される
        for (int i = 0; i < 3; ++i) {
            auto& base = scene.create("base");
            base.on_update = [&base_updates](GameObject&, float) { ++base_updates; };
        }

        // 1回目の update: 既存の4件だけが1回ずつ更新され、作られた200件は更新されない
        scene.update(0.1f);
        assert(creator_updates == 1);
        assert(base_updates == 3);
        assert(spawned_updates == 0);
        assert(scene.size() == 204);

        // 2回目の update: 作られた200件が更新される
        scene.update(0.1f);
        assert(creator_updates == 2);
        assert(base_updates == 6);
        assert(spawned_updates == 200);
    }

    // on_update が例外を投げた後も、その Scene で destroy が即時に反映されることを検証する
    {
        Scene scene;
        auto& target = scene.create("target");
        const auto target_id = target.id();
        target.on_update = [](GameObject&, float) {
            throw std::runtime_error("on_update failed");
        };

        bool threw = false;
        try {
            scene.update(0.1f);
        } catch (const std::runtime_error&) {
            threw = true;
        }
        assert(threw);

        // 更新中フラグが残っていれば予約だけになるため、即時削除されることを確かめる
        assert(scene.destroy(target_id));
        assert(scene.find(target_id) == nullptr);
    }

    // 同じ型の add_component を2回呼んでも、最初に返された参照で新しい値が見えることを検証する
    {
        Scene scene;
        auto& object = scene.create("object");

        auto& first = object.add_component<int>(1);
        auto& second = object.add_component<int>(2);

        assert(&first == &second);
        assert(first == 2);
        assert(*object.get_component<int>() == 2);
    }
}
