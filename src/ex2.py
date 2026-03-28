import numpy as np
import matplotlib.pyplot as plt
from skimage import data
from pathlib import Path

# Dossier de sauvegarde des résultats
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)

def save_current_figure(filename):
    plt.savefig(RESULTS_DIR / filename, dpi=300, bbox_inches="tight")

# 1. Charger les deux images et afficher
Ivis = data.chelsea()
Isecret = data.page()

print("shape, dtype, min, max")
print("Chelsea :", Ivis.shape, Ivis.dtype, Ivis.min(), Ivis.max())
print("Page    :", Isecret.shape, Isecret.dtype, Isecret.min(), Isecret.max())

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].imshow(Ivis)
axes[0].set_title("Chelsea")
axes[0].axis("off")

axes[1].imshow(Isecret, cmap='gray')
axes[1].set_title("Page")
axes[1].axis("off")

plt.tight_layout()
save_current_figure("01_images_originales.png")
plt.show()


# 2. Visualiser indépendamment les trois composantes Rouge, Vert, Bleu de l’image « chelsea »,
#    comme des images en niveaux de gris (1 seul canal).
R = Ivis[:, :, 0]
G = Ivis[:, :, 1]
B = Ivis[:, :, 2]

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
axes[0].imshow(R, cmap='gray')
axes[0].set_title("Canal Rouge")
axes[1].imshow(G, cmap='gray')
axes[1].set_title("Canal Vert")
axes[2].imshow(B, cmap='gray')
axes[2].set_title("Canal Bleu")

for ax in axes:
    ax.axis("off")

plt.tight_layout()
save_current_figure("02_canaux_rgb.png")
plt.show()


# 3. Sur quelle composante les intensités sont-elles les plus élevées ? C’est à priori la composante où
#    l’on pourrait cacher les données de l’image « page » avec l’impact le moins visible.
print("Moyenne R :", R.mean())
print("Moyenne G :", G.mean())
print("Moyenne B :", B.mean())


# 4. Ajouter une bordure blanche (=255) dans l’image « page » de telle sorte à ce qu’elle soit aux
#    mêmes dimensions que « chelsea » (agrandir le canevas), comme dans la Figure 3.
H, W, _ = Ivis.shape
Hs, Ws = Isecret.shape

Isecret2 = np.full((H, W), 255, dtype=np.uint8)

y0 = (H - Hs) // 2
x0 = (W - Ws) // 2

Isecret2[y0:y0+Hs, x0:x0+Ws] = Isecret

plt.figure(figsize=(8, 4))
plt.imshow(Isecret2, cmap='gray')
plt.title("Page avec canevas étendu")
plt.axis("off")
save_current_figure("04_page_etendue.png")
plt.show()


# 5. Inverser les intensités des pixels de l’image « page » ainsi étendue, comme dans la Figure 4.
Isecret_inv = 255 - Isecret2

plt.figure(figsize=(8, 4))
plt.imshow(Isecret_inv, cmap='gray')
plt.title("Page inversée")
plt.axis("off")
save_current_figure("05_page_inversee.png")
plt.show()


# 6. Créer un nouveau canal dont chaque valeur est la valeur maximale entre le canal rouge de
#    « chelsea » et l’image « page » aux intensités inversées.
#    Afficher le canal résultat.
newR_max = np.maximum(R, Isecret_inv)

plt.figure(figsize=(8, 4))
plt.imshow(newR_max, cmap='gray')
plt.title("max(Rouge Chelsea, Page inversée)")
plt.axis("off")
save_current_figure("06_nouveau_canal_max.png")
plt.show()


# 7. Recomposer l’image du chat en remplaçant le canal rouge par le canal modifié à la question
#    précédente et afficher côte à côte l’image « chelsea » d’origine et la nouvelle image couleur.
#    Commenter. Comment améliorer la procédure ?
#    Expérimenter certaines propositions.
Imax = Ivis.copy()
Imax[:, :, 0] = newR_max

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].imshow(Ivis)
axes[0].set_title("Chelsea originale")
axes[0].axis("off")

axes[1].imshow(Imax)
axes[1].set_title("Chelsea avec canal rouge modifié")
axes[1].axis("off")

plt.tight_layout()
save_current_figure("07_chelsea_canal_rouge_modifie.png")
plt.show()

# 8. Technique LSB (Least Significant Bit)
#    Le codage LSB consiste à utiliser la moitié des bits pour l’image visible et l’autre moitié pour
#    coder l’information à cacher. Cela implique de coder l’information des canaux à fusionner sur 4
#    bits au lieu de 8.
#    Quels bits utiliser pour l’image visible et pour l’image à cacher ? Justifiez votre réponse.

# 9. Créer une version tronquée du canal rouge de « chelsea » dont les 4 bits de poids faible sont mis
#    à zéro. Faire de même pour l’image « page » (comportant les bordures pour étendre le canevas).
#    Les résultats sont illustrés en Figure 5
#    Afficher leurs valeurs minimales et maximales. Afficher les anciens et nouveaux canaux.
truncR = R & int('11110000', 2)
truncSecret = Isecret2 & int('11110000', 2)

print("truncR      :", truncR.min(), truncR.max())
print("truncSecret :", truncSecret.min(), truncSecret.max())

fig, axes = plt.subplots(2, 2, figsize=(10, 8))

axes[0, 0].imshow(R, cmap='gray')
axes[0, 0].set_title("Canal rouge original")
axes[0, 0].axis("off")

axes[0, 1].imshow(truncR, cmap='gray')
axes[0, 1].set_title("Canal rouge tronqué")
axes[0, 1].axis("off")

