# Validation

## OotrR 0.8.8

Sous Linux, 196 tests de Map-oot-rando passent avec Tkinter et
OotrR `1a01d60`. Le test PowerShell de mise à jour s’exécute sous Windows.
Les tests couvrent notamment la restauration des anciennes
règles, le suivi par sauvegarde et mémoire simulée, la préparation du
mod et la vérification des coordonnées du catalogue avec un NUP synthétique.
La sélection de tests OotrR passe aussi, avec 68 réussites et 16 cas ignorés
faute de NUP. L’export en ligne de commande, l’import depuis l’exécutable
PyInstaller Linux et l’ouverture de sa carte avec suivi de sauvegarde
synthétique passent. Le build Linux inclut explicitement les bibliothèques
Tcl/Tk du système de test. Le portable Windows et la mémoire d’un jeu en cours
restent à vérifier.

## OotrR v0.8.7

Les 190 tests de Map-oot-rando passent sous Linux avec Tk sur un écran
Xvfb à 72 DPI. Ils couvrent la préparation du mod, les coordonnées et
étages importés du catalogue, les identités des anciennes seeds, la lecture
de sauvegardes synthétiques et les mises à jour mémoire simulées.
L’export CLI a importé les cinq checks du NUP synthétique. Sous Linux,
l’exécutable PyInstaller a également réussi les vérifications d’import,
d’ouverture de carte et de suivi. Le workflow embarque le module
`PIL._tkinter_finder`, chargé dynamiquement à l’affichage des images.

Sur les 77 tests ciblés d’OotrR, 68 passent et 9 nécessitent un NUP du jeu.
Le workflow Windows et la lecture de la mémoire d’une partie active
restent à valider.

Le catalogue 0.8.4 fourni contient 434 checks dont l’indicateur natif de
destruction est connu, ainsi que trois chansons et la récompense de
Darunia dont l’événement est identifiable.
Les tests sur `progress.sav` synthétique vérifient qu’une source détruite
ou un consommable apparu laisse le check ouvert. Le drapeau préparé
au ramassage, les objets de progression, les coffres et les événements
de chanson sont aussi couverts. Les tests vérifient
la lecture en mémoire complète et partielle, le retour à une sauvegarde
antérieure, le rejet d’une autre seed et l’exclusion de l’indicateur
d’Impa que le mode de saut du château peut prévalider. La lecture de ces
indicateurs reste à confirmer en partie active.

Le test de collecte d’un rubis utilise le drapeau lu dans le graphe
préparé. Le check reste ouvert quand le rubis apparaît, se valide en
mémoire au ramassage et reste validé après réouverture de la sauvegarde.
Le compteur de bourse synthétique reste à 99 avant et après. Le graphe
qui gère la capacité pleine est aussi vérifié pour les autres familles
de consommables d’OotrR.

Un test confirme et annule un check d’arbre à partir d’une sauvegarde
synthétique. Le marquage reste isolé et il est conservé à la réouverture.
Le marqueur de récompense garde la priorité lorsqu’il devient disponible.

Le changement de seed avec un suivi mémoire actif recadre la nouvelle carte
sur ses propres checks. Un test reproduit le cas où Link se trouvait loin
des marqueurs de la nouvelle seed. Un second test vérifie qu’une demande
de marquage manuel en attente est rejetée lorsque le dossier fournit un
autre fichier de sauvegarde lié à la même seed.

L’audit du 26 novembre rejoue le catalogue OotrR 0.8.4 fourni avec 160
couches de scènes publiques. Il retrouve 1 086 checks placés, soit
1 283 placements avec les variantes, dont 1 143 sur 79 fonds et plans
fixes. Le jeu des coffres était le seul placement exclu par le contrôle
de couverture. Il s’affiche sur le schéma intérieur. La porte se projette
sur le fond extérieur. Les tests Tk couvrent l’entrée et la sortie du
jeu des coffres, les deux âges au tombeau royal et le suivi entre deux
étages du Temple de l’Eau. Les tests injectent les positions de Link à
partir de repères natifs. Les trajets restent à rejouer en jeu. Six
Skulltulas en hauteur à Jabu-Jabu et dans les temples de la Forêt et de
l’Ombre demandent de comparer le plan à la position réelle de Link au
sol durant la collecte. Le placement natif des marqueurs est conservé.

L’import guidé est exercé avec les deux sélecteurs, l’annulation d’un
choix et le chargement du résultat. Le test rouvre aussi une carte
enregistrée depuis le menu sans appeler le scanner. Le test du build
portable vérifie l’accueil vide, le guide et la transition vers la carte.

Les trois fichiers de la seed OotrR 0.8.4 fournis par le joueur ont la même
identité. L’empreinte de `tracking.json` correspond au manifeste. Les 1 088
états produits par l’application et par OotrR 0.8.4 coïncident sur chacune
des trois sauvegardes synthétiques. Le scan du catalogue sur 160 couches de
scènes publiques place les 1 025 checks randomisés. Les douze nouveaux
marqueurs de chansons ont aussi été vérifiés dans leurs vues, y compris
les variantes d’âge et de Cocorico. L’essai en jeu avec la 0.8.4 a été
effectué par le joueur. Le NUP et le ROMFS n’étaient pas disponibles pour
ce contrôle automatisé.

La branche embarque OotrR 0.8.4 et conserve la logique 0.8.0 par
empreinte de la seed. Les deux versions passent le test d’accessibilité
avec une version d’application fictive plus récente. Un changement de
commit OotrR hors du code du scanner est accepté par l’exporteur local.
Les données de suivi réelles de la seed 0.8.0 ont été lues avec trois
sauvegardes synthétiques, représentant un inventaire vide, partiel et
avancé. Les 1 103 états coïncident pour les trois sauvegardes avec le
lecteur 0.8.0. Le test couvre l’accès enfant au rebord de la maison
d’Impa et vérifie que les nouvelles seeds conservent leur propre règle.
Le test Windows lit un module AINB synthétique lors de l’import.
Le scan des scènes publiques avec le catalogue historique retrouve
1 100 des 1 103 positions, dont les douze acteurs écartés des nouveaux
tirages. Les anciennes seeds conservent leurs identifiants distincts
pour les checks que 0.8.4 regroupe avant et après l’incendie de Cocorico.

Le suivi en jeu entre les zones et la collecte avant la prochaine
sauvegarde ont été confirmés par le joueur sur le build Windows.

La seed de référence contient trois entrées historiques sans position
confirmée. Elle n’associe aucun indicateur de collecte à ces entrées.
Le coffre de l’épouvantail et la clé libre restent consultables dans
leurs secteurs Gerudo. La scène contient le repère de l’épouvantail,
un coffre distinct dans la salle de la statue au niveau inférieur et
des clés dans des coffres. Elle ne permet pas d’identifier un coffre
distinct au repère de l’épouvantail ou un acteur de clé libre.
OotrR 0.8.4 exclut Gift from Sages des nouveaux catalogues.

