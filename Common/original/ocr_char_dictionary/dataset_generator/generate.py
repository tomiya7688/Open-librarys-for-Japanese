#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTCollection, TTFont

SUPPORTED_FONT_EXTS = {".ttf", ".otf", ".ttc"}


# {"責務":{"Palette":"文字の色と背景の色（RGB）と、そのパレットの名前を保持する"},
#  "フィールド":{"name":"パレットの名前（labels.csv に記録する）","fg":"文字の色（R・G・B、各0〜255）","bg":"背景の色（R・G・B、各0〜255）"},
#  "補足":["不変（frozen）のデータクラス"]}
@dataclass(frozen=True)
class Palette:
    name: str
    fg: tuple[int, int, int]
    bg: tuple[int, int, int]


# {"責務":{"FontFace":"1つのフォントの面（TTC の場合は集合の中の1つ）と、収録している文字の集合を保持する"},
#  "フィールド":{"path":"フォントファイルのパス","index":"TTC の中の番号（TTF・OTF は 0）","name":"表示名（フォントの名前表から取る）","codepoints":"収録している Unicode コードポイントの集合"},
#  "補足":["不変（frozen）のデータクラス"]}
@dataclass(frozen=True)
class FontFace:
    path: Path
    index: int
    name: str
    codepoints: frozenset[int]


# {"責務":{"load_json":"UTF-8 の JSON ファイルを読み、Python の値として返す"},
#  "処理":["ファイルを UTF-8 で開く","JSON として解析する"],
#  "引数":{"path":"読み込む JSON ファイルのパス"},
#  "戻り値":{"value":"解析した値（辞書・配列など）"},
#  "エラー":{"FileNotFoundError":"ファイルが無い","json.JSONDecodeError":"JSON として不正"}}
def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


# {"責務":{"load_dictionary":"1行1文字の辞書ファイルを読み、空行・複数文字・重複を検査して文字の一覧を返す"},
#  "処理":["UTF-8（BOM 付きも可）で読み、行に分ける","行ごとに空行・1文字でないこと・重複が無いかを検査する","文字を出現順に集める","1文字も無ければエラーにする"],
#  "引数":{"path":"辞書ファイルのパス"},
#  "戻り値":{"chars":"文字の配列（出現順、重複なし）"},
#  "エラー":{"ValueError":"空行・1文字でない行・重複がある、または辞書が空"}}
def load_dictionary(path: Path) -> list[str]:
    # UTF-8（BOM 付きも可）で読み、行に分ける
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    chars: list[str] = []
    seen: set[str] = set()

    for line_no, char in enumerate(lines, start=1):
        if char == "":
            raise ValueError(f"空行があります: {path}:{line_no}")
        if len(char) != 1:
            raise ValueError(
                f"1行1 Unicode文字ではありません: {path}:{line_no}: {char!r}"
            )
        if char in seen:
            raise ValueError(f"重複文字があります: {path}:{line_no}: {char!r}")
        seen.add(char)
        chars.append(char)

    if not chars:
        raise ValueError(f"辞書が空です: {path}")
    return chars


# {"責務":{"load_palettes":"パレット定義の JSON を読み、名前の重複と RGB の範囲を検査して配色の一覧を返す"},
#  "処理":["各項目の名前を取り、既に使われていないか確かめる","fg と bg を整数の RGB にする","RGB が3要素で 0〜255 にあるか確かめる","パレットが1つも無ければエラーにする"],
#  "引数":{"path":"パレット定義の JSON ファイルのパス"},
#  "戻り値":{"palettes":"Palette の配列（定義の順）"},
#  "エラー":{"ValueError":"名前が重複する、RGB の要素数や範囲が不正、またはパレットが無い"},
#  "補足":["fg と bg は [R, G, B] の形で書く"]}
def load_palettes(path: Path) -> list[Palette]:
    raw = load_json(path)
    palettes: list[Palette] = []
    names: set[str] = set()

    for index, item in enumerate(raw):
        name = str(item["name"])
        if name in names:
            raise ValueError(f"パレット名が重複しています: {name}")
        names.add(name)

        fg = tuple(int(v) for v in item["fg"])
        bg = tuple(int(v) for v in item["bg"])
        if len(fg) != 3 or len(bg) != 3:
            raise ValueError(f"RGBは3要素必要です: palette {index}")
        if any(v < 0 or v > 255 for v in (*fg, *bg)):
            raise ValueError(f"RGBは0〜255で指定してください: palette {index}")

        palettes.append(Palette(name=name, fg=fg, bg=bg))

    if not palettes:
        raise ValueError("パレットがありません")
    return palettes


