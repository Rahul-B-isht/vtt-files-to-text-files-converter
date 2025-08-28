import os
import re
import argparse

def vtt_to_text(vtt_content):
    """
    Cleans VTT subtitle content:
    - Removes WEBVTT header, timestamps, formatting
    - Keeps only the spoken text
    """
    lines = vtt_content.splitlines()
    text_lines = []
    for line in lines:
        if not line.strip():
            continue
        if line.startswith("WEBVTT") or "-->" in line:
            continue
        clean_line = re.sub(r"<[^>]+>", "", line).strip()
        if clean_line:
            text_lines.append(clean_line)
    return " ".join(text_lines)


def convert_all_vtt(folder, recursive=False):
    """
    Converts all .vtt files in folder (or recursively if requested).
    """
    folder = os.path.abspath(folder)
    print(f"Scanning folder: {folder} (recursive={recursive})")
    converted = 0
    if recursive:
        for root, _, files in os.walk(folder):
            for filename in files:
                if filename.lower().endswith(".vtt"):
                    vtt_path = os.path.join(root, filename)
                    txt_path = os.path.splitext(vtt_path)[0] + ".txt"
                    _convert_file(vtt_path, txt_path)
                    print(f"Converted: {vtt_path} → {txt_path}")
                    converted += 1
    else:
        try:
            files = os.listdir(folder)
        except FileNotFoundError:
            print("Folder not found:", folder)
            return
        for filename in files:
            if filename.lower().endswith(".vtt"):
                vtt_path = os.path.join(folder, filename)
                txt_path = os.path.splitext(vtt_path)[0] + ".txt"
                _convert_file(vtt_path, txt_path)
                print(f"Converted: {vtt_path} → {txt_path}")
                converted += 1

    if converted == 0:
        print("⚠️ No .vtt files found.")
    else:
        print(f"Done. Converted {converted} file(s).")


def _convert_file(vtt_path, txt_path):
    # Robust file reading to avoid Unicode crashes on messy files
    with open(vtt_path, "r", encoding="utf-8", errors="replace") as f:
        vtt_content = f.read()
    text = vtt_to_text(vtt_content)
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert .vtt files to .txt")
    parser.add_argument("folder", nargs="?", default=None,
                        help="Folder to scan. If omitted, uses script directory.")
    parser.add_argument("-r", "--recursive", action="store_true",
                        help="Search subfolders recursively.")
    args = parser.parse_args()

    # default: script directory (so running from other CWD still works)
    if args.folder:
        target_folder = args.folder
    else:
        # __file__ is available when script is run as a file; fallback to cwd otherwise
        script_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
        target_folder = script_dir

    convert_all_vtt(target_folder, recursive=args.recursive)