Le test ciblé de compatibilité utilise un manifeste synthétique du
générateur 0.12.18 d’OotrR 0.8.4. Le moteur embarqué 0.8.0 peut
importer le catalogue synthétique sur la carte. Le lecteur de suivi
0.8.0 refuse ce manifeste, car il ne reconnaît pas cette version du
générateur. Avec 0.8.4, l’import et le suivi par sauvegarde du même
cas synthétique passent. Le moteur 0.8.4 accepte l’identité de la
seed historique du joueur, mais sa table de logique a une empreinte
différente. OotrR désactive alors les indications d’accessibilité de
cette seed avec OotrR seul. Le build disponible lors de ce premier
audit embarquait encore 0.8.0.
L’import complet d’une seed 0.8.4 avec le NUP du jeu reste à vérifier.

Le test de l’exécutable Windows ouvre un dossier de sauvegardes avec
le vrai lecteur OotrR. Il remplace la sauvegarde synthétique par une
version où le coffre est récupéré et vérifie que son marqueur change
de couleur sans recharger la carte. Le test confirme aussi que
l’application conserve les octets de la sauvegarde suivie.

Dans une scène partagée qui ne nomme pas l’âge, le lecteur de Link
utilise le nom du modèle chargé si OotrR ne fournit pas l’âge.
Le test avec le lecteur OotrR et la scène du Temple de l’Esprit
confirme que le marqueur peut recevoir une position dans ce cas.
Les lecteurs de référence ne fournissent pas d’indice de salle
confirmé pour le personnage. Les entrées de salle de MapParam
peuvent se trouver à une hauteur commune à plusieurs plans.
Le lecteur accepte la zone courante lorsqu’un seul nom de scène est
identifiable dans le bloc de secours. Les tests couvrent les couches
statique et dynamique d’une même scène, deux zones distinctes et
les deux variantes adultes de Cocorico.

Dans le Temple de l’Eau, quatre positions simulées aux coordonnées
de la salle 24 ont été vérifiées dans Tk. Le marqueur reste sur le
plan du rez-de-chaussée près de la porte, de la Skulltula, de la
cascade et du rocher roulant. Le test distingue aussi une position
à la même hauteur située hors du passage.

À l’ouest de l’Arbre Mojo, les deux étages ont été vérifiés dans Tk
avec des positions simulées aux coordonnées des acteurs des salles
2 et 3. Le coffre de la plateforme haute et le marqueur de Link
apparaissent ensemble sur la vue du premier étage. La salle supérieure
ouvre toujours la vue du deuxième étage.

Le parcours du Temple de l’Esprit à la Vallée Gerudo a été vérifié
dans Tk. Le lecteur OotrR a traité 13 positions mémoire simulées
aux repères des scènes publiques, du temple au Colosse, au Désert,
à la Forteresse et à la Vallée, puis en sens inverse. Le test vérifie
la vue active et le marqueur à chaque étape, le changement d’un
état de collecte dans l’arène, puis le retour au suivi par sauvegarde
après une coupure. La sauvegarde synthétique reste intacte.
Les quatre passages entre ces cinq zones ont également été ouverts
sur la carte dans les deux sens. Les huit anneaux d’arrivée coïncident
avec les points de départ de leurs scènes. Ces contrôles utilisent
les plans schématiques et les positions simulées.

Le catalogue et les données de suivi de la seed de référence ont
été comparés au dernier export de coordonnées. Les 1 001 checks
randomisés de cette seed ont un placement. Sur les 102 entrées
historiques, 99 ont un placement. Les trois autres sont déclarées
vanilla dans le catalogue et n’ont pas d’indicateur de collecte dans
les données de suivi de cette seed. Cet audit porte sur les données
de placement. La collecte et les traversées en jeu restent à valider
avec une partie active.

Le rapport JSON a été testé avec un fond Field Atlas contrôlé, un
fond en cours de chargement, un fond indisponible, un fond encore à
charger, un plan local et un schéma. Les placements sont comptés
même lorsqu’une recherche les masque.
Quatre causes d’échec ont été simulées dans Tk. Le schéma reste
affiché, la cause apparaît dans le bandeau et le rapport JSON
indique un code sans chemin local.
Le test du livrable Windows exporte aussi ce rapport depuis
l’exécutable. Il vérifie les deux vues de Kokiri, leurs compteurs
et l’absence de l’image et de l’identifiant de seed dans le rapport.

Le test Tk retarde le chargement du fond pendant un changement de
zone. Il vérifie que le marqueur de Link reste entièrement visible
sur le schéma, puis sur le fond chargé, avec une position située au
bord de la zone et en dehors des limites dessinées.
Le test vérifie aussi que le chargement conserve le zoom et le
déplacement choisis et que le bouton Ajuster la vue recadre la carte.

Les noms des ressources de Cocorico avant et après l’incendie ont
été injectés dans le lecteur de position. Le test Tk vérifie que
la scène chargée prime sur l’état de la sauvegarde, que le marqueur
s’affiche et que le réglage de suivi d’âge est conservé.

Le passage de la mémoire à la sauvegarde puis le retour en mémoire
ont été simulés avec des données OotrR et dans Tk. La carte reprend
le suivi même dans la même zone. Les tests couvrent aussi le suivi
désactivé et une absence provisoire de position avec la mémoire
toujours connectée.

Les neuf portes à petite clé du centre d’entraînement Gerudo ont été
comparées aux acteurs reliés aux serrures dans les scènes publiques.
Le contrôle dans Tk vérifie les deux extrémités des neuf traits, avant
et après un zoom, ainsi que leur absence sur la passerelle.
Le test automatisé vérifie aussi l’exclusion d’une porte sans ses deux
serrures et la conservation du tracé dans le JSON.
Une carte exportée avant l’ajout des portes a été rouverte dans Tk.
Les neuf traits correspondent au scan actuel et les douze liaisons
précédentes sont conservées. Le fichier source est resté intact.
Le test vérifie également les cartes aux repères incomplets ou déplacés,
les portes déjà enregistrées et les nouveaux exports sans porte à clé.
Avec le build Windows du 25 novembre, l’audit de la seed de référence
couvre 1 289 placements sur 109 vues peuplées, variantes d’âge ou de
scène comprises. Les 1 153 placements des 79 vues dotées d’un fond
passent le contrôle de couverture. Les 136 autres figurent sur les
schémas. Le catalogue compte 1 100 identifiants positionnés sur 1 103.
Les 150 tests ainsi que l’importeur et la fenêtre empaquetés ont
passé les vérifications Windows.

L’audit comparatif d’OotrR 0.8.4 sur les 160 couches publiques
utilise le même catalogue historique de 1 103 checks que l’audit
0.8.0. Il retrouve les trois anciennes ruches de Cocorico par leur
identifiant d’acteur, même si OotrR regroupe leurs variantes.
Le résultat est de 1 088 checks placés sur 1 103, contre 1 100 avec
la version 0.8.0 épinglée. L’écart correspond aux douze sources
que la 0.8.4 retire du tirage. Les deux audits couvrent 145 vues.
Les modules AINB de combat sont absents des scènes publiques.
L’audit comparatif neutralise la lecture de ces modules dans le banc
de test. L’import avec un NUP complet et une seed créée en 0.8.4
reste à vérifier avant toute mise à jour du moteur embarqué.