# {"責務":{"font_display_name":"フォントの名前表から表示名を取り出し、取れなければ代わりの名前を返す"},
#  "処理":["名前表が無ければ代わりの名前を返す","名前ID 4（フルネーム）、次に 1（ファミリー名）の順に探す","文字列にできて空でない最初の値を返す"],
#  "引数":{"font":"読み込み済みの TTFont","fallback":"名前が取れない時の代わりの名前"},
#  "戻り値":{"name":"表示名"},
#  "エラー":{"Exception":"文字列にできない名前は読み飛ばす（例外は呼び出し元へ出さない）"}}
def font_display_name(font: TTFont, fallback: str) -> str:
    name_table = font.get("name")
    if name_table is None:
        return fallback

    # フルネーム（ID 4）、次にファミリー名（ID 1）の順に探す
    for name_id in (4, 1):
        for record in name_table.names:
            if record.nameID == name_id:
                try:
                    value = record.toUnicode().strip()
                except Exception:
                    continue
                if value:
                    return value
    return fallback


# {"責務":{"unicode_codepoints":"フォントが収録している Unicode コードポイントの集合を返す"},
#  "処理":["最良の cmap（文字対応表）を取る（無ければ空として扱う）","対応表のキーを集合にする"],
#  "引数":{"font":"読み込み済みの TTFont"},
#  "戻り値":{"codepoints":"収録コードポイントの凍結集合（対応表が無ければ空）"}}
def unicode_codepoints(font: TTFont) -> frozenset[int]:
    cmap = font.getBestCmap() or {}
    return frozenset(cmap.keys())


# {"責務":{"font_faces_from_file":"1つのフォントファイルに含まれる面を FontFace の配列にする（TTC は複数、TTF・OTF は1つ）"},
#  "処理":["拡張子が .ttc なら集合として開き、各面を順に読む","それ以外は1つのフォントとして読む","読み終えたらファイルを閉じる"],
#  "引数":{"path":"フォントファイルのパス"},
#  "戻り値":{"faces":"FontFace の配列"},
#  "エラー":{"Exception":"読み込めない場合は呼び出し元（discover_font_faces）が警告に変える"},
#  "副作用":{"path":"読み取りのみ（遅延読み込みで開いて閉じる）"}}
def font_faces_from_file(path: Path) -> list[FontFace]:
    suffix = path.suffix.lower()
    faces: list[FontFace] = []

    # TTC は中に含まれる面を順に読み、それ以外は1つのフォントとして読む
    if suffix == ".ttc":
        collection = TTCollection(str(path), lazy=True)
        try:
            for index, font in enumerate(collection.fonts):
                fallback = f"{path.stem}#{index}"
                faces.append(
                    FontFace(
                        path=path,
                        index=index,
                        name=font_display_name(font, fallback),
                        codepoints=unicode_codepoints(font),
                    )
                )
        finally:
            collection.close()
    else:
        font = TTFont(str(path), lazy=True)
        try:
            faces.append(
                FontFace(
                    path=path,
                    index=0,
                    name=font_display_name(font, path.stem),
                    codepoints=unicode_codepoints(font),
                )
            )
        finally:
            font.close()

    return faces


