#include <iostream>

#include "xyz_engine.hpp"

/*
{
  "責務": { "main": "プレイヤーが壁に向かって動き、衝突すると停止する様子を標準出力に示す" },
  "処理": [
    "プレイヤーと壁を配置する",
    "0.5 秒刻みで3ステップ進め、各ステップの位置を表示する",
    "衝突したら壁に当たったことを表示し、プレイヤーの速度を 0 にする"
  ],
  "引数": {},
  "戻り値": { "int": "常に 0 を返す（暗黙の return 0）" },
  "副作用": { "標準出力": "各ステップの位置と衝突の有無を表示する" }
}
*/
int main() {
    olj::game::Engine engine;

    auto& player = engine.scene().create("player");
    player.add_tag("controllable");
    player.transform.position = {0.0f, 1.0f, 0.0f};
    player.velocity = {2.0f, 0.0f, 0.0f};
    player.add_component<olj::game::BoxCollider>(
        olj::game::Vec3{0.5f, 0.5f, 0.5f}
    );

    auto& wall = engine.scene().create("wall");
    wall.transform.position = {3.0f, 1.0f, 0.0f};
    wall.add_component<olj::game::BoxCollider>(
        olj::game::Vec3{0.5f, 1.0f, 0.5f}
    );

    for (int i = 0; i < 3; ++i) {
        engine.step(0.5f);

        std::cout
            << "player: ("
            << player.transform.position.x << ", "
            << player.transform.position.y << ", "
            << player.transform.position.z << ")\n";

        if (olj::game::collides_with(player, wall)) {
            std::cout << "wall hit!\n";
            player.velocity = {};
        }
    }
}
