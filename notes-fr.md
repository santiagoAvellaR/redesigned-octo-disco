# TD — Stéganographie

Ces notes résument la logique du TD et les idées importantes qui peuvent tomber à l’examen.

---

# Partie 1 — Masques, images et synthèse

## Masque
### Qu’entend-on par masque ?
Un **masque** est une image qui sert à **sélectionner une zone** ou à **indiquer où une condition est vérifiée**.

Dans ce TD, le masque sert à définir quels pixels appartiennent à un disque et lesquels n’y appartiennent pas.

Dans un masque binaire :
- `0` → noir → pixel non sélectionné
- `255` → blanc → pixel sélectionné

Exemple :
si un pixel est à l’intérieur du cercle, on lui donne la valeur 255 ; s’il est à l’extérieur, on lui donne la valeur 0.

---

## Rappel sur les images
- `shape` → dimensions de l’image  
  En général : `(hauteur, largeur, canaux)`

- S’il n’y a pas de troisième dimension de canaux, l’image est en **niveaux de gris**

- `dtype` → type de donnée de chaque pixel  
  Exemple fréquent : `uint8`

- `min` → valeur minimale dans toute l’image

- `max` → valeur maximale dans toute l’image

Dans les images `uint8`, les valeurs vont généralement de :
- `0` → noir
- `255` → blanc ou intensité maximale

---

## Idée importante de la Partie 1
Le masque ne “contient pas la couleur” à lui seul.  
Il sert à indiquer **où activer** un canal ou une région.

C’est pourquoi, dans la partie RGB :
- un masque peut être envoyé dans le canal rouge,
- un autre dans le canal vert,
- un autre dans le canal bleu,

et ainsi on obtient l’image couleur finale.

---

# Partie 2 — Stéganographie

## Idée générale
La **stéganographie** consiste à **cacher une information à l’intérieur d’une autre**, en essayant de rendre la modification la moins visible possible.

Dans ce TD :
- image visible = `chelsea`
- image à cacher = `page`

Le but n’est pas de faire un joli mélange, mais bien de **dissimuler** une image dans une autre.

---

## Pourquoi la composante dont la moyenne est la plus élevée est-elle celle dans laquelle on doit cacher le message ?
Cette idée vaut surtout pour la **technique naïve** du TD, où l’on modifie un canal avec une opération de type `maximum`.

Si une composante a une **moyenne plus élevée**, cela signifie que ses intensités sont déjà fortes en moyenne.  
Donc, si on la modifie, le changement relatif peut être moins visible que dans un canal plus sombre.

Exemple intuitif :
- si un canal contient déjà beaucoup de valeurs élevées, ajouter ou imposer des valeurs élevées peut mieux se dissimuler ;
- au contraire, dans un canal sombre, une modification forte se remarque tout de suite.

Donc, **a priori**, il est préférable de cacher le message dans la composante dont les intensités sont les plus élevées.

Important : ce n’est **pas une règle universelle** pour toutes les techniques de stéganographie.  
C’est une idée raisonnable pour cet exercice et pour cette méthode simple de fusion.

---

## Pourquoi cette technique est-elle mauvaise ?
La technique naïve du TD est mauvaise parce qu’elle **modifie trop fortement l’image visible**.

Au lieu de cacher l’information de manière discrète :
- elle altère fortement un des canaux,
- elle laisse des traces visibles,
- l’image secrète peut devenir perceptible directement.

Autrement dit :
- elle fonctionne comme une “incrustation”,
- mais pas comme une bonne stéganographie.

Une bonne technique doit :
- conserver autant que possible l’apparence de l’image originale,
- tout en permettant de récupérer l’information cachée.

La technique naïve échoue surtout sur le premier point.

---

# Technique LSB

## Qu’est-ce que c’est ?
LSB signifie **Least Significant Bit**, c’est-à-dire **bit de poids faible**.

L’idée est de cacher l’information dans les bits de plus faible poids de l’image visible, parce que ces bits influencent moins l’apparence finale du pixel.

Dans un codage sur 8 bits :
- les bits de gauche ont un poids visuel plus important,
- les bits de droite ont un poids plus faible.

