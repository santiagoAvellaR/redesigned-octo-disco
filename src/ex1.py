import numpy as np
import matplotlib.pyplot as plt
import os

# parameters
H, W = 256, 256
r = 70          # radius
d = 45          # distance centre_image --> centre_disque
x0, y0 = 128, 128  # centre image

# angles (rad) : red = +pi/6, green = pi - pi/6, blue = 3 * pi/2
angles = {
    'r': np.pi/6,
    'g': np.pi - np.pi/6,
    'b': 3*np.pi/2
}

# calculate the centers
centers = {}
for k, ang in angles.items():
    xc = x0 + d * np.cos(ang)
    yc = y0 + d * np.sin(ang)
    centers[k] = (xc, yc)

print("Centres (xc, yc) :", centers)

# grill
x = np.arange(W)
y = np.arange(H)
xx, yy = np.meshgrid(x, y) # xx 'i' coordenates, yy 'j' coordenates

# mask function
def circle_mask(xc, yc, radius):
    D = np.sqrt((xx - xc) ** 2 + (yy - yc) ** 2)
    M = np.zeros((H, W), dtype=np.uint8)
    M[D <= radius] = 255
    return M

# create the channels
R = circle_mask(*centers['r'], r)
G = circle_mask(*centers['g'], r)
B = circle_mask(*centers['b'], r)

# stack/reagroup the colours
I = np.dstack((R, G, B))

# print and save
os.makedirs('./results', exist_ok=True)
plt.figure(figsize=(5,5))
plt.imshow(I)
plt.title('Synthèse additive — 3 disques RGB')
plt.axis('off')
plt.savefig('./results/ex1_synthesis.png', bbox_inches='tight', dpi=150)
plt.show()