Les quatre traversées entre les deux plans du Puits ont été ouvertes
dans Tk avec les scènes publiques et les fonds Field Atlas.
Les cinq passages entre la barrière des épreuves et le sommet de
la tour de Ganon ont été vérifiés dans les deux sens dans Tk, avec
les repères de la scène.
Les six portes ouvrent leurs vues et leurs 17 checks ont été vérifiés
par numéro de salle dans le catalogue de référence. Les douze clics
entre le plan général et les vues locales ont été contrôlés. Le suivi
de Link a été vérifié avec des positions simulées aux 17 centres de
salle, puis dans le hall.
Les positions de part et d’autre de chaque porte ont été vérifiées
avec le passage d’entrée du château.
Les six vues ont aussi été ouvertes sans aucun check. Les 17 repères
de salle sont restés visibles et concordent avec les scènes publiques.
Les onze traits entre salles passent par les coordonnées des portes.
Le tracé des six épreuves a été vérifié dans Tk sans afficher de checks.
Les six accès du hall ont été comparés aux zones de la première salle
de chaque épreuve. Leurs traits ont été ajoutés au contrôle Tk.
Une carte exportée avec le build précédent a été rouverte pour
vérifier les 17 liaisons. Un test vérifie qu’une barrière déplacée
empêche de réutiliser le tracé du jeu pour cette épreuve.
Une carte intermédiaire contenant les onze liaisons intérieures a
également été rouverte. Les six traits du hall sont apparus et
les coordonnées enregistrées des liaisons intérieures ont été conservées.
Une carte plus ancienne contenant uniquement les repères des barrières
retrouve les six portes et les 17 liaisons. Le test couvre aussi le cas
où une barrière manque.

Les six traversées entre les vues de Jabu-Jabu ont été vérifiées dans
Tk avec les scènes publiques et les fonds Field Atlas.

Les dix traversées entre les vues de l’Arbre Mojo ont été vérifiées
dans Tk sur les fonds Field Atlas et le schéma de l’arène. Les deux
toiles et l’arrivée de Gohma reprennent les repères des scènes publiques.
Dans la Caverne Dodongo, les quatre traversées de carte ont été
vérifiées avec les scènes publiques et les fonds Field Atlas.

Les douze traversées sur les plans du Temple du Feu ont été ouvertes
dans Tk. Les repères de salle, du pilier du marteau et du début
du combat contre Volvagia ont été comparés aux scènes publiques.

Les huit traversées du Temple de la Forêt ont été vérifiées dans Tk
avec les fonds Field Atlas et les acteurs des scènes publiques.
Le point d’arrivée de l’arène vient de l’événement de Ganon spectral.

Les six liaisons du Temple de l’Esprit ont été ouvertes dans les deux
sens dans Tk avec les acteurs des scènes publiques et les fonds
Field Atlas. Les repères d’arrivée coïncident avec leurs portes ou
leurs murs d’escalade. Le passage de Link entre la statue, le couloir
et l’arène a été vérifié avec des positions simulées.

Le rail du bateau du Temple de l’Ombre a été vérifié aux deux
extrémités sur le fond Field Atlas. Une position simulée de Link
s’affiche sur la vue du quatrième sous-sol pendant la traversée.
Les trois changements de sous-sol ont été ouverts dans les deux sens
avec les repères de salle des scènes publiques et les fonds Field Atlas.
L’accès à l’arène de Bongo Bongo a été vérifié depuis la porte du jeu.
L’anneau reprend le point de départ référencé par l’événement
d’introduction. Le suivi simulé passe du quatrième sous-sol à l’arène.

Les trois tablettes du Temple de l’Eau ont été comparées aux acteurs
des scènes publiques. Leur position et leur affichage sur les deux
étages concernés ont été vérifiés dans Tk avec les fonds Field Atlas.
Les liaisons entre les quatre niveaux ont été ouvertes dans les deux
sens. Les anneaux reprennent les repères des plateformes, des portes
et des zones de salle.

La recherche dans Tk ouvre l’étage indiqué pour les deux checks Gerudo
sans coordonnées. Le repère de l’épouvantail utilise l’acteur de la
scène et les deux checks restent sans marqueur de collecte.

Les 25 arènes du Monde des rêves et les 50 points de départ du défi
et des revanches ont été contrôlés dans Tk avec les scènes publiques.
Le test simule la transition vers Gohma et le retour aux dix coffres
de la salle intermédiaire.
Les 80 dalles de Ganondorf ont été comparées aux coordonnées des deux
scènes publiques et vérifiées sur les deux vues.

Les treize transitions des quatre temples adultes ont été vérifiées
dans Tk avec les scènes publiques. Les anneaux coïncident avec les
repères du jeu, à l’intérieur des fonds disponibles. Le test de
Volvagia vérifie les trois étapes via Cocorico et la Chambre des Sages.
La sortie de l’effondrement a été ouverte dans l’application à
partir des scènes publiques. Le périmètre reprend dix repères, et
une position simulée de Link s’affiche dans l’arène.
Le parcours de la salle de Ganondorf à l’arène finale a été ouvert
dans les deux étapes. Le test vérifie aussi qu’un rail situé au-delà
de la sortie ne prolonge pas le trajet de fuite.

Le portail de Twinrova a été sélectionné dans Tk avec les scènes
publiques. Les deux parcours affichent le même point d’arrivée au
Requiem. Un test vérifie aussi le retour au Colosse adulte après une
navigation en vue enfant.
Les sorties de Gohma, du Roi Dodongo et de Barinade ont été ouvertes
dans Tk avec les scènes publiques. Les anneaux ont été vérifiés sur les
points nommés et sur les deux vues du mont du Péril.

Les neuf retours à Kokiri et les trajets vers le Village Goron, la
rivière Zora et le Bosquet sacré ont été vérifiés aux deux âges dans
Tk avec les scènes publiques. Le test d’extraction distingue la porte
principale, le point d’arrivée et les sorties de retour.

Un test Tk ferme et rouvre l’application pour vérifier la mémorisation
du suivi de zone. Il vérifie le marqueur sur la zone affichée, l’absence
de bascule automatique après un changement de zone et la reprise
immédiate du suivi lorsqu’il est réactivé.
Le clic sur le marqueur de Link depuis la carte d’Hyrule a été
vérifié au Temple du Temps adulte, sous le cimetière et sur la
passerelle du labyrinthe avec des positions simulées.
Le test de réouverture vérifie aussi l’accès par la barre latérale
et masque la commande dès que la position devient indisponible.

Les trois trajets du Monde des rêves ont été vérifiés dans Tk avec les
scènes publiques. Le réveil a été vérifié aux deux âges. Le test
vérifie aussi l’anneau d’arrivée dans la salle intermédiaire.
Le passage Temple du Temps–Chambre des Sages a été vérifié dans
les deux sens aux coordonnées de la cinématique. Une position de Link
simulée à chaque arrivée s’affiche sur la vue attendue.

Le coffre du plafond caché a été sélectionné dans le catalogue de
référence. Son marqueur et celui de Link s’affichent sur la passerelle.
Un test Tk vérifie que sélectionner un check sans coordonnées ouvre sa
zone si elle est disponible et conserve l’étage si la zone est déjà
ouverte.
La navigation par l’alcôve a été vérifiée dans les deux sens avec la
zone de transition du jeu. L’audit des 79 vues avec fond a contrôlé
1 153 placements, tous couverts par leur fond.