# {"責務":{"discover_font_faces":"フォルダ以下の対応形式のフォントを探し、面の一覧を作る"},
#  "処理":["フォルダ以下のファイルを並び順に調べる","対応拡張子（ttf・otf・ttc）以外は飛ばす","読めたファイルの面を一覧に加える","読めないファイルは警告を出して続ける"],
#  "引数":{"fonts_dir":"フォントを探すフォルダ"},
#  "戻り値":{"faces":"読み込めた FontFace の配列"},
#  "副作用":{"stderr":"読み込めないフォントの警告を出す"}}
def discover_font_faces(fonts_dir: Path) -> list[FontFace]:
    faces: list[FontFace] = []
    for path in sorted(fonts_dir.rglob("*")):
        # フォルダ以下の対応形式（ttf・otf・ttc）のファイルだけを対象にする
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_FONT_EXTS:
            continue
        try:
            faces.extend(font_faces_from_file(path))
        except Exception as exc:
            print(f"[WARN] フォントを読み込めません: {path}: {exc}", file=sys.stderr)
    return faces


# {"責務":{"safe_codepoint":"1文字を「U+」に続けて4桁以上の大文字の16進数で書いた文字列にする"},
#  "処理":["文字の Unicode 番号を求める","「U+」と4桁以上の16進数に整える"],
#  "引数":{"char":"1文字の文字列"},
#  "戻り値":{"codepoint":"コードポイントの表記（例: U+3042）"}}
def safe_codepoint(char: str) -> str:
    return f"U+{ord(char):04X}"


# {"責務":{"fit_font_size":"1文字が target_size の正方形に収まる最大のフォントサイズを二分探索で求める"},
#  "処理":["測定用の作業画像を作る","下限と上限の中央のサイズでフォントを作り、文字の外接枠を測る","枠が収まれば大きい方を、収まらなければ小さい方を試す","収まった最大のサイズを返す"],
#  "引数":{"char":"測る1文字","face":"使うフォント","target_size":"収めたい一辺（px）","minimum":"探索の下限サイズ"},
#  "戻り値":{"size":"収まる最大のフォントサイズ（1つも収まらなければ minimum）"},
#  "補足":["上限は target_size の2倍とする"]}
def fit_font_size(
    char: str,
    face: FontFace,
    target_size: int,
    minimum: int = 8,
) -> int:
    # 測定に使う作業画像を用意する
    canvas = Image.new("L", (target_size * 4, target_size * 4), 0)
    draw = ImageDraw.Draw(canvas)
    low, high = minimum, target_size * 2
    best = minimum

    while low <= high:
        size = (low + high) // 2
        # 試すサイズでフォントを作り、文字の外接枠を測る
        font = ImageFont.truetype(str(face.path), size=size, index=face.index)
        bbox = draw.textbbox((0, 0), char, font=font)
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        if width <= target_size and height <= target_size:
            best = size
            low = size + 1
        else:
            high = size - 1
    return best


# {"責務":{"render_char_image":"1文字を配色・回転・位置ずれ付きの正方形の画像にする"},
#  "処理":["余白を除いた大きさに収まるフォントサイズを決める","文字を透明背景の図形に描く","指定角度に回転し、透明部分を切り落とす","描画域に収まるよう必要なら縮小する","背景色の正方形の中央に、位置ずれを足して貼る"],
#  "引数":{"char":"描画する1文字","face":"使うフォント","image_size":"画像の一辺（px）","margin":"外側の余白（px）","rotation_deg":"回転角（度）","palette":"文字と背景の色","jitter_xy":"中央からの位置ずれ（x・y の px）"},
#  "戻り値":{"image":"RGB の画像（image_size 四方）"}}
def render_char_image(
    char: str,
    face: FontFace,
    image_size: int,
    margin: int,
    rotation_deg: float,
    palette: Palette,
    jitter_xy: tuple[int, int],
) -> Image.Image:
    # 余白を除いた一辺に文字が収まる大きさを決める
    target = image_size - margin * 2
    font_size = fit_font_size(char, face, target)
    font = ImageFont.truetype(str(face.path), size=font_size, index=face.index)

    probe = Image.new("L", (image_size * 4, image_size * 4), 0)
    probe_draw = ImageDraw.Draw(probe)
    bbox = probe_draw.textbbox((0, 0), char, font=font)
    width = max(1, bbox[2] - bbox[0])
    height = max(1, bbox[3] - bbox[1])

    # 文字を透明背景の図形に描く（後で回転と貼り付けに使う）
    glyph = Image.new("RGBA", (width + 12, height + 12), (0, 0, 0, 0))
    draw = ImageDraw.Draw(glyph)
    draw.text(
        (6 - bbox[0], 6 - bbox[1]),
        char,
        font=font,
        fill=palette.fg + (255,),
    )

    # 指定角度に回転し、透明部分を切り落とす
    rotated = glyph.rotate(
        rotation_deg,
        resample=Image.Resampling.BICUBIC,
        expand=True,
    )
    alpha_bbox = rotated.getchannel("A").getbbox()
    if alpha_bbox is not None:
        rotated = rotated.crop(alpha_bbox)

    # 描画域（余白を除いた範囲）に収まるよう、必要なら縮小する
    rw, rh = rotated.size
    scale = min(1.0, target / max(rw, 1), target / max(rh, 1))
    if scale < 1.0:
        rotated = rotated.resize(
            (max(1, round(rw * scale)), max(1, round(rh * scale))),
            Image.Resampling.LANCZOS,
        )

    # 背景色の正方形を作り、中央に位置ずれを足して文字を貼る
    out = Image.new("RGB", (image_size, image_size), palette.bg)
    x = (image_size - rotated.width) // 2 + jitter_xy[0]
    y = (image_size - rotated.height) // 2 + jitter_xy[1]
    out.paste(rotated.convert("RGB"), (x, y), rotated.getchannel("A"))
    return out


