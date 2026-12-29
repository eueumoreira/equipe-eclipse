"""Gera o ícone da Equipe Eclipse (lua eclipsando o sol) em PNG 1024x1024.

Rodado no CI antes do `tauri icon`, que converte pros formatos do Windows.
"""
from PIL import Image, ImageDraw

TAM = 1024
img = Image.new("RGBA", (TAM, TAM), (11, 6, 20, 255))  # fundo escuro profundo
d = ImageDraw.Draw(img, "RGBA")
cx = cy = TAM // 2

# Coroa solar: halos dourados
for raio, alfa in [(430, 40), (395, 70), (365, 110)]:
    d.ellipse([cx - raio, cy - raio, cx + raio, cy + raio],
              fill=(245, 197, 66, alfa))
# Sol
d.ellipse([cx - 340, cy - 340, cx + 340, cy + 340], fill=(245, 170, 40, 255))
d.ellipse([cx - 340, cy - 340, cx + 340, cy + 340],
          outline=(255, 220, 120, 255), width=10)
# Lua na frente (eclipse), levemente deslocada
lx, ly, lr = cx - 60, cy - 40, 300
d.ellipse([lx - lr, ly - lr, lx + lr, ly + lr], fill=(16, 10, 32, 255))
d.ellipse([lx - lr, ly - lr, lx + lr, ly + lr],
          outline=(120, 80, 200, 255), width=8)

img.save("desktop/icone.png")
print("icone gerado: desktop/icone.png")