axes[1, 0].imshow(Isecret2, cmap='gray')
axes[1, 0].set_title("Page étendue")
axes[1, 0].axis("off")

axes[1, 1].imshow(truncSecret, cmap='gray')
axes[1, 1].set_title("Page tronquée")
axes[1, 1].axis("off")

plt.tight_layout()
save_current_figure("09_troncature_canaux.png")
plt.show()


# 10. À présent, décaler les bits de l’image « page » tronquée de ses 4 bits de poids faible vers la droite,
#     de telle sorte à ce que les informations soient codées sur les 4 bits de poids faible au lieu des bits
#     de poids fort. L’opérateur > > permet de décaler les bits vers la droite.
#     Afficher les valeurs mini et maxi en résultant.
#     Ensuite, assembler les bits de poids forts de « chelsea » avec ces bits « de poids faible » (peut se
#     faire via une opération binaire OU).
#     Afficher les valeurs mini et maxi du canal issu de cet assemblage. Afficher le canal résultant de
#     cette opération. 
secret4 = truncSecret >> 4
print("secret4 :", secret4.min(), secret4.max())
fusedR = truncR | secret4
print("fusedR :", fusedR.min(), fusedR.max())

plt.figure(figsize=(8, 4))
plt.imshow(fusedR, cmap='gray')
plt.title("Canal rouge avec image cachée (LSB)")
plt.axis("off")
save_current_figure("10_canal_rouge_lsb.png")
plt.show()


# 11. Recomposer l’image du chat en couleurs en remplaçant le canal rouge par le canal modifié à
#     la question précédente et afficher côte à côte l’image « chelsea » d’origine et la nouvelle image
#     couleur.
Ilsb = Ivis.copy()
Ilsb[:, :, 0] = fusedR

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].imshow(Ivis)
axes[0].set_title("Chelsea originale")
axes[0].axis("off")

axes[1].imshow(Ilsb)
axes[1].set_title("Chelsea avec stéganographie LSB")
axes[1].axis("off")

plt.tight_layout()
save_current_figure("11_chelsea_lsb.png")
plt.show()


# 12. Pour constater que l’image modifiée est bien différente de l’originale, afficher l’image des 
#     différences entre les intensités du canal rouge du chat d’origine avec le canal rouge du chat contenant
#     les données cachées.
diff = np.abs(fusedR.astype(np.int16) - R.astype(np.int16)).astype(np.uint8)

plt.figure(figsize=(8, 4))
plt.imshow(diff, cmap='gray')
plt.title("Différence |R_fusionné - R_original|")
plt.axis("off")
save_current_figure("12_difference_rouge.png")
plt.show()


# 13. Une astuce permettant de voir le type de manipulation effectuée consiste à visualiser l’histogramme d
#     es canaux de l’image « chelsea » originale et de l’image fusionnée.
plt.figure(figsize=(10, 4))

plt.subplot(1, 2, 1)
plt.hist(R.ravel(), bins=256, range=(0, 255))
plt.title("Histogramme du canal rouge original")

plt.subplot(1, 2, 2)
plt.hist(fusedR.ravel(), bins=256, range=(0, 255))
plt.title("Histogramme du canal rouge fusionné")

plt.tight_layout()
save_current_figure("13_histogrammes.png")
plt.show()


# 14. Proposer le code permettant de récupérer l’image cachée. Afficher l’image récupérée à côté de
#     l’image « page » originale.
recovered = (fusedR & int('00001111', 2)) << 4

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].imshow(Isecret2, cmap='gray')
axes[0].set_title("Page originale étendue")
axes[0].axis("off")

axes[1].imshow(recovered, cmap='gray')
axes[1].set_title("Page récupérée")
axes[1].axis("off")

plt.tight_layout()
save_current_figure("14_page_recoveree.png")
plt.show()


# 15. Afficher côte-à-côte l’image « chelsea » originale et le résultat de la fusion si on utilise alternativement chaque canal de couleur R, V et B.
#     Commenter.
for idx, nom in enumerate(["Rouge", "Vert", "Bleu"]):
    Itemp = Ivis.copy()
    channel = Ivis[:, :, idx]

    truncC = channel & 0b11110000
    fusedC = truncC | secret4
    Itemp[:, :, idx] = fusedC

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].imshow(Ivis)
    axes[0].set_title("Originale")
    axes[0].axis("off")

    axes[1].imshow(Itemp)
    axes[1].set_title(f"Fusion dans le canal {nom}")
    axes[1].axis("off")

    plt.tight_layout()
    save_current_figure(f"15_fusion_canal_{nom.lower()}.png")
    plt.show()


# 16. Cacher une image secrète en couleur : cacher l’image « astronaut », visible dans la Figure 7,
#     dans l’image « chelsea ». L’image « astronaut » étant plus grande, il ne faut en prendre qu’une
#     portion de dimensions égales à « chelsea ».
IsecretC = data.astronaut()
IsecretC = IsecretC[:Ivis.shape[0], :Ivis.shape[1], :]

# Troncature des 4 bits faibles de Chelsea
truncVis = Ivis & 0b11110000

# On garde les 4 bits forts de l'image secrète, puis on les décale à droite
secretC4 = (IsecretC & 0b11110000) >> 4

# Fusion couleur
fusedColor = truncVis | secretC4

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
axes[0].imshow(Ivis)
axes[0].set_title("Chelsea originale")
axes[0].axis("off")

axes[1].imshow(IsecretC)
axes[1].set_title("Astronaut recadrée")
axes[1].axis("off")

axes[2].imshow(fusedColor)
axes[2].set_title("Chelsea contenant Astronaut")
axes[2].axis("off")

plt.tight_layout()
save_current_figure("16_fusion_couleur_astronaut.png")
plt.show()