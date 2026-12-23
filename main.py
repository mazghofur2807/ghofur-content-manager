import argparse
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from office.manager import Manager
from office.employees import LIMITS

ap = argparse.ArgumentParser(description="Kantor Agent AI untuk upload sosmed")
ap.add_argument("--topic", required=True, help="Topik konten")
ap.add_argument("--brand", default="Brand Saya")
ap.add_argument("--platforms", default="instagram,facebook,linkedin,x",
                help=f"Pilihan: {','.join(LIMITS)}")
ap.add_argument("--publish", action="store_true",
                help="Upload sungguhan. Tanpa flag ini = dry-run (aman).")
a = ap.parse_args()

plats = [p.strip().lower() for p in a.platforms.split(",") if p.strip()]
bad = [p for p in plats if p not in LIMITS]
if bad:
    raise SystemExit(f"Platform tidak dikenal: {bad}")
Manager().run(a.topic, a.brand, plats, dry_run=not a.publish)