Exemple :
- modifier un bit fort change beaucoup le niveau de gris,
- modifier un bit faible change peu le niveau de gris.

C’est pour cela que la technique LSB est bien plus discrète qu’une modification forte d’un canal.

---

## Quels bits utiliser ?
Dans le TD, on travaille sur 8 bits et on les répartit ainsi :

- **image visible** → on conserve les **4 bits de poids fort**
- **image à cacher** → on prend ses **4 bits de poids fort**, puis on les place dans les **4 bits de poids faible** de l’image finale

Autrement dit :

- visible : bits `7 6 5 4`
- secrète : bits `7 6 5 4`, ensuite décalés pour occuper `3 2 1 0`

### Justification
L’image visible doit conserver ses bits les plus importants, car ce sont eux qui déterminent l’essentiel de son apparence visuelle.

L’image secrète est stockée dans les bits faibles, car elle perturbe ainsi beaucoup moins l’image porteuse.

---

## Que signifie “tronquer” ici ?
Ici, **tronquer** signifie **mettre à zéro les bits les moins significatifs**.

Par exemple, si l’on ne conserve que les 4 bits forts :
- les 4 bits faibles sont supprimés,
- la valeur est arrondie au multiple de 16 inférieur.

Exemple conceptuel :
- `173` en binaire devient approximativement `160`
- `58` devient approximativement `48`

Donc tronquer ne signifie pas “couper l’image”, mais **réduire sa précision binaire**.

---

# Décaler et assembler

## Explication conceptuelle
Une fois l’image secrète tronquée à ses 4 bits forts, ces bits sont encore dans la partie haute de l’octet.

Pour pouvoir les cacher dans l’image visible, il faut :
1. **les décaler vers la droite** de 4 positions  
2. ils passent ainsi dans les 4 bits faibles  
3. ensuite, on les combine avec l’image visible tronquée

La logique est la suivante :
- l’image visible occupe la partie haute de l’octet
- l’image secrète occupe la partie basse de l’octet

Ainsi, les deux peuvent coexister dans le même pixel sans se recouvrir.

---

## Assemblage
Après le décalage, la combinaison se fait avec une opération logique de type OR.

Résultat :
- en haut, on garde les bits importants de l’image visible
- en bas, on place les bits importants de l’image secrète, compressés

Cela produit une image finale très proche de l’image originale, mais qui contient le message caché.

---

# Recomposer l’image couleur et commenter

## Cas de la technique naïve
Quand on recompose l’image du chat en remplaçant le canal rouge par le canal modifié de la technique naïve :
- l’altération est souvent assez visible,
- l’image paraît moins naturelle,
- l’information cachée est mal dissimulée.

### Commentaire
Cette technique est trop agressive.  
Elle permet de comprendre le principe général, mais ce n’est pas une bonne solution de stéganographie.

### Comment améliorer la procédure ?
L’amélioration la plus évidente consiste à utiliser **LSB**, parce que :
- elle modifie beaucoup moins l’image visible,
- elle conserve mieux la structure du canal original,
- elle permet de récupérer l’image cachée.

On peut aussi expérimenter :
- en cachant l’information dans différents canaux,
- en comparant quel canal laisse le moins d’artefacts visuels,
- en utilisant moins de bits pour cacher l’information, même si cela réduit la qualité de récupération.

---

## Cas de la technique LSB
Quand on recompose l’image couleur avec la méthode LSB :
- l’image obtenue ressemble beaucoup plus à l’originale,
- la modification est plus difficile à percevoir,
- la technique est clairement meilleure que la précédente.

### Commentaire
La raison est que seuls les bits de poids faible sont modifiés, et ils ont peu d’impact visuel.

Donc :
- visuellement, l’image change peu,
- mais l’information cachée reste bien présente.

---

# Comparaison entre l’utilisation de R, V et B

## Que se passe-t-il si l’on cache l’information dans R, V ou B ?
Le résultat visuel peut changer selon le canal choisi.

### Idée générale
- si le canal choisi a déjà des intensités élevées ou beaucoup de texture, la modification peut mieux se dissimuler ;
- si le canal choisi est plus uniforme ou plus sensible visuellement, la modification peut se voir davantage.

