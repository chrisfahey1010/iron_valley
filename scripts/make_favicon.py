from PIL import Image
src = Image.open('public/textures/usa_flag.png').convert('RGBA')
for s in (16, 32, 48):
    src.resize((s, s), Image.LANCZOS).save(f'public/favicon/favicon-{s}.png')
src.resize((180, 180), Image.LANCZOS).save('public/favicon/apple-touch-icon.png')
# favicon.ico with multiple sizes
imgs = [src.resize((s, s), Image.LANCZOS) for s in (16, 32, 48)]
imgs[0].save('public/favicon/favicon.ico', sizes=[(16,16),(32,32),(48,48)], append_images=imgs[1:])
print('done')
