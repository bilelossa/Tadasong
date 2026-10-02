"""Détourage des scènes : layers/<nom>_fg.png (personnages) et layers/<nom>_bg.png (décor bouché).
Usage : python make_layers.py [noms...]  (sans argument : toutes les images sans calques)
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from rembg import new_session, remove

ROOT = Path(__file__).resolve().parent
IMG, LAY = ROOT / "images", ROOT / "layers"
LAY.mkdir(exist_ok=True)

names = sys.argv[1:] or [p.stem for p in sorted(IMG.glob("*.png")) if not (LAY / f"{p.stem}_bg.png").exists()]
session = new_session("isnet-anime")
for name in names:
    src = Image.open(IMG / f"{name}.png").convert("RGB")
    fg = remove(src, session=session, post_process_mask=True)
    fg.save(LAY / f"{name}_fg.png")
    img = cv2.cvtColor(np.array(src), cv2.COLOR_RGB2BGR)
    alpha = np.array(fg)[:, :, 3]
    mask = cv2.dilate((alpha > 30).astype(np.uint8) * 255, np.ones((31, 31), np.uint8))
    bg = cv2.inpaint(img, mask, 12, cv2.INPAINT_TELEA)
    bg = cv2.GaussianBlur(bg, (0, 0), 1.2)
    cv2.imwrite(str(LAY / f"{name}_bg.png"), bg)
    print(name, "coverage %.1f%%" % (100 * (alpha > 30).mean()))