### Dans ce TD
Comme `chelsea` contient beaucoup de tons chauds, cacher l’information dans **R** peut assez bien s’intégrer.

### Commentaire pour l’examen
Il n’existe pas de réponse absolue valable pour toutes les images :
- cela dépend du contenu de l’image,
- de la technique employée,
- et de la sensibilité visuelle au canal modifié.

Dans ce TD, la comparaison entre R, V et B sert justement à montrer que **le meilleur canal dépend du contexte**.

---

# Histogramme pour la détection de manipulation

## Explication
L’histogramme montre combien de pixels possèdent chaque niveau d’intensité.

Lorsqu’une image est modifiée pour cacher une information, sa distribution statistique peut changer.

C’est pourquoi l’histogramme peut servir d’outil de détection :
- il peut révéler des irrégularités,
- des valeurs anormalement fréquentes,
- des trous ou des motifs peu naturels.

La stéganographie n’est pas toujours visible à l’œil nu, mais elle laisse souvent des traces statistiques.

---

## Pourquoi observe-t-on des sauts, des pics et des espaces entre les barres de l’histogramme ?
Cela se produit parce que la manipulation binaire modifie la distribution des niveaux.

### En particulier :
- lors de la **troncature**, beaucoup de valeurs deviennent des multiples de 16 ;
- certains niveaux apparaissent donc très souvent,
- tandis que d’autres disparaissent presque complètement.

Cela crée :
- des **pics** → niveaux très fréquents
- des **espaces** → niveaux absents ou très rares
- des **sauts** → variations brusques entre deux barres voisines

### Dans le cas du LSB
Même si l’effet peut être plus discret que dans la technique naïve, la modification des bits faibles peut également laisser une structure artificielle dans l’histogramme.

---

# Récupération de l’image

## Comment récupère-t-on l’image ?
Pour récupérer l’image cachée :
1. on extrait les bits faibles de l’image fusionnée,
2. puis on les décale à nouveau vers la gauche,
3. ce qui permet de reconstruire une version visible de l’image secrète.

---

## Pourquoi l’image récupérée n’est-elle pas identique ?
Parce qu’on **n’a pas conservé toute l’information originale**.

On n’a gardé que **4 bits** de l’image secrète, et non les 8.

Cela entraîne :
- une perte de précision,
- une quantification,
- moins de niveaux de gris disponibles.

Par conséquent :
- l’image récupérée reste reconnaissable,
- mais elle n’est pas identique à l’originale.

Autrement dit :
la technique sacrifie une partie de la qualité de l’image cachée afin de pouvoir la dissimuler avec un faible impact visuel.

---

# Réponses rapides à mémoriser

## 1. Qu’est-ce qu’un masque ?
Une image binaire qui sélectionne une région d’intérêt.

## 2. Pourquoi cacher le message dans la composante de moyenne la plus élevée ?
Parce qu’avec la technique naïve, le changement relatif peut être moins visible dans un canal déjà intense.

## 3. Pourquoi la technique naïve est-elle mauvaise ?
Parce qu’elle modifie trop fortement l’image visible et rend l’information cachée perceptible.

## 4. Qu’est-ce que le LSB ?
Cacher une information dans les bits de poids faible du pixel.

## 5. Quels bits utilise-t-on ?
Les bits forts pour l’image visible ; les bits forts de l’image secrète sont décalés vers les bits faibles.

## 6. Que signifie tronquer ?
Mettre à zéro les bits les moins significatifs.

## 7. Pourquoi LSB est-elle meilleure ?
Parce qu’elle modifie peu l’apparence visuelle de l’image porteuse.

## 8. Pourquoi l’histogramme peut-il révéler une manipulation ?
Parce que la distribution des intensités cesse d’être naturelle.

## 9. Pourquoi l’image récupérée n’est-elle pas identique ?
Parce qu’on n’a conservé qu’une partie de l’information binaire originale.

---

# Idée finale pour l’examen
La logique du TD est de comparer deux façons de cacher une information :

1. **méthode simple**
   - facile à implémenter
   - très visible
   - mauvaise stéganographie

2. **méthode LSB**
   - plus intelligente
   - moins visible
   - récupérable
   - meilleur compromis entre dissimulation et conservation visuelle