Onze checks hérités ont été sélectionnés dans Tk après import du
catalogue de référence et des scènes publiques. Les marqueurs s’affichent
sur les vues attendues, à l’intérieur du fond Field Atlas quand il est
disponible. Les tests d’export vérifient les acteurs enfant exclus du
tirage et distinguent une clé de cellule de sa copie de cinématique.

Le test Tk traverse le raccourci du moulin dans les deux sens, vérifie
sa disponibilité à l’âge adulte et affiche Link dans les souterrains
du cimetière à partir de sa hauteur.
Il vérifie que seuls les rails référencés par Dampé s’affichent, avec
une couleur distincte et une légende pour chaque trajet.
Un second test traverse la tombe et le passage de remontée. Il vérifie
les deux anneaux d’arrivée et l’absence de raccourci à l’âge enfant.

Les six traversées reliant la Citadelle aux deux châteaux et les
abords du Château de Ganon à son intérieur ont été vérifiées avec
les scènes publiques et leurs plans.

Le test du raccourci depuis le cratère vérifie l’anneau d’arrivée
au rez-de-chaussée du Village Goron.
Les vingt traversées autour de Cocorico, du cimetière et du mont du
Péril ont aussi été vérifiées aux deux âges.

Le test de suivi renomme temporairement le fichier actif et vérifie
la conservation du dernier état, le retour au fichier restauré et
le choix d’une autre sauvegarde compatible.

Les dix traversées entre la rivière, le Domaine, la Fontaine et le lac
ont été vérifiées avec les fonds et les scènes publiques.

Les dix traversées entre la vallée Gerudo, la forteresse, le centre
d’entraînement, le Désert hanté et le Colosse ont été vérifiées
avec les scènes publiques et leurs fonds.

Le test Tk vérifie les points d’arrivée entre le pont de Kokiri et
la plaine, puis montre le marqueur de Link sur la vue du pont.
Un autre test vérifie qu’un libellé de check laisse son passage voisin cliquable.
Les 24 traversées de la plaine et de la vallée Gerudo ont été vérifiées
aux deux âges avec les scènes publiques et les fonds chargés.

Le test Tk extrait les deux entrées de la Caverne de glace, vérifie
leurs points d’arrivée à l’aller et au retour, et contrôle leur
disponibilité dans la vue adulte de la Fontaine Zora.
Les passages de Dodongo, du Feu, de l’Ombre, du Puits et de Jabu-Jabu
ont aussi été vérifiés avec leurs scènes publiques et leurs fonds.

Les dix traversées des entrées principales des temples de la Forêt,
de l’Esprit et de l’Eau ont été vérifiées dans la fenêtre avec les
scènes publiques et les fonds correspondants. Le test d’import
place le retour du Temple de l’Eau dans la vue du lac Hylia.

Le test Tk réduit puis agrandit la fenêtre, contrôle le retour des
boutons et ouvre un donjon depuis le menu compact. Il vérifie aussi
la visibilité du menu et du sélecteur d’étage dans le donjon.
L’audit des 112 vues des scènes publiques vérifie les commandes de
navigation à 760, 900, 1 024 et 1 180 pixels de largeur.
Les commandes d’import et de suivi ont aussi été contrôlées à 690 pixels.

Les passages Kokiri–Bois Perdus–Bosquet sacré ont été vérifiés dans les
deux sens et aux deux âges avec les fonds et les scènes publiques.
Le même contrôle couvre l’entrée et la sortie de l’Arbre Mojo.

L’audit a comparé les marqueurs à la table native `MapParam` par
identifiant d’acteur. Les 95 coffres et les 41 Skulltulas repérés dans
cette table et affichés sur un plan Field Atlas se trouvent à l’étage attendu.
Le contrôle porte sur l’étage. Les écarts au contour dessiné
figurent dans le diagnostic des fonds chargés.
Le NUP synthétique vérifie la priorité de `MapParam` de la mise à jour
et l’ouverture des plans du coffre et de la Skulltula dans la fenêtre.
Le test d’export couvre aussi les étages sous le rez-de-chaussée et
le retour aux règles de salle quand deux étages se contredisent.

Le test du Monde des rêves choisit les deux destinations de
l’organisateur depuis le symbole et son libellé. L’aller-retour
et l’accès aux dix coffres ont aussi été vérifiés aux deux âges
en chargeant les scènes publiques.

Le test Tk extrait le repère du piédestal et celui de la plateforme.
Il exerce l’aller-retour depuis le menu des marqueurs superposés et
vérifie les anneaux d’arrivée et le retour au temple en vue adulte.

Le test Tk vérifie les deux passages des mains du Colosse dans les deux
sens et place l’anneau au point d’apparition de Link. Le test des raccourcis
des Bois Perdus vérifie l’arrivée au Village Goron et à la rivière Zora
ainsi que leur retour. Il contrôle les points d’apparition aux deux
bouts des raccourcis, dont les deux arrivées possibles dans la galerie Goron.
Le test de diagnostic
vérifie l’écart au dessin, le bord de l’image et la projection d’une
grotte à partir de son entrée.

Le test d’export retrouve le vendeur Mojo du cratère dans la scène
enfant et vérifie son association à l’identifiant de vente OotrR.
Le scan des scènes publiques et le fond Field Atlas ont confirmé
la position du marqueur dans la vue enfant.

Le test Tk superpose un check au passage de Kokiri vers les Bois Perdus.
Il vérifie les deux actions du menu et la destination à l’âge enfant.
L’audit des scènes publiques a examiné 144 passages cliquables,
dont 134 sur des fonds. Tous les passages avec un fond sont couverts.

Le test Tk ouvre un résultat de Kokiri adulte depuis la vue enfant,
attend le chargement asynchrone du fond et vérifie le centrage du
marqueur. Le test de la Vallée Gerudo couvre l’indication de l’autre
vue pour un check qui existe aux deux âges.

Les tests de suivi couvrent la réécriture temporaire de la
sauvegarde active, le réimport pendant cette écriture et son
remplacement par une sauvegarde d’une autre seed. Ils utilisent
la lecture de sauvegarde OotrR et des fichiers synthétiques.

Le test de réimport actualise les coordonnées d’un check et conserve
la vue et l’âge choisis pour la même seed. Il vérifie aussi le retour
à la vue initiale et au suivi de l’âge pour une autre seed. Les
états OotrR persistent pour les checks communs jusqu’à la reconnexion.
Le test distingue la reprise automatique de la sélection manuelle.

Le test Tk ouvre le menu de la Citadelle depuis la carte d’Hyrule,
choisit l’âge adulte et vérifie que le Temple du Temps s’ouvre dans
la bonne vue. Le rendu du catalogue complet a été inspecté à la
taille de fenêtre par défaut.

Le test de l’exécutable Windows importe un NUP synthétique qui
contient le jeu de base et sa mise à jour. Le coffre prend sa position
dans la mise à jour et le pot enfant reste disponible depuis le jeu
de base. La fenêtre vérifie aussi que le pot adulte apparaît dans
la bonne vue en utilisant le bouton Adulte.

