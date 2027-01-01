from PIL import Image, ImageDraw, ImageFont
import pathlib
P=pathlib.Path(r"E:\real_croatia_overhaul\assets_raw\photos")
names=["priroda/plitvicka_jezera_1.jpg","priroda/plitvicka_jezera_2.jpg","priroda/plitvicka_jezera_3.jpg","priroda/krka_1.jpg","priroda/krka_2.jpg","more_otoci/brac_zlatni_rat_1.jpg","more_otoci/brac_zlatni_rat_2.jpg","more_otoci/brac_zlatni_rat_3.jpg","more_otoci/hvar_grad_1.jpg","more_otoci/hvar_grad_2.jpg","more_otoci/korcula_stari_grad_1.jpg","more_otoci/makarska_1.jpg","gradovi/zadar_pozdrav_suncu_1.jpg","gradovi/dubrovnik_panorama_1.jpg","gradovi/dubrovnik_panorama_2.jpg","gradovi/dubrovnik_panorama_3.jpg","gradovi/dubrovnik_stari_grad_1.jpg","gradovi/dubrovnik_zidine_1.jpg","gradovi/split_riva_1.jpg","gradovi/split_panorama_1.jpg","gradovi/zagreb_panorama_2.jpg","gradovi/zagreb_katedrala_1.jpg","gradovi/rijeka_panorama_1.jpg","gradovi/pula_arena_1.jpg"]
font=ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf",15)
cols,cw,ch=4,480,300
rows=(len(names)+cols-1)//cols
sheet=Image.new("RGB",(cols*cw,rows*ch),(30,30,30)); d=ImageDraw.Draw(sheet)
for i,n in enumerate(names):
    im=Image.open(P/n).convert("RGB"); sz=im.size
    im.thumbnail((cw-12,ch-36),Image.LANCZOS)
    x,y=(i%cols)*cw,(i//cols)*ch
    sheet.paste(im,(x+(cw-im.width)//2,y+4+(ch-36-im.height)//2))
    d.text((x+6,y+ch-24),f"{n} {sz[0]}x{sz[1]}",fill=(255,220,0),font=font)
sheet.save(r"E:\real_croatia_overhaul\build\preview_billboards\photos_sheet.png"); print(sheet.size)
