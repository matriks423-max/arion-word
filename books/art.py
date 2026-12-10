"""Local anime pictures on the RTX 3050 (Animagine XL 4.0, OpenRAIL++: outputs may be sold). STYLE.md section 6.

Run in WSL:  ~/art-venv/bin/python books/art.py books/book01/plates.txt [name ...]
plates.txt lines:  name | seed | bw or color | scene tags
Writes <list dir>/plates/<name>.png (skips ones that exist; delete a file to redo it).
bw = print plate: monochrome manga, saved grayscale at 1520 px wide (300 dpi at ~5 in).
"""
import os, sys, torch
from diffusers import StableDiffusionXLPipeline

QUALITY = "masterpiece, high score, great score, absurdres"
STYLE = {"bw": "monochrome, greyscale, manga, screentone, ink lines, white background",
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
            name, seed, mode, scene = (x.strip() for x in line.split("|", 3))
            if (not only or name in only) and not os.path.exists(os.path.join(out_dir, name + ".png")):
                jobs.append((name, int(seed), mode, scene))
    if not jobs:
        return print("nothing to make")
    pipe = StableDiffusionXLPipeline.from_pretrained("cagliostrolab/animagine-xl-4.0", torch_dtype=torch.float16,
                                                     use_safetensors=True)
    pipe.enable_model_cpu_offload()  # 6 GB card: UNet and text encoders take turns on the GPU
    pipe.enable_vae_tiling()
    for name, seed, mode, scene in jobs:
        img = pipe(prompt=f"{scene}, {WORLD}, {STYLE[mode]}, {QUALITY}", negative_prompt=NEG,
                   width=1216, height=832, num_inference_steps=28, guidance_scale=5,
                   generator=torch.Generator("cpu").manual_seed(seed)).images[0]
        if mode == "bw":
            img = img.convert("L").resize((1520, 1040), resample=1)  # LANCZOS
        dst = os.path.join(out_dir, name + ".png")
        img.save(dst, dpi=(300, 300))
        print(dst, img.size, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], set(sys.argv[2:]))
