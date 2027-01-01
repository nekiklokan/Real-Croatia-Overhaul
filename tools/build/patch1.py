import re, pathlib
p=pathlib.Path(r"E:\real_croatia_overhaul\build\make_billboards.py")
s=p.read_text(encoding="utf-8")

def rep(old,new,count=1):
    global s
    assert s.count(old)>=1, f"NOT FOUND: {old[:80]}"
    s=s.replace(old,new,count)

# 1 croatia_airlines_bb1 bigger logo
rep('bg="F2F6FB", bg2="E1EBF6", logo="telekom_energija_posta/croatia_airlines.png",\n          headline="VAŠA VEZA\\nS HRVATSKOM."',
    'bg="F2F6FB", bg2="E1EBF6", logo="telekom_energija_posta/croatia_airlines.png", logo_pad=0.07,\n          headline="VAŠA VEZA\\nS HRVATSKOM."')

# 2 croatia_airlines_bb2 photo
old='''          overlays=[dict(box=(0, 0, 0.66, 1), color="000000", a0=232, a1=0, dir="left"),
                    dict(box=(0, 0.70, 1, 1), color="000000", a0=170, a1=0, dir="bottom")],
          headline="LETITE U\\nHRVATSKU.", head_box=(0.05, 0.085, 0.62, 0.56),
          sub="Izravni letovi iz Zagreba, Splita i Dubrovnika", sub_box=(0.05, 0.585, 0.75, 0.67), sub_fg="FFFFFF",
          logo_card=dict(logo="telekom_energija_posta/croatia_airlines.png", box=(0.05, 0.725, 0.33, 0.855), pad=0.14),'''
new='''          overlays=[dict(box=(0, 0, 0.66, 1), color="000000", a0=242, a1=70, dir="left"),
                    dict(box=(0.66, 0, 1, 1), color="000000", a0=70, a1=0, dir="left"),
                    dict(box=(0, 0.68, 1, 1), color="000000", a0=150, a1=0, dir="bottom")],
          headline="LETITE U\\nHRVATSKU.", head_box=(0.05, 0.075, 0.61, 0.53),
          sub="Izravni letovi iz Zagreba,\\nSplita i Dubrovnika", sub_box=(0.05, 0.555, 0.60, 0.70), sub_fg="FFFFFF",
          logo_card=dict(logo="telekom_energija_posta/croatia_airlines.png", box=(0.05, 0.73, 0.33, 0.865), pad=0.14),'''
rep(old,new)

# 3 rimac: white tinted logo directly on black
rep('bg="121418", bg2="050608", logo="auto/rimac_automobili.png",\n          headline="NEVERA."',
    'bg="121418", bg2="050608", card=False, logo="auto/rimac_automobili.png", logo_tint="FFFFFF", logo_pad=0.04,\n          headline="NEVERA."')

# 4 htz plitvice
old='''          overlays=[dict(box=(0, 0, 0.72, 1), color="000000", a0=228, a1=0, dir="left"),
                    dict(box=(0, 0.78, 1, 1), color="000000", a0=130, a1=0, dir="bottom")],
          headline="HRVATSKA.\\nPUNIJA ŽIVOTA.", head_box=(0.05, 0.13, 0.68, 0.65), head_step=1.02,
          sub="Croatia Full of Life • www.croatia.hr", sub_box=(0.05, 0.69, 0.68, 0.78), sub_fg="FFD84D",
          htz_mark=(0.05, 0.855, 0.44, 0.945)),'''
new='''          overlays=[dict(box=(0, 0, 0.70, 1), color="000000", a0=244, a1=85, dir="left"),
                    dict(box=(0.70, 0, 1, 1), color="000000", a0=85, a1=0, dir="left"),
                    dict(box=(0, 0.76, 1, 1), color="000000", a0=150, a1=0, dir="bottom")],
          headline="HRVATSKA.\\nPUNIJA ŽIVOTA.", head_box=(0.05, 0.115, 0.68, 0.635), head_step=1.02,
          sub="Croatia Full of Life\\nwww.croatia.hr", sub_box=(0.05, 0.665, 0.56, 0.80), sub_fg="FFD84D",
          htz_mark=(0.05, 0.855, 0.44, 0.945)),'''
rep(old,new)

# 5 htz zlatni rat
old='''          overlays=[dict(box=(0, 0, 0.70, 1), color="000000", a0=230, a1=0, dir="left"),
                    dict(box=(0, 0.78, 1, 1), color="000000", a0=120, a1=0, dir="bottom")],
          headline="ZLATNI RAT.\\nODMOR IZ SNOVA.", head_box=(0.05, 0.13, 0.65, 0.65), head_step=1.02,
          sub="Brač • Hrvatska • Croatia Full of Life", sub_box=(0.05, 0.69, 0.65, 0.78), sub_fg="FFD84D",
          htz_mark=(0.05, 0.855, 0.44, 0.945)),'''
new='''          overlays=[dict(box=(0, 0, 0.70, 1), color="000000", a0=244, a1=95, dir="left"),
                    dict(box=(0.70, 0, 1, 1), color="000000", a0=95, a1=0, dir="left"),
                    dict(box=(0, 0.76, 1, 1), color="000000", a0=140, a1=0, dir="bottom")],
          headline="ZLATNI RAT.\\nODMOR IZ SNOVA.", head_box=(0.05, 0.115, 0.66, 0.635), head_step=1.02,
          sub="Brač • Hrvatska\\nCroatia Full of Life", sub_box=(0.05, 0.665, 0.56, 0.80), sub_fg="FFD84D",
          htz_mark=(0.05, 0.855, 0.44, 0.945)),'''