Le test du centre d’entraînement vérifie qu’une liaison retient
les deux centres et la position exacte de la porte après sauvegarde
et relecture. Une porte ambiguë est écartée. Le test Tk ouvre la
passerelle depuis la salle de la statue et revient par la même porte.

Les coffres des Stalfos, du Beamos et du bassin sont liés à leurs
récompenses natives. Le test couvre la priorité d’une position
directe et le cas où le coffre attendu est absent du scan.

Le test de suivi du Temple du Feu simule deux changements d’étage
dans une même scène. Il vérifie aussi qu’une lecture manquante entre
deux poses au même étage ne force pas le retour depuis une vue
ouverte manuellement.

Les scènes publiques et les repères de quête placent 1 088 checks
sur 1 103. Les 15 entrées sans coordonnées sont des entrées vanilla
sans source de collecte OotrR dans ce catalogue.

L’audit des fonds couvre les quatre checks précédemment détectés
hors des plans de Kokiri et des Bois Perdus, soit sept placements
en comptant les variantes d’âge et de scène. Le test Tk vérifie
l’accès depuis la plaine, les deux sorties du pont, le suivi simulé
de Link et la conservation de la coordonnée XYZ du coffre souterrain.

L’import du catalogue de 1 103 checks a été exécuté avec les 160
ressources de scène publiques déjà décodées. Le rapprochement par
identifiant et par type retrouve 286 checks supplémentaires, soit
1 068 checks positionnés. Les 35 autres restent consultables. Ce test
utilise les scènes publiques et ne couvre ni l’extraction depuis le NUP
ni les sources qui nécessitent les packs d’acteurs ou les événements binaires.

Les dix identifiants du Monde des rêves correspondent aux dix acteurs
de la salle intermédiaire. Les acteurs partagent la même position.
Le test d’interface couvre la navigation depuis le lit, le passage
en direct du musée à la salle, le menu des coffres superposés et
la disparition du marqueur en arène. Le suivi utilise ici des poses
simulées.

Les scènes publiques de la Citadelle et de la Chambre des Sages
confirment quatre des cinq placements du catalogue du Temple du Temps.
Les cinématiques donnent la position de Link pour les Flèches de
lumière et pour Links Pocket. Le test de l’interface couvre le passage
Citadelle–Temple à partir des coordonnées de Link, le suivi désactivé
et l’arrivée dans la Chambre des Sages. Le scan du NUP complet et
les transitions en partie restent à vérifier.

Les scènes publiques de la plaine placent la récompense de Talon
et quatre autres checks dans le périmètre du ranch. La vue enfant
affiche les cinq checks, la vue adulte les deux checks communs.
Le fragment de cœur se projette à huit pixels du trait sur le fond
de 650 pixels de large. Les vues et les deux sens du passage ont été
testés dans l’application. Le scan du NUP complet reste à vérifier.

Les deux scènes publiques du Temple de l’Eau placent les 20 checks du
catalogue. Sept marqueurs se projettent à 2 à 22 pixels du trait sur
des plans de 700 pixels et conservent leurs coordonnées natives.
Les tests couvrent l’accès depuis le lac adulte, les quatre plans
et le suivi simulé de Link sur la plateforme du coffre à l’est, près du
coffre de la carte, dans le couloir de Morpha et dans son bassin. Les
positions viennent des acteurs et des repères des scènes publiques.
Le scan du NUP complet et les transitions en partie restent à vérifier.

Les scènes publiques de la plaine donnent une position aux cinq checks
du catalogue du lac et à huit autres checks des environs. Avec la
Skulltula commune, cela donne huit checks enfant et six adulte. Cette
Skulltula se projette à 28 pixels du trait sur le plan de 650 pixels,
et le passage Gerudo se trouve au-delà du contour dessiné. Ils gardent
leurs coordonnées natives. Les passages ont été testés avec les scènes
publiques dans l’application, ainsi que le changement de vue de Link
dans une même scène. Le scan du NUP complet reste à vérifier.

Le croisement des scènes publiques du Temple de l’Esprit et du Colosse
situe les 41 checks du catalogue du temple. Trente-sept se répartissent
sur quatre plans, deux sont dans l’arène et deux sont sur les mains du
Colosse. Six marqueurs d’étage se projettent à 2 à 8 pixels du trait
sur des plans de 700 pixels de large. Les tests vérifient le passage
d’une main vers son étage et le suivi simulé de Link jusqu’à l’arène.
Le scan du NUP complet et les transitions en partie restent à vérifier.

Les quatre scènes publiques du Colosse du désert placent les 27 checks
du catalogue, avec 13 en vue enfant et 19 en vue adulte. Le coffre
souterrain utilise son accès en surface et conserve ses coordonnées
XYZ. La Grande Fée et une Skulltula se projettent à environ 7 et 5 pixels
du trait du fond de 650 pixels de large. Leurs coordonnées natives
restent affichées. Les deux sens du passage ont été vérifiés aux deux
âges. Le scan du NUP complet reste à vérifier.

Les quatre scènes publiques du Désert hanté placent les quatre checks
du catalogue. Le coffre et la Skulltula sont communs aux deux âges et
chaque âge a son ID de caisse. Les deux rails du guide contiennent les
mêmes quinze repères et points de contrôle. Les tests Tk vérifient le
tracé et l’accès adulte depuis la forteresse. Le scan du NUP et le trajet
en partie restent à vérifier.

Les deux scènes publiques du Centre d’entraînement Gerudo ont permis
de positionner 20 checks. Les deux coffres de la passerelle sont visibles
au-dessus du labyrinthe. Neuf entrées historiques du catalogue restent
sans position vérifiée. Aucun fond Field Atlas n’est publié pour la zone.
Les tests couvrent le passage depuis la forteresse, le suivi simulé de
Link entre niveaux et le retour en vue adulte. Le scan du NUP complet
reste à vérifier.

Les deux scènes publiques de la Forteresse Gerudo et la cinématique
de la carte Gerudo donnent une position à 26 des 30 checks du catalogue.
Tous les marqueurs positionnés tombent sur le dessin à 650 pixels de
large. Les quatre clés restent recherchables dans la liste. Le scan
du NUP complet et les transitions en jeu restent à vérifier.

Les quatre scènes publiques de la Vallée Gerudo placent les 32 checks
du catalogue, avec sept checks en vue enfant et 27 en vue adulte.
Deux rochers propres à chaque âge occupent le même emplacement, à
cinq pixels du contour sur le fond de 650 pixels de large. Les deux
entrées de grotte ont été recoupées avec les acteurs du jeu. Un test Tk
avec les scènes publiques a vérifié les deux sens du passage, le fond
des deux âges et le retour vers la plaine après la recherche d’un coffre
partagé. Le scan du NUP complet reste à vérifier.

