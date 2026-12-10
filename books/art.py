"""Local anime pictures on the RTX 3050 (Animagine XL 4.0, OpenRAIL++: outputs may be sold). STYLE.md section 6.

Run in WSL:  ~/art-venv/bin/python books/art.py books/book01/plates.txt [name ...]
plates.txt lines:  name | seed | bw or color | face ref (books/refs/<ref>.png, or -) | scene tags
Face refs keep each character's look the same in every picture (IP-Adapter plus-face, owner 12-10).
Writes <list dir>/plates/<name>.png (skips ones that exist; delete a file to redo it).
bw = print plate: monochrome manga, saved grayscale at 1520 px wide (300 dpi at ~5 in).
"""
import os, sys, torch
from diffusers import StableDiffusionXLPipeline
from PIL import Image

QUALITY = "masterpiece, high score, great score, absurdres"
STYLE = {"bw": "monochrome, greyscale, manga, screentone, clean lineart, high contrast, sharp ink lines",
         "color": "anime coloring, detailed background, muted colors, dark blue and brick red palette"}
WORLD = "old hanseatic baltic town, 17th century northern europe, timber-framed houses, red brick gothic gables"
NEG = ("lowres, bad anatomy, bad hands, extra digits, fewer digits, missing fingers, text, signature, watermark, "
       "username, error, cropped, worst quality, low quality, low score, bad score, average score, blurry, "
       "japanese architecture, pagoda, kimono, katana, torii, modern clothes, car, electric light")


def main(lst, only):
    out_dir = os.path.join(os.path.dirname(lst), "plates")
    os.makedirs(out_dir, exist_ok=True)
    jobs = []
    for line in open(lst, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            name, seed, mode, ref, scene = (x.strip() for x in line.split("|", 4))
            if (not only or name in only) and not os.path.exists(os.path.join(out_dir, name + ".png")):
                jobs.append((name, int(seed), mode, ref, scene))
    if not jobs:
        return print("nothing to make")
    pipe = StableDiffusionXLPipeline.from_pretrained("cagliostrolab/animagine-xl-4.0", torch_dtype=torch.float16,
                                                     use_safetensors=True)
    pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", image_encoder_folder="models/image_encoder",
                         weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors")
    # fp8 weight storage: UNet 5.1 -> 2.6 GB, so UNet + face adapter fit the 6 GB card (computes in fp16)
    pipe.unet.enable_layerwise_casting(storage_dtype=torch.float8_e4m3fn, compute_dtype=torch.float16)
    pipe.enable_model_cpu_offload()  # 6 GB card: UNet and text encoders take turns on the GPU
    pipe.vae.enable_tiling()
    refs = os.path.join(os.path.dirname(os.path.abspath(__file__)), "refs")
    blank = Image.new("RGB", (512, 512), "white")
    for name, seed, mode, ref, scene in jobs:
        ref, _, scale = ref.partition("@")  # "kairo@0.45" = weaker face match, more room for the scene
        pipe.set_ip_adapter_scale(0.0 if ref == "-" else float(scale or 0.6))
        face = blank if ref == "-" else Image.open(os.path.join(refs, ref + ".png")).convert("RGB")
        img = pipe(prompt=f"{scene}, {WORLD}, {STYLE[mode]}, {QUALITY}", negative_prompt=NEG, ip_adapter_image=face,
                   width=1216, height=832, num_inference_steps=28, guidance_scale=5,
                   generator=torch.Generator("cpu").manual_seed(seed)).images[0]
        if mode == "bw":
            img = img.convert("L").resize((1520, 1040), resample=1)  # LANCZOS
        dst = os.path.join(out_dir, name + ".png")
        img.save(dst, dpi=(300, 300))
        print(dst, img.size, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], set(sys.argv[2:]))
