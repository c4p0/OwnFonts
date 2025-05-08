import os
import subprocess
from pathlib import Path
from PIL import Image

def run(cmd, check=True):
    print(f"Ejecutando: {cmd}")
    result = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and result.returncode != 0:
        raise RuntimeError(result.stderr.decode())
    return result

def alinear_imagenes(scan_paths, ref_paths, output_paths):
    for scan, ref, out in zip(scan_paths, ref_paths, output_paths):
        run(f"python3 png_bin_align.py -i {scan} -r {ref} -o {out}")

def preprocesar_imagen(path):
    tmp = "tmp.png"
    run(f"convert {path} -colorspace Gray -contrast-stretch 0x5% -threshold 60% -median 3 -despeckle {tmp}")
    os.replace(tmp, path)

    try:
        run(f"convert {path} -define connected-components:area-threshold=40 "
            f"-define connected-components:mean-color=true -connected-components 4 -threshold 50% {tmp}")
    except RuntimeError:
        run(f"convert {path} -morphology open square:2 -morphology close square:2 "
            f"-define morphology:compose=lighten -morphology Thicken '3x3:1,1,1 1,1,1 1,1,1' -threshold 50% {tmp}")
    os.replace(tmp, path)

    run(f"convert {path} -median 2 -morphology close square:1 {tmp}")
    os.replace(tmp, path)

def recortar_y_vectorizar():
    TILE_WIDTH, TILE_HEIGHT = 287, 390
    crop_cmds = [
        f"convert procesame1.png -crop {TILE_WIDTH}x{TILE_HEIGHT} +repage -scene 33 tile_%d.png",
        f"convert procesame2.png -crop {TILE_WIDTH}x{TILE_HEIGHT} +repage -scene 113 tile_%d.png",
        f"convert procesame3.png -crop {TILE_WIDTH}x{TILE_HEIGHT} +repage -scene 193 tile_%d.png"
    ]
    for cmd in crop_cmds:
        run(cmd)
    run("mogrify -crop 267x324+10+62 +repage tile_*.png")

    os.makedirs("svg", exist_ok=True)

    for i in range(33, 273):
        png = f"tile_{i}.png"
        pbm = f"{i}.pbm"
        svg = f"svg/{i}.svg"

        if not Path(png).exists():
            continue

        run(f"convert {png} -threshold 50% {pbm}", check=False)
        if not Path(pbm).exists() or Path(pbm).stat().st_size == 0:
            continue

        run(f"potrace {pbm} -s -a 1.5 -t 2 -O 0.3 -u 5 -o {svg}")
        os.remove(pbm)

    for f in Path("svg").glob("*.svg"):
        if f.stat().st_size == 0:
            f.unlink()

def generar_fuente(nombre_fuente):
    run(f"python3 numberSVG_to_fongorge.py {nombre_fuente}")
    fuente_ttf = f"{nombre_fuente}.ttf"
    if Path(fuente_ttf).exists():
        Path("public/fonts").mkdir(parents=True, exist_ok=True)
        Path(fuente_ttf).rename(f"public/fonts/{fuente_ttf}")
        print(f"🆗 Fuente generada: {fuente_ttf}")
        return fuente_ttf
    else:
        raise RuntimeError("❌ No se generó la fuente correctamente.")

def main(scan1, scan2, scan3, font_name):
    Path("svg").mkdir(exist_ok=True)
    for f in Path(".").glob("tile_*.png"):
        f.unlink()

    alinear_imagenes([scan1, scan2, scan3],
                     ["Plantilla_Ascii_01.png", "Plantilla_Ascii_02.png", "Plantilla_Ascii_03.png"],
                     ["resultado1.png", "resultado2.png", "resultado3.png"])

    for i in range(1, 4):
        src = f"resultado{i}.png"
        dst = f"procesame{i}.png"
        Path(dst).write_bytes(Path(src).read_bytes())
        preprocesar_imagen(dst)

    run("mogrify -shave 252x300 procesame1.png procesame2.png procesame3.png")
    recortar_y_vectorizar()
    ttf = generar_fuente(font_name)
    print(ttf)

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 5:
        print("Uso: script.py scan1.png scan2.png scan3.png NombreFuente")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
