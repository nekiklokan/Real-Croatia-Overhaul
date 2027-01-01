from PIL import Image, ImageDraw, ImageFont
import pathlib
fonts=[("ariblk.ttf","Arial Black"),("arialbd.ttf","Arial Bold"),("segoeuib.ttf","Segoe UI Bold"),("seguibl.ttf","Segoe UI Black"),("impact.ttf","Impact"),("bahnschrift.ttf","Bahnschrift"),("verdanab.ttf","Verdana Bold"),("trebucbd.ttf","Trebuchet Bold"),("tahomabd.ttf","Tahoma Bold"),("framd.ttf","Franklin Gothic"),("georgiab.ttf","Georgia Bold")]
im=Image.new("RGB",(1500,len(fonts)*70),(255,255,255)); d=ImageDraw.Draw(im)
t="ČĆŠŽĐ čćšžđ – • OŽUJSKO 1.914 KS • 0–100 KM/H"
for i,(f,n) in enumerate(fonts):
    ft=ImageFont.truetype(r"C:\Windows\Fonts\\"+f,40)
    d.text((10,i*70+8),f"{n}: {t}",font=ft,fill=(0,0,0))
im.save(r"E:\real_croatia_overhaul\build\preview_billboards\fonttest.png")
# sample brand colors
import sys
sys.path.insert(0,r"E:\real_croatia_overhaul\build")
import rco_tex, numpy as np
for c in ["banke/otp_banka_2.png","banke/addiko_bank_2.png","banke/pbz.png","banke/raiffeisen.png","hrana_pice/cedevita.png","hrana_pice/zvijezda.png","hrana_pice/vindija.png","trgovine/spar_hrvatska.png","trgovine/studenac.svg","telekom_energija_posta/telemach_hrvatska.svg","hrana_pice/ledo_2.png","hrana_pice/dukat.png"]:
    lg=np.asarray(rco_tex.load_logo(c).convert("RGBA")); a=lg[:,:,3]>128; px=lg[a][:,:3]
    # most saturated common color
    sat=px.max(axis=1)-px.min(axis=1)
    top=px[sat>60]
    if len(top): 
        from collections import Counter
        q=[tuple((v//16*16)) for v in top]
        print(c, Counter(q).most_common(3))
