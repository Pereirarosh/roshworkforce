"""Export responsive WebP derivatives from the original photographs without upscaling."""

from pathlib import Path
import json
import sys

from PIL import Image, ImageOps

ASSETS = Path(__file__).with_name("rosh-site") / "assets"
ALTS = {
    "hero": "Two people talking at the entrance of a West London-style commercial building",
    "staffing": "Staffing coordinators discussing a shift brief at a distribution office",
    "security": "A security officer welcoming a visitor at a commercial reception",
    "facilities": "A facilities coordinator and building manager reviewing a tablet",
    "coverage": "Brick offices and industrial units beside a West London-style commercial street",
    "office": "Two workers crossing a light-filled commercial office lobby",
    "logistics": "Warehouse workers discussing a morning brief beside a marked aisle",
    "handover": "Two colleagues talking during a handover in a shared office",
    "hiring": "An employer and a recruitment colleague discussing a role at a table",
    "welcome": "A reception colleague welcoming a contractor at an office entrance",
    "workplace": "A coordinator taking notes while checking a shared workplace",
    "careers": "A candidate and recruiter talking during an interview"
}

def renditions(image, slug, widths):
    result = []
    for width in sorted({min(target,image.width) for target in widths}):
        height = round(width * image.height / image.width)
        resized = image if width == image.width else image.resize((width,height),Image.Resampling.LANCZOS)
        filename = f"{slug}-{width}.webp"
        resized.save(ASSETS / filename, "WEBP", quality=85, method=6)
        result.append({"file":filename,"width":width,"height":height})
    return result

def create_manifest(sources):
    if set(sources) != set(ALTS):
        raise ValueError(f"Expected 12 named sources. Missing: {set(ALTS) - set(sources)}")
    manifest = {}
    for name, source in sources.items():
        with Image.open(source) as original:
            image = ImageOps.exif_transpose(original).convert("RGB")
        widths = (560,960,1280,1600) if name=="hero" else (440,800,1280,1536) if name in {"staffing","security","facilities","coverage","handover","careers","hiring","welcome","workplace"} else (440,800)
        item = {"alt":ALTS[name],"original":[image.width,image.height],"variants":renditions(image,name+"-hd",widths)}
        if name=="hero":
            crop_w=min(round(image.width*.70),round(image.height*1.58))
            crop_h=round(crop_w/1.58)
            left=image.width-crop_w
            top=round((image.height-crop_h)*.45)
            crop=image.crop((left,top,left+crop_w,top+crop_h))
            item["mobile"]=renditions(crop,"hero-mobile-hd",(520,820,crop.width))
        manifest[name]=item
    (ASSETS / "photos.json").write_text(json.dumps(manifest, indent=2)+"\n",encoding="utf-8")

if __name__ == "__main__":
    create_manifest(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