L’audit des quatre scènes publiques du Château de Ganon retrouve les
six placements du catalogue. Deux utilisent le fond Field Atlas des abords.
Le dessin s’arrête avant la position de la Grande Fée, qui reste affichée
à ses coordonnées de jeu. Les quatre pots apparaissent dans le repère
de l’effondrement. Les tests Tk couvrent le passage adulte dans les deux
sens, le choix de la vue et le suivi de Link avec des positions simulées.
Le scan du NUP et les transitions en jeu restent à vérifier.

Les deux scènes publiques de l’intérieur du Château de Ganon placent
les dix-huit checks du catalogue. Dix-sept se trouvent dans les épreuves
et la clé du boss est au troisième étage de la tour. Les tests couvrent
les étages qui partagent les mêmes X/Z, la navigation depuis les abords
et le suivi simulé de Link avec l’option de changement automatique
activée ou désactivée. Aucun plan Field Atlas n’est publié pour
l’intérieur. Le contrôle en partie reste à faire.

Les deux scènes publiques du Château d’Hyrule placent les 14 checks
du catalogue. Le plan des abords contient onze positions, dont la
Grande Fée. La cour garde les coordonnées de la lettre et des deux
caisses sur une vue distincte. Les tests couvrent l’accès depuis la
Citadelle enfant, le retour et la synchronisation d’âge depuis la cour.
Le scan du NUP complet reste à vérifier pour ces zones.

Les quatre scènes publiques de la Citadelle placent les 61 checks du
catalogue, dont 58 en vue enfant et trois en vue adulte. Les deux passages
vers la plaine ont été recoupés. Le test du bowling vérifie que les
récompenses gardent deux identifiants pour un même emplacement.

Les deux scènes publiques du Temple de l’Ombre contiennent les 48 checks
du catalogue. Le chargement des quatre plans et l’entrée depuis le
cimetière ont été vérifiés dans l’application. Trois marqueurs sont à
1, 6 et 25 pixels du dessin à 700 pixels de large et conservent leurs
coordonnées de jeu. Bongo Bongo et son cœur apparaissent dans l’arène.
Le scan du NUP complet reste à contrôler pour ce donjon.

Les deux scènes publiques du Puits de Cocorico ont permis de positionner
les 42 checks du catalogue, dont 31 au premier niveau et 11 au niveau
profond. Deux placements sont entre 14 et 17 pixels à l’extérieur du
contour dessiné sur le plan de 700 pixels de large. Leurs coordonnées
d’acteur restent intactes. Le scan du NUP complet reste à vérifier.

Les deux scènes publiques du Temple de la Forêt contiennent les 25 checks
du catalogue. Les 23 marqueurs hors arène tombent sur les plans ou à un
pixel du dessin, sur des fonds de 700 pixels de large. Le test d’étage
couvre la vigne de l’entrée, le balcon de la cour, la salle tournante,
l’arène et le coffre de la clé du boss. Le scan du NUP complet reste à
contrôler pour le donjon.

Les deux scènes publiques de l’Arbre Mojo ont permis de positionner les
25 checks du catalogue. Les 19 marqueurs hors arène tombent sur le dessin
ou à moins de quatre pixels du contour pour des fonds de 700 pixels de
large. Les six checks de la salle 10 sont affichés dans l’arène. Les tests
vérifient l’usage du numéro de salle, la navigation depuis Kokiri et
l’affichage du plan du hall sans check. Le scan du NUP complet reste à
contrôler pour ce donjon.

Les deux scènes publiques de Jabu-Jabu contiennent les 21 checks du
catalogue de référence. Le recoupement place 2 checks au rez-de-chaussée,
7 au sous-sol, 4 à l’étage et 8 dans l’arène. Hors arène, 12 marqueurs
tombent sur le dessin de leur étage. Le coffre de la carte est à 17 pixels
du contour sur le fond du sous-sol de 700 pixels de large. Ses coordonnées
et son numéro de salle sont conservés. Les tests couvrent la réouverture
des métadonnées et le passage depuis la Fontaine enfant.

La Caverne de glace a été recoupée avec les deux scènes publiques et les
14 IDs du catalogue. Tous les placements sont dans le fond Field Atlas.
Sur l’image de 650 pixels de large, 13 marqueurs tombent sur le dessin
et le coffre de la salle 8 en est à 3 pixels. Le test Tk vérifie la vue
unique et le passage par la Fontaine adulte.


À la Fontaine Zora, les quatre ressources publiques et le catalogue
donnent 29 checks positionnés, avec 9 emplacements enfant et 22 adulte.
Chaque fond inclut l’entrée du Domaine. Le test d’alignement vérifie
la différence d’origine entre les deux fonds, et la navigation Tk
vérifie l’aller-retour entre la Fontaine et le Domaine. Les données
du NUP complet restent à contrôler pour les zones Zora.

Le Domaine Zora a été recoupé avec six ressources publiques et les 26 IDs
du catalogue. La boutique utilise les positions de rayon renvoyées par
OotrR. Le point de plongeon et le roi fournissent les deux repères
d’événement. Les deux variantes adultes partagent les mêmes passages.
Le test synthétique conserve un placement distinct tout en regroupant les
doublons des deux scènes adultes.

La rivière Zora a été recoupée sur les quatre scènes publiques du jeu.
Les 54 identifiants du catalogue sont positionnés dans le fond Field Atlas,
avec 40 placements enfant et 39 adulte. Dans chaque vue, le coffre et les
trois pots enterrés apparaissent à l’entrée de leur grotte. Les tests
vérifient les deux entrées du coffre, le point des grenouilles côté enfant
et le passage avec la plaine. Le scan du NUP complet reste à valider pour
cette zone.

Les tests Tk couvrent le dézoom vers la carte générale, la navigation par âge,
les raccourcis des Bois Perdus dans les deux sens et le suivi de Link avec ou
sans changement automatique de zone. Les tests du lecteur de Link couvrent
une image mémoire synthétique relocalisée, une transition sans changement
des flags de check, une structure inconnue et une seed différente.
Les projections Field Atlas de la plaine, du Bosquet sacré et de la rivière
Zora ont été recoupées avec les passages des scènes publiques.
Une session Tk a chargé les vrais fonds et l’illustration d’Hyrule. Le
lecteur direct de Link reste à valider dans une partie réelle sur émulateur.

Le catalogue de référence du Temple du Feu compte 40 checks. Les deux scènes
publiques et les résolveurs de placement en retrouvent 40, dont Volvagia et
son cœur. Les 38 autres marqueurs tombent sur le dessin de leur étage ou à
un pixel de celui-ci, sur des images de 700 pixels de large. Le troisième
étage, sans check dans cette seed, a été contrôlé sur trois repères physiques
et reste accessible. Le test Tk vérifie le passage depuis le cratère,
le filtrage par niveau et le retour à l’âge d’origine. Le NUP complet
et la mémoire en jeu n’ont pas été utilisés pour cette validation.

Le cratère du Péril a été recoupé avec les 37 IDs du catalogue. Le scan
local sans packs d’acteurs en a positionné cinq, dont les deux coffres
souterrains et la Grande Fée. Le fond est vérifié aux deux âges avec un
écart de 11 pixels sur la corniche sud sur 650 pixels de large. Le test Tk
vérifie que la liaison avec le Village Goron arrive au rez-de-chaussée.