rep(old,new)

# 6 htz dubrovnik
old='''          overlays=[dict(box=(0, 0, 0.72, 1), color="000000", a0=230, a1=0, dir="left"),
                    dict(box=(0, 0.78, 1, 1), color="000000", a0=120, a1=0, dir="bottom")],
          headline="DUBROVNIK.\\nGRAD KOJI OČARAVA.", head_box=(0.05, 0.13, 0.67, 0.65), head_step=1.02,
          sub="Dubrovačke zidine • Croatia Full of Life", sub_box=(0.05, 0.69, 0.67, 0.78), sub_fg="FFD84D",
          htz_mark=(0.05, 0.855, 0.44, 0.945)),'''
new='''          overlays=[dict(box=(0, 0, 0.70, 1), color="000000", a0=244, a1=95, dir="left"),
                    dict(box=(0.70, 0, 1, 1), color="000000", a0=95, a1=0, dir="left"),
                    dict(box=(0, 0.76, 1, 1), color="000000", a0=140, a1=0, dir="bottom")],
          headline="DUBROVNIK.\\nGRAD KOJI OČARAVA.", head_box=(0.05, 0.115, 0.67, 0.635), head_step=1.02,
          sub="Dubrovačke zidine\\nCroatia Full of Life", sub_box=(0.05, 0.665, 0.56, 0.80), sub_fg="FFD84D",
          htz_mark=(0.05, 0.855, 0.44, 0.945)),'''
rep(old,new)

# 7 crveni kriz bigger logo
rep('bg="1E1E1E", bg2="0C0C0C", logo="ostalo/hrvatski_crveni_kriz.svg",',
    'bg="1E1E1E", bg2="0C0C0C", logo="ostalo/hrvatski_crveni_kriz.svg", logo_pad=0.06,')

# 8 hvar road bb
old='''          overlays=[dict(box=(0, 0, 0.70, 1), color="000000", a0=228, a1=0, dir="left")],
          headline="ODMOR POČINJE\\nOVDJE.", head_box=(0.05, 0.10, 0.68, 0.57), head_step=1.03,
          sub="Hrvatska • Croatia Full of Life", sub_box=(0.05, 0.61, 0.68, 0.72), sub_fg="FFD84D",
          htz_mark=(0.05, 0.77, 0.46, 0.92)),'''
new='''          overlays=[dict(box=(0, 0, 0.66, 1), color="000000", a0=240, a1=80, dir="left"),
                    dict(box=(0.66, 0, 1, 1), color="000000", a0=80, a1=0, dir="left")],
          headline="ODMOR POČINJE\\nOVDJE.", head_box=(0.05, 0.085, 0.64, 0.555), head_step=1.03,
          sub="Hrvatska\\nCroatia Full of Life", sub_box=(0.05, 0.575, 0.52, 0.745), sub_fg="FFD84D",
          htz_mark=(0.05, 0.775, 0.44, 0.925)),'''
rep(old,new)

# 9 gavrilovic button: coloured logo on white card
old='''    paste_logo(canvas, load_logo("hrana_pice/gavrilovic_boja_3.png"), (W * 0.09, H * 0.185, W * 0.91, H * 0.655), pad=0.0)
    draw_text(canvas, "Mesne prerađevine od 1690.", (W * 0.06, H * 0.665, W * 0.94, H * 0.76), font=F_BOLD, color=hx("5A1A1A"),
              align="center", valign="middle")'''
new='''    rounded_card(canvas, (W * 0.09, H * 0.185, W * 0.91, H * 0.655), fill=(255, 255, 255), radius=int(H * 0.045))
    paste_logo(canvas, load_logo("hrana_pice/gavrilovic_boja_2.png"), (W * 0.09, H * 0.185, W * 0.91, H * 0.655), pad=0.07)
    draw_text(canvas, "Mesne prerađevine od 1690.", (W * 0.06, H * 0.665, W * 0.94, H * 0.76), font=F_BOLD, color=hx("5A1A1A"),
              align="center", valign="middle")'''
rep(old,new)

# 10 band margins >= 0.045
s=s.replace('_band(canvas, W, H, 0.84, 1.0, hx("E30613"), "CROATIA OSIGURANJE • CROATIA.HR", (255, 255, 255), F_BOLD, margin=0.035)',
            '_band(canvas, W, H, 0.84, 1.0, hx("E30613"), "CROATIA OSIGURANJE • CROATIA.HR", (255, 255, 255), F_BOLD, margin=0.045)')
s=s.replace('_band(canvas, W, H, 0.82, 1.0, red, "GAVRILOVIĆ • GAVRILOVIC.HR", (255, 255, 255), F_BOLD, margin=0.045)',
            '_band(canvas, W, H, 0.82, 1.0, red, "GAVRILOVIĆ • GAVRILOVIC.HR", (255, 255, 255), F_BOLD, margin=0.05)')
s=s.replace('_band(canvas, W, H, 0.885, 1.0, hx("101A33"), sp["footer"], (255, 255, 255), F_BOLD, margin=0.04)',
            '_band(canvas, W, H, 0.885, 1.0, hx("101A33"), sp["footer"], (255, 255, 255), F_BOLD, margin=0.05)')
p.write_text(s,encoding="utf-8")
print("ok")
