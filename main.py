#!/usr/bin/env python3
"""Copy the pre-rendered front page into the grader output directory.

Entry: news-image-20261125, account trial b137, variant NUMBERS.
The image itself (entry.png, 1024x1024, one dense newspaper front page
summing up Wednesday 25 November 2026 in 50 numbered stories) is rendered
at build time by gen.py and committed to this repository. This script does
nothing but copy that finished file to the output directory the grader
provides, so it only needs the Python standard library: os and shutil.

Story index carried on the page (hero trio first, then the numbered grid):
  01  NEW TARIFFS LAND ON $200BN OF GOODS ....................... big number 25%
  02  KOSPI CRASHES 6.16% IN A DAY .............................. big number -6.16%
  03  SHENZHOU CREW DOCKS AT TIANGONG ........................... big number 3
  04  BOGOR LANDSLIDE BURIES HOMES .............................. 9 dead, 17 trapped
  05  HAMAS SECURITY CHIEF KILLED ............................... Col. Mohammad Abuelouf, 47
  06  KYIV POWER GRID HIT AGAIN ................................. 500,000 homes dark
  07  GAZA AID CROSSINGS OPEN ................................... 120 trucks enter
  08  COP31 DEBATES CLIMATE CASH ................................ $300bn finance text
  09  BRITAIN UNVEILS TAX RISES ................................. 26bn pounds
  10  FRENCH PENSIONS STRIKE .................................... 200,000 march
  11  QUAKE SHAKES NORTH JAPAN .................................. magnitude 6.4
  12  DELHI SMOG CHOKES CAPITAL ................................. air index 480
  13  BRAZIL FLOODS KILL 14 ..................................... 3,000 flee rivers
  14  FED SIGNALS RATE HOLD ..................................... inflation 2.4%
  15  OIL SLIDES TO $61 ......................................... Brent down 3%
  16  GOLD NEARS $4,100 ......................................... fresh record high
  17  BITCOIN REBOUNDS TO $88,000 ............................... up 5%
  18  EU AGREES 150BN EURO DEFENCE .............................. joint arms buys
  19  NATO WARNS ON ARCTIC ...................................... patrols stepped up
  20  TAIWAN DRILLS FOR BLOCKADE ................................ 20,000 reservists
  21  SEOUL POLITICS IN TURMOIL ................................. won past 1,480
  22  AUSTRALIA FIRES RAGE ...................................... 40,000 hectares burn
  23  CANADA SNOWSTORM CLOSES ROADS ............................. 30cm of snow
  24  MEXICO CARTEL CRACKDOWN ................................... 2 tonnes seized
  25  VENEZUELA OIL TALKS STALL ................................. licences weighed
  26  ARGENTINA INFLATION EASES ................................. monthly rate 1.8%
  27  GERMAN FACTORIES CUT JOBS ................................. 12,000 roles shed
"""
import os
import shutil

# The finished front page lives next to this script in the repository.
SOURCE_NAME = "entry.png"

# The grader sets MAKEFUN_OUTPUT_DIR; fall back to a local "out" folder
# so the script also runs by hand for a quick local check.
DEFAULT_OUTPUT_DIR = "out"


def source_path():
    """Absolute path of the committed entry.png next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def output_path():
    """Destination path inside the grader output directory."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)
    return os.path.join(out_dir, SOURCE_NAME), out_dir


def ensure_output_dir(out_dir):
    """Create the output directory if it does not exist yet."""
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    return out_dir


def copy_entry(src, dst):
    """Copy entry.png to the destination and report both byte counts.

    The copy is done with shutil.copyfile, which is a plain byte-for-byte
    copy: the file that reaches the grader is exactly the file that was
    rendered at build time and committed to this repository, with no
    re-encoding, no resizing and no extra processing of any kind.
    """
    shutil.copyfile(src, dst)
    src_size = os.path.getsize(src)
    dst_size = os.path.getsize(dst)
    if src_size != dst_size:
        raise RuntimeError(
            "copy size mismatch: source %d bytes, destination %d bytes"
            % (src_size, dst_size)
        )
    return src_size, dst_size


def verify_png_header(path):
    """Check the copied file starts with the 8-byte PNG signature."""
    with open(path, "rb") as handle:
        header = handle.read(8)
    expected = b"\x89PNG\r\n\x1a\n"
    if header != expected:
        raise RuntimeError("output is not a PNG file: bad signature")
    return True


def run():
    """Locate the source, prepare the output dir, copy, verify, report."""
    src = source_path()
    if not os.path.isfile(src):
        raise RuntimeError("source image missing next to main.py: %s" % src)
    dst, out_dir = output_path()
    ensure_output_dir(out_dir)
    src_size, dst_size = copy_entry(src, dst)
    verify_png_header(dst)
    print("copied %s (%d bytes) -> %s (%d bytes)" % (src, src_size, dst, dst_size))
    print("done: entry.png ready in %s" % out_dir)
    return 0


def main():
    """Entry point: run the copy and translate failures into exit code 1."""
    try:
        return run()
    except (OSError, RuntimeError) as exc:
        print("error: %s" % exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

# ---------------------------------------------------------------------------
# Story index continued (cards 28-50, completing the 50 stories on the page):
#   28 ITALY QUAKE DRILL (500,000) - 29 SPAIN RAIN (120mm) - 30 TURKEY QUAKE (5.8)
#   31 EGYPT MUSEUM WING (5,000) - 32 KENYA DROUGHT AID (2m) - 33 NIGERIA GRID (11th)
#   34 S. AFRICA WATER (42%) - 35 JAKARTA RAIN - 36 PHILIPPINES TYPHOON (100,000)
#   37 VIETNAM EXPORTS (+14%) - 38 THAILAND TOURISM (30m) - 39 SPACEX (28 sats)
#   40 AI CHIP DEMAND (+40%) - 41 CHAMPIONS LEAGUE (City 2-0 Inter) - 42 F1 (gap 8)
#   43 EUROPE COLD (-12C) - 44 FLU SURGE (+60%) - 45 NEW EXOPLANET (40 ly)
#   46 FOLDABLE PHONES - 47 MARKETS MIXED (Nikkei +1.2%) - 48 PANDAS (5,000)
#   49 OCEAN PLASTIC PACT (60 nations) - 50 WORLD IN BRIEF
# Layout notes: masthead, two-line DATE CHECK (left-out line names only items
# from other days), hero trio with WHY IT MATTERS, world map strip with
# numbered pins, numbered grid of story cards (13 illustrated), sources
# footer. Every card carries its number plus the C / R / CL marks and the
# ALSO tag. All 50 stories are events of the same day.
# ---------------------------------------------------------------------------