# {"責務":{"deterministic_jitter":"同じ条件なら必ず同じ位置ずれを返す（乱数の種を条件から決める）"},
#  "処理":["max_px が 0 以下なら (0, 0) を返す","種と各 ID を連結して SHA-256 を計算する","ダイジェストの先頭8バイトを種にして、x・y を -max_px から max_px の範囲で決める"],
#  "引数":{"seed":"全体の乱数の種","class_id":"文字の番号","font_id":"フォントの番号","rotation_id":"回転の番号","palette_id":"配色の番号","max_px":"ずれの最大値（px）"},
#  "戻り値":{"jitter":"(x, y) のずれ量（px）"}}
def deterministic_jitter(
    seed: int,
    class_id: int,
    font_id: int,
    rotation_id: int,
    palette_id: int,
    max_px: int,
) -> tuple[int, int]:
    if max_px <= 0:
        return (0, 0)
    payload = f"{seed}:{class_id}:{font_id}:{rotation_id}:{palette_id}".encode()
    digest = hashlib.sha256(payload).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))
    return (rng.randint(-max_px, max_px), rng.randint(-max_px, max_px))


# {"責務":{"parse_args":"コマンドライン引数を解析して、結果を返す"},
#  "処理":["説明付きの ArgumentParser を作る","設定ファイル・辞書・出力先などの引数を登録する","引数を解析して返す"],
#  "引数":{},
#  "戻り値":{"args":"解析結果（argparse.Namespace）"},
#  "補足":["--config の既定は config.json。辞書・出力先など他の引数は、指定があれば設定ファイルの値より優先する"]}
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="1行1文字辞書からOCR学習用画像を生成します。"
    )
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--dictionary")
    parser.add_argument("--output-dir")
    parser.add_argument("--fonts-dir")
    parser.add_argument("--palettes-file")
    parser.add_argument("--limit-chars", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


# {"責務":{"resolve_path":"設定値のパスを、絶対パスとして解決する（相対パスは基準フォルダからの相対とみなす）"},
#  "処理":["値を Path にする","絶対パスならそのまま返す","相対パスなら基準フォルダに連結して解決する"],
#  "引数":{"base":"相対パスの基準フォルダ（設定ファイルのフォルダ）","value":"パスの文字列"},
#  "戻り値":{"path":"解決したパス"}}
def resolve_path(base: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (base / path).resolve()


# {"責務":{"prepare_output_dir":"出力フォルダを、空の状態で使える形に用意する"},
#  "処理":["中身のある既存フォルダは、overwrite が真の時だけ削除する","フォルダを親も含めて作る"],
#  "引数":{"path":"出力フォルダのパス","overwrite":"中身のあるフォルダを作り直してよいか"},
#  "戻り値":[],
#  "エラー":{"FileExistsError":"出力先が空でなく、overwrite が無い"},
#  "副作用":{"path":"既存の中身を削除し、フォルダを作成する"}}
def prepare_output_dir(path: Path, overwrite: bool) -> None:
    if path.exists() and any(path.iterdir()):
        if not overwrite:
            raise FileExistsError(
                f"出力先が空ではありません: {path} (--overwrite で作り直せます)"
            )
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


# {"責務":{"main":"設定と引数から、辞書の文字とフォントの組ごとにOCR学習用の画像を生成し、ラベルと概要を書き出す"},
#  "処理":["引数と設定ファイルを読み、各値を決める","数値の範囲と形式を検査する","辞書・パレット・フォントを読み込む","dry-run なら件数だけ表示して終わる","出力フォルダとラベル CSV を用意する","文字・フォント・回転・配色の組ごとに画像を作る（フォントが文字を持たない組は除外の CSV へ）","summary.json を書き出す"],
#  "引数":{},
#  "戻り値":{"exit_code":"0は成功（エラーは __main__ の例外処理で終了コード 2 にする）"},
#  "副作用":{"output_dir":"画像・labels.csv・skipped.csv・summary.json を作成する","stdout":"進捗と結果を表示する"},
#  "エラー":{"ValueError":"設定値が不正","FileNotFoundError":"フォントが1つも無い"},
#  "補足":["dry-run の時は出力フォルダを作らない"]}
def main() -> int:
    # 引数を解析し、設定ファイルを読んで基準フォルダを決める
    args = parse_args()
    config_path = Path(args.config).resolve()
    config = load_json(config_path)
    base_dir = config_path.parent

    dictionary_path = resolve_path(base_dir, args.dictionary or config["dictionary"])
    output_dir = resolve_path(base_dir, args.output_dir or config["output_dir"])
    fonts_dir = resolve_path(base_dir, args.fonts_dir or config["fonts_dir"])
    palettes_path = resolve_path(
        base_dir, args.palettes_file or config["palettes_file"]
    )

    # 画像と処理の設定値を読む（引数で指定できるものは引数を優先する）
    image_size = int(config.get("image_size", 64))
    margin = int(config.get("margin", 4))
    rotations = [float(v) for v in config.get("rotations", [])]
    file_format = str(config.get("file_format", "png")).lower()
    overwrite = bool(args.overwrite or config.get("overwrite", False))
    seed = int(args.seed if args.seed is not None else config.get("seed", 42))
    jitter = int(config.get("position_jitter_px", 0))
    limit_chars = (
        args.limit_chars
        if args.limit_chars is not None
        else config.get("limit_chars")
    )

    # 設定値の範囲と形式を検査する（不正なら処理を始めない）
    if image_size <= 0 or margin < 0 or margin * 2 >= image_size:
        raise ValueError("image_size / margin の設定が不正です")
    if jitter < 0 or jitter > margin:
        raise ValueError("position_jitter_px は0以上margin以下にしてください")
    if not rotations:
        raise ValueError("rotations が空です")
    if file_format not in {"png", "jpg", "jpeg", "webp"}:
        raise ValueError("file_format は png / jpg / jpeg / webp のいずれかです")

    # 辞書・パレット・フォントを読み込む
    chars = load_dictionary(dictionary_path)
    if limit_chars is not None:
        chars = chars[: int(limit_chars)]
    palettes = load_palettes(palettes_path)
    faces = discover_font_faces(fonts_dir)
    if not faces:
        raise FileNotFoundError(
            f"TTF/OTF/TTCフォントが見つかりません: {fonts_dir}"
        )

    # 生成する画像の上限（フォントで対応しない組も含む）を求めて表示する
    possible = len(chars) * len(faces) * len(rotations) * len(palettes)
    print(f"[INFO] dictionary : {dictionary_path}")
    print(f"[INFO] chars      : {len(chars)}")
    print(f"[INFO] font faces : {len(faces)}")
    print(f"[INFO] rotations  : {len(rotations)}")
    print(f"[INFO] palettes   : {len(palettes)}")
    print(f"[INFO] max images : {possible:,}")

    for i, face in enumerate(faces):
        print(f"[FONT {i:02d}] {face.name} ({face.path.name}#{face.index})")

    # dry-run なら件数だけ表示して、出力は作らない
    if args.dry_run:
        return 0

    # 出力フォルダを用意し、ラベルと除外の CSV を開く
    prepare_output_dir(output_dir, overwrite)
    images_dir = output_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_path = output_dir / "labels.csv"
    skipped_path = output_dir / "skipped.csv"

    generated = 0
    skipped = 0

    with (
        labels_path.open("w", encoding="utf-8", newline="") as labels_file,
        skipped_path.open("w", encoding="utf-8", newline="") as skipped_file,
    ):
        labels = csv.writer(labels_file)
        labels.writerow(
            [
                "class_id",
                "char",
                "codepoint",
                "font_id",
                "font_name",
                "font_file",
                "font_index",
                "rotation_deg",
                "palette_id",
                "palette_name",
                "image_relpath",
            ]
        )
        skipped_writer = csv.writer(skipped_file)
        skipped_writer.writerow(
            ["class_id", "char", "codepoint", "font_id", "font_name", "reason"]
        )

        # 文字ごとに、フォントを順に当てて画像を作る
        for class_id, char in enumerate(chars):
            codepoint = ord(char)
            cp_text = safe_codepoint(char)
            class_dir = images_dir / f"{class_id:06d}"

            for font_id, face in enumerate(faces):
                # フォントが文字を持たない組は画像を作らず、除外の CSV に記録する
                if codepoint not in face.codepoints:
                    skipped_writer.writerow(
                        [
                            class_id,
                            char,
                            cp_text,
                            font_id,
                            face.name,
                            "glyph_not_in_font_cmap",
                        ]
                    )
                    skipped += 1
                    continue

                # 文字のフォルダを作り、回転と配色の組ごとに画像を作る
                class_dir.mkdir(parents=True, exist_ok=True)
                for rotation_id, rotation in enumerate(rotations):
                    for palette_id, palette in enumerate(palettes):
                        # 条件から決まる位置ずれを求める（同じ条件なら同じ値になる）
                        jitter_xy = deterministic_jitter(
                            seed,
                            class_id,
                            font_id,
                            rotation_id,
                            palette_id,
                            jitter,
                        )
                        image = render_char_image(
                            char=char,
                            face=face,
                            image_size=image_size,
                            margin=margin,
                            rotation_deg=rotation,
                            palette=palette,
                            jitter_xy=jitter_xy,
                        )
                        # ファイル名に、文字・フォント・回転・配色の番号を入れる
                        filename = (
                            f"{class_id:06d}_{cp_text}_"
                            f"f{font_id:03d}_r{rotation_id:02d}_p{palette_id:02d}."
                            f"{file_format}"
                        )
                        out_path = class_dir / filename
                        image.save(out_path)
                        relpath = out_path.relative_to(output_dir).as_posix()
                        labels.writerow(
                            [
                                class_id,
                                char,
                                cp_text,
                                font_id,
                                face.name,
                                face.path.name,
                                face.index,
                                rotation,
                                palette_id,
                                palette.name,
                                relpath,
                            ]
                        )
                        generated += 1
                        if generated % 1000 == 0:
                            print(f"[INFO] generated: {generated:,}")

    # 実行の内容を summary.json に残す
    summary = {
        "dictionary": str(dictionary_path),
        "num_chars": len(chars),
        "font_faces": [
            {
                "font_id": i,
                "name": face.name,
                "file": face.path.name,
                "index": face.index,
            }
            for i, face in enumerate(faces)
        ],
        "image_size": image_size,
        "margin": margin,
        "rotations": rotations,
        "num_palettes": len(palettes),
        "file_format": file_format,
        "seed": seed,
        "position_jitter_px": jitter,
        "max_images_before_glyph_filter": possible,
        "generated_images": generated,
        "skipped_char_font_pairs": skipped,
    }
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"[DONE] images     : {generated:,}")
    print(f"[DONE] skipped    : {skipped:,} char/font pairs")
    print(f"[DONE] labels     : {labels_path}")
    print(f"[DONE] skipped csv: {skipped_path}")
    print(f"[DONE] summary    : {output_dir / 'summary.json'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, FileNotFoundError, FileExistsError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        raise SystemExit(2)
