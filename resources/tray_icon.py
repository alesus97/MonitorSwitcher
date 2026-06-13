from PIL import Image, ImageDraw


def create_tray_icon():
    img = Image.new('RGBA', (64, 64))
    d = ImageDraw.Draw(img)
    d.rectangle((8, 8, 56, 56), fill=(37, 99, 235))
    d.text((24, 20), 'M', fill='white')
    return img
