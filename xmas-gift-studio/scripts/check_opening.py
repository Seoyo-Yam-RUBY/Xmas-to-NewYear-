"""Extract frames 217–240 in reading order from the original 312-frame edit."""
import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".png" or args.output.exists():
        parser.error("请指定一个尚不存在的 PNG 文件")
    stream = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,nb_frames,avg_frame_rate",
        "-of", "json", str(args.video.resolve())
    ]))["streams"][0]
    if (stream.get("nb_frames") != "312" or
            Fraction(stream["avg_frame_rate"]) != Fraction(30000, 1001) or
            stream["width"] * 774 != stream["height"] * 584):
        parser.error("视频时基、长度或构图不同，请重新定位开盒帧及盒面。")
    filters = (r"select=between(n\,217\,240),scale=1752:2322,"
               "crop=516:336:468:1638,scale=344:224,"
               "tile=4x6:padding=3:color=white")
    subprocess.run(["ffmpeg", "-n", "-v", "error", "-i", str(args.video.resolve()),
                    "-vf", filters, "-frames:v", "1", str(args.output.resolve())], check=True)
    print("第 217–240 帧（从 0 开始），每行 4 帧，按行从左至右。")

if __name__ == "__main__":
    main()
