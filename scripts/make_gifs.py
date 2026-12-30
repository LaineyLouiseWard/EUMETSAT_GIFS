"""Make GIFs and MP4s from rendered frames.  Usage: python scripts/make_gifs.py <storm|--all>"""

import sys
import imageio.v2 as imageio
from storms import STORMS, PRODUCTS, CROPS, ROOT

FPS = 6


def make_outputs_for_storm(key):
    renders = ROOT / "renders" / key
    gif_dir = ROOT / "outputs" / key / "gifs"
    mp4_dir = ROOT / "outputs" / key / "mp4s"
    gif_dir.mkdir(parents=True, exist_ok=True)
    mp4_dir.mkdir(parents=True, exist_ok=True)

    for product in PRODUCTS:
        for crop in CROPS:
            frame_dir = renders / product / crop
            frames = sorted(frame_dir.glob(f"{product}_{crop}_*.png"))
            print(f"[{key}] {product}/{crop}: {len(frames)} frames")

            if not frames:
                continue

            images = [imageio.imread(fn) for fn in frames]
            basename = f"{key}_{product}_{crop}"

            gif_path = gif_dir / f"{basename}.gif"
            imageio.mimsave(gif_path, images, fps=FPS, loop=0)
            print(f"  -> {gif_path}")

            mp4_path = mp4_dir / f"{basename}.mp4"
            h, w = images[0].shape[:2]
            h_even, w_even = h - h % 2, w - w % 2
            with imageio.get_writer(
                str(mp4_path),
                fps=FPS,
                codec="libx264",
                pixelformat="yuv420p",
                output_params=["-crf", "23"],
            ) as writer:
                for img in images:
                    writer.append_data(img[:h_even, :w_even])
            print(f"  -> {mp4_path}")

    print(f"[{key}] Done")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python scripts/make_gifs.py <{'|'.join(STORMS)}|--all>")
        sys.exit(1)

    keys = list(STORMS) if sys.argv[1] == "--all" else [sys.argv[1]]
    for key in keys:
        if key not in STORMS:
            print(f"Unknown storm: {key}. Choose from: {', '.join(STORMS)}")
            sys.exit(1)
        make_outputs_for_storm(key)