Le recoupement de la caverne Dodongo avec le catalogue a retrouvé 30 IDs.
Le scan local sans packs d’acteurs en a positionné 19, dont les deux checks
de l’arène. L’erreur sur les repères indépendants est d’environ 8 pixels
au rez-de-chaussée et 1,3 à l’étage sur des fonds de 700 pixels de large.
Le test Tk vérifie la navigation entre les étages et le retour à l’âge suivi.

Les quatre ressources du Village Goron ont été recoupées avec les 52 IDs
du catalogue. Le scan local sans packs d’acteurs a positionné 19 IDs.
La galerie est, exclue du calcul d’alignement, est à 4,2 pixels du repère
projeté dans les deux vues de 650 × 695 pixels. Le test Tk vérifie le
filtrage par étage et sa conservation lors d’un changement d’âge.

Les quatre ressources publiques du mont du Péril contiennent les acteurs
correspondant à 29 des 31 IDs du catalogue local. Les deux vues ont les
quatre passages attendus. Ce recoupement vérifie les identifiants physiques
et les repères, avant le scan du NUP complet.
Les deux âges passent le contrôle du fond Field Atlas à l’entrée de la
caverne Dodongo, avec un écart de 6,4 pixels sur l’image de 650 × 1 603.
Le rapprochement des acteurs situe les six rubis de la grotte à Y ≈ 58,
sous la surface du sentier. Le test de projection rejette une entrée décalée.

Les fonds du cimetière ont passé le recalage automatique pour les deux âges.
Deux repères indépendants de l’ajustement valident l’alignement. Le test Tk
vérifie le filtrage de surface et l’ouverture d’un check souterrain par recherche.

À Cocorico, le catalogue local compte 76 IDs, dont 36 positionnés lors du
recoupement avec les six placements publics seuls. Le reste peut dépendre
des packs du NUP ou de correspondances d’événements. Les trois vues ont
passé le recalage Field Atlas et le contrôle indépendant du moulin
(écart d’environ 11 pixels sur un fond de 650 pixels de large). Les tests
vérifient la séparation des variantes et le passage à la vue sélectionnée
par le snapshot, y compris au retour vers une sauvegarde antérieure.

Les quatre Bancs publics de la plaine d’Hyrule ont permis de retrouver les
125 IDs du catalogue local. Une partie des positions dépend des packs
d’acteurs du NUP. Le recalage sur six repères, dont un exclu de l’ajustement,
donne un écart maximal de 15 pixels sur l’image source de 1 400 × 1 075 pour
les deux âges. Le test Tk du passage entre zones vérifie aussi l’aperçu au dézoom.

Au Bosquet sacré, l’alignement contrôlé à l’aide des placements publics
présente un écart maximal de 4,6 pixels sur 300 × 1 080, aux deux âges.
Le test de métadonnées vérifie la conservation de la position d’un coffre
et l’association de l’accès à la bonne ressource d’âge.

Les tests couvrent la réutilisation hors ligne du cache, le rejet d’un cache
endommagé, le choix entre deux marqueurs superposés et les deux récompenses
du Théâtre Mojo associées à l’entrée dans la vue Enfant.

L’import des Bois Perdus a été recoupé avec le catalogue réel et les
[placements publics](https://github.com/MrCheeze/oot-switch2-tools/tree/c9027ee50e7efd36cc3109d5990f170b7f0b4611/Banc/LostWood).
Les 13 IDs de la seed ont été retrouvés, dont neuf associés à des coordonnées
par ce recoupement. Le hash du rocher correspond aux deux âges dans les
Bancs publics. Sa lecture par le scanner complet nécessite le pack d’acteur
du NUP. Les tests Tk couvrent le changement de zone, le suivi d’âge, le
cloisonnement des listes et l’état du coffre commun. Cette vérification
ne couvre pas une session réelle dans les Bois Perdus.

Commande exécutée sous Linux avec Python :
`python -m unittest discover -s tests -v` — **8 tests réussis**.

Couverture : identifiant/label, projection X/Z et conservation Y, coordonnées
invalides/non finies, version et provenance, doublons, variantes par ressource,
positions manquantes, recherche insensible à la casse, catégories et statuts,
adaptation des états upstream par doublure, priorité completed, états inconnus,
snapshots, déconnexion/reconnexion, rollback, changement de seed et isolation
simulation/réel. Aucune dépendance upstream exécutée.

Non testé : scanner sur NUP réel, noms et positions réels, sauvegarde réelle,
mémoire du jeu, événements de l'interface OotrR, rendu graphique et Windows.
Les coordonnées (10,20,-30) du test sont fictives et explicitement synthétiques.

À ajouter : intégration avec la révision OotrR épinglée, catalogue de seed,
changement de sauvegarde dans l'adaptateur événementiel, interactions Tkinter,
validation réelle des axes/ressources et packaging Windows x64.

## Deuxième checkpoint

14 tests réussis sous Linux, dont 3 tests d'intégration Tk exécutés sur le bureau
partagé avec Python 3.12/Tk 9. Les tentatives initiales sans accès à l'écran ont
ignoré ces 3 tests ; la suite finale les a effectivement exécutés.

Ajouts : zoom ancré, cadrage et point dégénéré, simulation déconnectée/reconnectée,
recherche/sélection inter-ressources, recoloration immédiate du canvas, masquage des
récupérés, affichage des coordonnées absentes et isolation lors de l'import.
Un défaut de cadrage avant le premier Configure a été reproduit visuellement,
corrigé et couvert par assertion sur l'étendue des marqueurs après démarrage.

Contrôle manuel sur bureau Linux : lancement, cadrage, sélection d'un marqueur
et passage du vert au gris via « Récupéré », avec détails et horodatage mis à jour.
Workflow Windows configuré ; résultat à vérifier dans GitHub Actions. Pas de test
avec le vrai jeu ou de validation d'exécutable Windows à ce checkpoint.

Résultat CI confirmé : Windows portable preview, run 45064230917, commit
6928125049cc0941fda9599f06eb0578487e67a2 : tests Tk obligatoires, compilation
PyInstaller et upload tous réussis. Artifact 14770488765, 11 660 575 octets.
L'exécutable produit n'a pas été lancé manuellement : les tests exécutent les
sources sous Windows, puis le packaging est vérifié par le succès du build.

## Troisième checkpoint

14 tests passent localement sur 17 découverts. Les trois tests Tk sont ignorés
dans l'environnement sans écran. Les ajouts couvrent la jointure catalogue,
la recherche par alias, les checks sans position, le lancement de l'export CLI
avec scanner simulé, la protection contre l'écrasement et le repère de la grille.
L'appel au scanner avec un NUP réel reste à tester.

Les 17 tests, dont ceux de Tkinter, et la compilation portable réussissent sur
[Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45065577348).

Le parcours d’import Tk utilise un résultat synthétique. Le workflow Windows
lance aussi l’exécutable compilé et vérifie que le parseur OotrR embarqué
rejette un fichier de test invalide. Aucun NUP réel utilisé.

Les 18 tests et le lancement du scanner compilé réussissent sur
[Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45066737154).

Régression d’import reproduite avec deux positions distinctes pour le même
check dans la même ressource. Le test couvre l’export, la jointure au catalogue,
la relecture JSON, la projection et le statut partagé. La nouvelle version
reste à essayer avec le NUP qui a déclenché le signalement.

Les 19 tests et la vérification de l’exécutable compilé passent sur
[Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45067415834).

Le fond de carte est testé avec des repères synthétiques. Le test couvre la
projection X/Z et la séparation des variantes enfant et adulte. Le test Tk
vérifie l’ordre du fond et des checks ainsi que le changement de ressource.
Le rendu avec un NUP réel reste à confirmer.

La vue aérienne est testée sur une image synthétique. La couverture vérifie la
rotation, le rejet des trois repères alignés, la sauvegarde et la relecture,
le zoom et le déplacement, et le rendu Tk sous les checks pour la bonne ressource.

Les 24 tests et le build Windows passent dans
[GitHub Actions](https://github.com/Hylieno/Map-oot-rando/actions/runs/45068828832).

Le téléchargement et le rendu du fond publié par Field Atlas ont été vérifiés
sous Linux avec le fichier du site. Les tests automatisés rendent un SVG
synthétique hors ligne et vérifient le rejet d’un fichier dont l’empreinte diffère.
L’alignement avec une seed réelle reste à contrôler.

Les 26 tests et le build passent sur
[Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45069291402).

L’alignement automatique est testé avec les positions approximatives lues sur
la capture de la vue adulte. Ce montage vérifie aussi les refus pour manque de
repères ou incohérence. Le rendu final sur le NUP de l’utilisateur reste à vérifier.
Les 27 tests et le build passent sur
[Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45069636229).

La suite vérifie la fusion des couches, le masquage des checks hors du fond
et le chargement automatique du fond via un SVG synthétique. Le test de suivi
fait décoder des sauvegardes binaires synthétiques par le TrackerSession OotrR
épinglé. Il vérifie un déblocage par inventaire, la collecte, la restauration
d’une sauvegarde antérieure, une interruption et le refus d’une autre seed.

Les 32 tests, y compris le suivi OotrR sur sauvegarde synthétique, passent
sur Windows. L’exécutable compilé charge aussi le moteur et le monde de
logique épinglés. [Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45091882761)

L’alignement vérifie la géométrie des vues enfant et adulte à partir de repères
approximatifs lus sur les captures. Il accepte un repère isolé incohérent si
quatre autres concordent, et refuse des repères insuffisants ou incompatibles.
Cette reproduction reste distincte d’une validation avec le diagnostic exact.

Avec les métadonnées d’une seed complète créée par OotrR 0.8.0, le fond se
calibre pour les deux âges. Les 89 IDs du catalogue Kokiri ont des coordonnées,
ainsi qu’un coffre partagé avec Lost Woods. Quatre placements (deux par âge)
sont hors du périmètre du dessin et restent consultables. Le moteur épinglé
reconnaît la signature de logique et les indicateurs des 86 checks suivables
sur ces 90 IDs. Les indicateurs ont été vérifiés avec des sauvegardes binaires
synthétiques et les métadonnées réelles. Le ROMFS, le jeu et la sauvegarde réelle
n’ont pas été utilisés dans ce test.

Les 34 tests et le build portable avec OotrR 0.8.0 réussissent sur
[Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45093625991).

Le moteur de correction locale a été vérifié avec deux repères séparés et
un repère protégé. Les écarts qui nécessitent une déformation excessive
sont refusés. Sur le fond original et les deux vues de la seed fournie,
la distance image entre le marqueur du coffre de l’épée et le centre de
l’enclos passe de 31,4 à 1,3 pixels à la résolution 1 800 × 996. Cette mesure
compare le centre du marqueur et le motif reconnu dans le raster.
Les 105 placements couverts et les quatre hors du dessin restent identiques.

Sur l’image Questfern 1 400 × 709 et la seed réelle déjà fournie, les six
repères de la projection ont un résidu maximal de 6,0 pixels dans les deux
vues. En retirant chacun à tour de rôle, le plus grand écart est de 16,1 pixels.
La boutique, exclue du calcul, est à 12,3 pixels. Les 105 placements couverts
restent identiques. Reste à vérifier le jeu en direct et les secteurs sans
repère indépendant. Les tests synthétiques couvrent l’amorçage du fond préféré,
le rejet d’un repère indépendant incohérent et la projection d’un world file.

Les 40 tests et le build portable passent sur
[Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45095727521).

La comparaison sur la seed réelle privilégie une projection à échelle unique et
sans cisaillement. L’écart quadratique moyen des repères retirés et de la
boutique indépendante passe de 9,7 à 8,3 pixels. La boutique seule passe de 12,3
à 15,0 pixels. Il s’agit d’un meilleur compromis global, avec les mêmes
105 placements couverts. Les tests vérifient aussi les bords du parchemin et
le centrage d’un marqueur dans le repère de l’image.

Les 43 tests et le build portable passent sur
[Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45096561485).

Le marquage est testé sur deux sauvegardes binaires indépendantes avec OotrR,
avec refus sur un check suivi et sur une sauvegarde étrangère. Les quatre IDs
sans indicateur de la seed fournie se marquent et se décochent sur une sauvegarde
synthétique liée à cette seed. Le fichier de sauvegarde est inchangé.

Une sauvegarde binaire synthétique vérifie le passage enfant/adulte et un
rafraîchissement sans modification. Un test Tk vérifie le basculement et
le maintien du choix manuel. Le workflow ouvre aussi la fenêtre de
l’exécutable compilé et sélectionne puis marque un check simulé.

Les 48 tests Windows passent. Le job vérifie aussi le chargement du moteur
OotrR et ouvre la fenêtre de l’exécutable avant d’y sélectionner et marquer
un check simulé. [Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45097335491).

Le choix de dossier, l’exclusion d’un fichier étranger ou incomplet et le
changement de fichier le plus récent sont testés. Des snapshots mémoire
synthétiques traversent le vrai moteur OotrR et vérifient l’actualisation
avant sauvegarde, le repli partiel des coffres, la mauvaise seed et
la déconnexion. Aucun processus de jeu n’a été attaché pendant ces tests.

Les 51 tests et le build portable passent sur
[Windows CI](https://github.com/Hylieno/Map-oot-rando/actions/runs/45098305166).
Avec les métadonnées de la seed fournie, les 86 indicateurs ont également été
vérifiés via une mémoire synthétique au-dessus d’une sauvegarde non collectée.

## Mises à jour de l’application

La suite utilise des réponses GitHub et des ZIP synthétiques pour tester la
sélection de la release, l’intégrité et les chemins. Dans Tk, elle relance le
contrôle manuel après un échec réseau. Sous Windows, elle exécute le script
PowerShell sur des dossiers temporaires et vérifie l’attente de la fermeture,
le redémarrage, la restauration et la préservation d’une carte enregistrée.

Pour tester le téléchargement réel, ouvrir une version portable dotée de
l’outil de mise à jour et antérieure à la dernière release stable. Refuser
la proposition au démarrage, puis accepter via **Rechercher des mises à
jour**. Vérifier que la carte redémarre depuis le même dossier. Relancer
hors ligne, fermer l’avertissement et vérifier que la carte reste utilisable.
