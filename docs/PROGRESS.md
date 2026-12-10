# Compatibilité OotrR 0.8.8 — 10 décembre 2026

Le moteur embarqué et le build Windows ciblent OotrR 0.8.8 (`1a01d60`).
La carte utilise les positions du nouveau catalogue lorsqu’elles correspondent
aux acteurs du NUP local et que le scan ne localise pas déjà le check. La
préparation conserve le comportement choisi par la seed pour les
consommables. Le suivi distingue leur apparition de leur ramassage.

Les cartes exportées sous 0.8.5 et 0.8.7 restent lisibles. Le suivi des
seeds 0.8.0 et 0.8.4 à 0.8.7 vérifie l’empreinte de leurs règles avant
de les appliquer. Les données de restauration sont diffusées sous licence
MIT dans `map_oot_rando/assets/legacy-ootrr`.

Les vérifications ont été faites sous Linux avec le moteur 0.8.8. La
validation du portable Windows et l’essai d’une seed complète en jeu
restent à faire.

# Compatibilité OotrR v0.8.7 — 5 décembre 2026

Le scanner, le tracker et la build Windows ciblent OotrR
`553c00e1b8be2ae47da2d480ddc4ba328934d8c5`. L’import peut placer les
Skulltulas associés par le catalogue aux acteurs du NUP et reconnaît
les deux récompenses du marchand de Big Poes. Les cartes v0.8.5 restent
lisibles. Le suivi conserve les règles historiques selon l’empreinte
de la seed.

La préparation, l’import et le suivi sur données synthétiques sont
couverts par les tests locaux décrits dans [Validation](TESTING.md).
La confirmation en jeu et l’exécution du workflow Windows restent à faire.

# Suivi du déclenchement des checks — 28 novembre 2026

Le dernier diagnostic fourni confirme un signal pour les 1 088 checks
de la seed préparée, dont les quatre étals de Kokiri, les quatre clés
des cellules Gerudo et les deux pots de la salle 5 de Dodongo.
Le joueur n’a signalé aucun problème de collecte en jeu lors de son essai.
KF Shop Item 3 peut apparaître deux fois sur la carte Enfant car les
deux stocks ont des positions distinctes. Les marqueurs partagent le même check.

Le pack d’origine de ces deux pots sélectionne le cœur via un type
de butin, avec un champ de référence d’acteur vide. La révision 5
reconnaît ce type dans la table du cœur et utilise une référence d’acteur
propre à chaque pot pour suivre le ramassage. La quantité, la
probabilité et les autres propriétés de la table sont conservées.
La reconstruction a été testée pour les deux placements avec le pack
original et son dictionnaire de compression fournis par le joueur.
Les placements et les récompenses de ce test automatisé sont synthétiques.

La révision 4 reprend les correctifs de stock de Kokiri, suit les
références de butin des pots jusque dans les ressources du jeu et
cherche les indicateurs de collecte natifs des quatre clés dans les
scripts de leurs cellules. Le suivi des clés exige quatre indicateurs
distincts, persistants et initialement faux. La préparation conserve
le repli sur les événements de ramassage privés des acteurs.
Les tests couvrent ces entrées avec des ressources synthétiques.

La préparation reconnaît le stock réduit de Kokiri masqué par
l’indicateur de la seed et vérifie aussi la présence du marchand lié.
Le test applique la modification OotrR puis vérifie le signal de
l’étal actif. Les pots de Dodongo acceptent les définitions de butin
héritées dans le pack. Le diagnostic précise pourquoi chaque étal,
pot ou clé de cellule reste sans préparation lorsque sa ressource
ne correspond pas au signal attendu.

Le diagnostic de la seed préparée compte 569 signaux du mod et 248
rejets de graphe de ramassage. La préparation accepte maintenant un
graphe à plusieurs points d’entrée si une seule commande peut atteindre
l’action de récupération. Un test conserve l’autre commande à
l’identique et refuse un graphe où deux commandes mènent à cette action.

Une variante inconnue de l’événement de ramassage laisse le check
d’origine intact et la préparation continue pour les autres checks.
Le diagnostic indique son identifiant et l’acteur de la récompense.
Une seed sans nouveau signal compatible reste importable.

Lorsqu’une seule lecture mémoire est incomplète, la carte conserve les
collectes de la lecture précédente pour le même processus et la même
sauvegarde. Une seconde lecture incomplète utilise la sauvegarde.
Une lecture complète, un changement de processus ou un retour à
la sauvegarde peut rétablir l’état antérieur des checks.

L’import avec préparation peut reconstruire un ancien mod suivi à partir
de sa sauvegarde des originaux. Le test vérifie la conservation du mod
précédent après interruption, le refus d’un original modifié et la suppression
des ressources ajoutées par l’ancienne préparation. L’opération conserve les
fichiers de sauvegarde du jeu. Le redémarrage et une nouvelle partie
restent nécessaires pour utiliser le schéma d’indicateurs mis à jour.

Le diagnostic exporté après l’import inclut `collection_tracking`.
Il indique le signal de chaque check et les entrées sans signal fiable,
avec les mêmes règles que le suivi de sauvegarde. Le catalogue original
fourni contient 686 signaux natifs, 11 entrées qui partagent le signal de
leur emplacement physique et 391 entrées sans signal automatique fiable
avant préparation. Ces chiffres décrivent les indicateurs disponibles
et ne dépendent pas d’une partie jouée.

Les récompenses des personnages, des Grandes Fées et des minijeux
sont validées après leur remise. Les chansons suivent leur signal de
collecte, y compris avec un saut de scénario. Le déclenchement d’une
cinématique ou l’acceptation d’un achat Mojo laisse le check ouvert
jusqu’à la remise. Les tests vérifient aussi la reprise du dialogue et
la remise séparée des lots d’un minijeu. Une ancienne préparation
continue d’utiliser le signal natif OotrR quand il existe.

Les deux dernières entrées sans position du Gymnase Gerudo reprennent
le placement et le signal des coffres de la passerelle de l’épouvantail
et de la porte du Chant du Temps. OotrR 0.8.5 nomme le coffre de
l’épouvantail dans ses libellés. Le coffre de la porte porte la seule
clé native du côté droit du labyrinthe. Le catalogue fourni contient
les deux drapeaux d’ouverture. Les tests exercent les deux étages et
vérifient que chaque entrée suit uniquement l’ouverture de son coffre.

La préparation des deux pots de la salle 5 de Dodongo relie le rubis
bleu et le cœur de leur table de butin au même check par pot. Elle
conserve les règles de sélection et la probabilité de la table. Le
correctif s’applique si le pack contient une table de cœur reconnue.
Le test synthétique vérifie les deux récompenses, l’indépendance des
pots et le rejet d’une table dont le contenu diffère. Les ressources
du jeu et le ramassage restent à valider en partie.

Le tracker affiche la destruction d’une source dans le détail sans
valider la collecte. Dans la seed de référence, 367 drapeaux natifs de
consommables peuvent être écrits dès l’apparition de l’objet. Le tracker
utilise les nouveaux drapeaux préparés au ramassage pour ces checks.
Les anciens drapeaux expérimentaux de chute ou de défaite restent
insuffisants pour confirmer une collecte. L’ouverture des coffres garde
son signal natif.

La préparation peut suivre un article de boutique d’origine à partir des
actions natives de remise. Elle associe le type d’article et le numéro
d’étal au lien de vente du marchand. Chaque étal reçoit son propre
indicateur. Les 14 étals sans signal propre de la seed de référence
correspondent aux scènes examinées. Les stocks alternatifs de Kokiri
partagent l’indicateur si leurs conditions de présence sont opposées.
Le test synthétique vérifie les étals d’articles identiques, les variantes
de stock et le rejet d’un étal sans lien de vente. L’achat dans le jeu
reste à vérifier. Un refus avant la remise ne compte pas comme un achat.

La préparation peut ajouter un signal de collecte aux pots et buissons
qui conservent un consommable fixe d’origine. Elle vérifie l’identifiant
du placement, le type de source, l’absence de table de butin et le graphe
de ramassage. La préparation des clés de la forteresse Gerudo utilise le
graphe privé de la clé lorsque le pack déclare un événement compatible.
La scène confirme que ce même objet sert au drop et à la clé déjà posée
dans la cellule. Des ressources synthétiques couvrent les deux chemins de
préparation. Leur fonctionnement avec les packs du jeu reste à confirmer.

Neuf entrées du catalogue peuvent reprendre l’état automatique de leur
emplacement physique quand la seed contient les deux identifiants. Le
tracker peut aussi lire le drapeau natif de ramassage des deux Skulltulas
enfant du cratère quand la seed déclare ces drapeaux. Un changement
manuel et le retour à une sauvegarde antérieure sont couverts par les tests.

La préparation couvre aussi les objets au sol et les cœurs de boss lorsque
le dossier de la seed identifie leur placement exact. L’ouverture du
coffre enregistre sa collecte selon le comportement OotrR. Les lots de
minijeu sont enregistrés séparément à leur remise. Les tests synthétiques
couvrent un objet au sol et plusieurs lots séparés. Les achats refusés avant la confirmation
et les entrées du catalogue sans événement de remise ou placement vérifié
restent à traiter.

Les nouvelles préparations enregistrent les récompenses des sources
répétables et des Skulltulas au ramassage. Pour un petit consommable,
le mod retire l’écriture de collecte du démarrage de l’objet et
utilise la présentation de ramassage d’OotrR. Le graphe écrit
l’indicateur de la carte avant la vérification de capacité, puis
exécute le chemin de collecte d’origine. Le graphe de comportement
du jeton de Skulltula reste en place et son événement de ramassage
porte désormais l’indicateur propre au drop. Les tests synthétiques
couvrent le rubis d’un arbre, les consommables posés au sol et
deux Skulltulas qui donnent le même objet. Un essai en jeu avec le
mod d’origine préparé à nouveau reste nécessaire.

Pour l’objet placé à l’emplacement de la lettre du lac Hylia, la
préparation pose désormais l’indicateur dans le graphe privé de
ramassage avant la vérification de capacité. Le graphe de remise
et son indicateur OotrR restent en place. Les tests synthétiques
couvrent un rubis, des bombes et des noix Mojo. Les objets au sol
sans graphe privé continuent de dépendre du signal natif. Le
comportement en jeu avec une bourse ou une réserve pleine reste
à vérifier sur une nouvelle seed préparée.

La préparation d’une seed peut comptabiliser les checks d’une même
victoire avant le premier lot du bowling, du jeu de mémoire ou du tir
à cheval. Elle vérifie la chaîne déclarée par OotrR et garde les
indicateurs de collecte. Une victoire au bowling et une défaite sont
couverts par un test synthétique. Les Grandes Fées peuvent aussi être
suivies à partir de leur indicateur natif, posé avant l’attribution du
cadeau sur les seeds où OotrR a appliqué ce correctif.

Le diagnostic du jeu confirme que les sept appels des quatre pestes
Mojo uniques partagent un contrôle des rubis après « Oui ». Le jeu
entre ensuite dans le sous-événement qui remet la récompense. La
préparation pose désormais l’indicateur de chaque peste à cette
jonction, et laisse les branches d’annulation et de fonds insuffisants
intactes. La structure a été vérifiée dans la trace fournie et le graphe
modifié a été relu dans le test synthétique. L’écriture en jeu reste à
confirmer. En boutique, le contrôle de capacité qui bloque la sélection
intervient avant la demande de confirmation. Ce refus reste sans signal
automatique d’achat confirmé.

Le portable utilise désormais OotrR 0.8.5 (`d3fe85e`). La préparation
utilise la validation du manifeste d’OotrR et vérifie la présence des
données de suivi et du GameData requis. Les tests synthétiques couvrent
la préparation d’une seed 0.8.4 et la préparation sur place en 0.8.5 avec
une récompense piège. La préparation réelle en jeu reste à vérifier
avec une seed 0.8.5 complète.

Sur 160 ressources de scènes de référence, les deux versions
associent les mêmes 1 088 identifiants du catalogue de test, dont 1 086
localisés. Appliquer les 990 nouveaux libellés correspondant à ce
catalogue conserve les positions. Les pièges sont des récompenses
de checks existants. Deux checks déjà sans coordonnées au Gymnase
Gerudo restent à vérifier sur le jeu.

Le prototype `python -m map_oot_rando.trigger_seed jeu.nup seed sortie`
prépare une copie d’une seed OotrR 0.8.4 pour une nouvelle partie. Il ajoute
un indicateur distinct au lancement d’une récompense avec un événement
OotrR identifié et à l’apparition des objets privés des sources répétables.
La carte lit ces indicateurs en mémoire ou dans la sauvegarde. Le catalogue
fourni déclare des points d’instrumentation pour 553 checks, dont 50 arbres,
237 pots, 12 chansons et 31 checks de PNJ. La copie a été exercée sur des
ressources synthétiques. Une validation dans le jeu requiert le NUP et le
ROMFS correspondants. L’option expérimentale `--skulltulas` donne à chaque
Skulltula d’or son propre indicateur à la création de sa récompense. La
copie du mod relie le hash de chaque placement à une copie de son objet
récompense. Elle conserve le comportement et le signal de collecte de
l’objet. La seed fournie contient 98 identifiants de ce type, dont 43
partagent un rubis vert. Le test synthétique couvre deux Skulltulas ayant
le même objet, un placement partagé entre deux vues, un jeton natif, les
allocations de la copie et la lecture des indicateurs en mémoire et en
sauvegarde. Le jeu réel doit encore confirmer l’apparition de l’objet, la
validation avant le ramassage et la persistance après sauvegarde et
rechargement. Ce prototype cible OotrR 0.8.4 (révision `9bdc6d3`). Les autres
événements sans point d’entrée connu exigent un repère précis dans leur
propre logique.

La préparation reconnaît les sous-événements de texte et de conversion
progressive qu’OotrR peut intercaler entre une récompense et son indicateur
de collecte. Le cas de la Sérénade de l’eau à la Grande Fée (`Event174`)
est couvert par un test de régression avec les transformations d’OotrR.
Un événement dont la chaîne ne peut pas être vérifiée conserve le suivi
de collecte d’origine et laisse la préparation traiter les autres checks.

L’import propose la préparation sur place, à activer explicitement pour
une nouvelle partie. Il prépare les ressources avant de les publier,
sauvegarde les fichiers touchés et vérifie le mod final. L’opération
restaure les originaux si la validation échoue et sait récupérer une
préparation interrompue au prochain essai. Les tests synthétiques comparent
le mod préparé sur place à celui généré en copie et couvrent la réimportation.

La carte lit l’ouverture de coffre signalée par OotrR et les événements
de chanson identifiés. La mémoire et la sauvegarde fournissent ces
indicateurs selon leur disponibilité. Le détail indique aussi la
destruction d’une source en attente de confirmation de ramassage.
Les checks qui exposent un signal fiable de collecte dans OotrR l’utilisent.
La carte lit aussi l’événement de la récompense de Darunia quand la seed
expose la règle de suivi correspondante. Pour un check sans signal de
collecte fiable, **Confirmer la collecte** enregistre
une confirmation réversible, dans la carte, pour la seed et le fichier
de sauvegarde suivis.

# Audit de navigation — 26 novembre 2026

Le jeu des coffres de la Citadelle a sa propre vue schématique côté
enfant. Elle garde le coffre à sa position native et relie les portes
relevées dans la scène. La porte extérieure ouvre cette vue et le
marqueur de Link la suit lorsque Link entre ou ressort.

Dans le cimetière, la navigation utilise le même découpage pour les
checks et le suivi de Link. La salle du Chant du Soleil reste dans les
souterrains aux deux âges, y compris quand son sol remonte au-dessus de
la hauteur habituelle de la tombe de Dampé. Dans les donjons qui partagent
un plan entre enfant et adulte, les sorties utilisent l’âge détecté de
Link lorsque le suivi automatique est actif.

# Checkpoint — 25 novembre 2026

Le joueur a approuvé l’interface pour la première release portable Windows.
Le workflow produit un build vérifié sur `main`. Le développement se poursuit
sur `dev`.

Le démarrage affiche un accueil illustré qui attend les données de la seed.
Le guide d’import explique le choix du NUP mis à jour et du catalogue
`checks.json`. La carte, les filtres et le suivi utilisent un thème vert forêt
et or. L’enregistrement, l’ouverture et le diagnostic passent par le menu
Carte. La simulation est accessible aux tests par leurs fixtures.

Le joueur a confirmé le fonctionnement en jeu avec sa seed OotrR 0.8.4.
Le catalogue fourni a révélé douze checks de chansons sans marqueur.
Le scan les place désormais à partir des acteurs, des repères de scène et
de la position de Link dans la cinématique de Cocorico. Les 1 025 checks
randomisés de cette seed sont placés, pour 1 086 entrées sur 1 088 au total.
Les deux entrées historiques non randomisées du centre d’entraînement Gerudo
restent consultables dans leurs secteurs en l’absence de position confirmée.

Le diagnostic de la carte indique l’état du fond et le nombre de
placements par vue. Les fonds en attente ou indisponibles sont
identifiables dans le même rapport que les contrôles de couverture.
Un fond indisponible signale la cause dans la fenêtre et dans le
diagnostic. La vue schématique reste utilisable.

Le cadrage de la zone suivie garde le marqueur de Link visible
lorsque le fond Field Atlas finit de charger, même si le personnage
se trouve au-delà du bord du dessin.
Un zoom ou un déplacement effectué pendant le chargement reste
appliqué lorsque le fond apparaît.

Le marqueur de Link utilise la variante adulte de Cocorico chargée
en mémoire. Il ouvre la carte correspondante même si le suivi de
l’âge est désactivé. Si le nom de la scène n’indique pas la
variante, la carte utilise l’état transmis par OotrR.

Après une coupure de la lecture mémoire, le suivi automatique revient
sur la carte de Link à la reconnexion, même dans la zone qu’il occupait
avant la coupure. Un bref chargement avec la mémoire connectée
laisse la carte consultée à l’écran.

Le plan inférieur du centre d’entraînement Gerudo affiche les neuf
portes à petite clé à la position et selon l’orientation de leurs
acteurs. Les cartes déjà enregistrées retrouvent les portes à
l’ouverture lorsque leurs quatre repères du labyrinthe correspondent
aux coordonnées du jeu.

La résolution des checks par identifiant d’acteur couvre aussi les
ruches. Les anciennes seeds conservent ainsi le placement de leurs
ruches distinctes après le regroupement des variantes de Cocorico
introduit par OotrR 0.8.4. Le build embarque toujours OotrR 0.8.0
en attendant la validation d’un import complet avec la 0.8.4.

Dans le Puits de Cocorico, l’échelle ouest et le sol illusoire de
la salle du Poigneur relient les deux sous-sols sur la carte.
Dans la tour de Ganon, l’escalier du troisième étage ouvre le sommet
au repère d’entrée de la salle de Ganondorf.
Les autres passages relient la barrière des épreuves à l’accès
de la tour et aux trois étages.
Dans le château de Ganon, les six portes ouvrent leur vue d’épreuve.
Chaque vue affiche les checks de ses salles et un retour au plan général.
Le plan général conserve l’ensemble des checks des épreuves. Le suivi
de Link change de vue lorsqu’il entre dans une aile du château.
La transition utilise la position et l’orientation des six portes.
Les centres des 17 salles servent de repères et cadrent les vues
locales, même lorsqu’aucun check n’est affiché.
Les schémas relient les salles par les onze portes intérieures
identifiées dans les scènes du jeu.
Les six accès depuis le hall rejoignent la première salle de leur
épreuve sur le schéma.
Les cartes enregistrées avec les repères d’origine des portes et des
barrières affichent désormais ces tracés à l’ouverture.
Les cartes contenant déjà les liaisons intérieures retrouvent aussi
les traits du hall lorsque leurs coordonnées correspondent au jeu.
Le cadrage d’une vue schématique inclut la position courante de Link.

Dans le ventre de Jabu-Jabu, la salle des fosses, l’ascenseur d’Octo
et la porte de Barinade relient les quatre vues du donjon.

À l’intérieur de l’Arbre Mojo, les murs de lierre relient les étages
supérieurs. Deux toiles marquent les descentes jusqu’au sous-sol
profond, qui donne accès à l’arène de Gohma.
Dans la Caverne Dodongo, l’escalier ouest relie les deux niveaux.
La porte du Roi Dodongo ouvre l’arène au point de départ de la cinématique.

Dans le Temple de la Forêt, les ascenseurs du hall et de l’ouest,
le puits est et la porte de Ganon spectral relient cinq vues.
Dans le Temple du Feu, la porte de Volvagia ouvre la vue de l’arène
au point de départ de la cinématique.
Les passages entre les cinq étages suivent les repères de l’ascenseur
est, du labyrinthe et des salles supérieures. Le pilier du marteau
relie le deuxième étage au rez-de-chaussée.

Le Temple de l’Esprit relie ses étages par six passages cliquables.
Le couloir entre la salle de la statue et l’arène de Twinrova a sa
propre vue. Le suivi de Link distingue le couloir et l’arène.

Au quatrième sous-sol du Temple de l’Ombre, une flèche indique le
trajet du bateau à partir du rail lié à son acteur.
Trois liaisons entre sous-sols relient l’entrée à la salle du bateau.
La porte de Bongo Bongo ouvre l’arène et indique l’arrivée de la
cinématique. Depuis l’arène, un repère permet de revoir l’accès supérieur.

Le Temple de l’Eau indique les trois tablettes qui règlent le niveau
de l’eau. Chaque tablette apparaît à son étage sur le fond Field Atlas.
Trois liaisons cliquables relient les quatre niveaux autour du pilier
central, jusqu’au passage immergé du sous-sol.

Les 25 arènes du Monde des rêves sont disponibles dans le sélecteur.
Le marqueur de Link suit la ressource chargée, y compris lors du retour
à la salle intermédiaire.
La salle de Ganondorf et sa revanche affichent les 80 dalles d’origine
aux coordonnées de leurs acteurs.

Les portails de Ganon spectral, Volvagia, Morpha et Bongo Bongo
indiquent les retours adultes et les étapes par la Chambre des Sages.
Le retour de Volvagia inclut son passage par Cocorico.
La sortie de l’effondrement ouvre l’arène de Ganon. La vue distincte
affiche le périmètre, le point d’arrivée et la position de Link.
La salle de Ganondorf ouvre le début de la fuite. Le schéma affiche
neuf segments du trajet de Zelda jusqu’à la sortie.

Le portail de Twinrova ouvre le Colosse du désert adulte, directement
ou via la Chambre des Sages. Les deux trajets indiquent les points
d’arrivée de la cinématique.
Les trois premiers donjons disposent aussi de sorties depuis leurs arènes,
avec les deux arrivées possibles de Gohma et le retour du Roi Dodongo
aux deux âges.

Le tracé des Bois Perdus indique le sens du trajet vers le Bosquet
sacré. Neuf croix signalent les sorties qui ramènent à Kokiri, et la
porte principale a un point d’arrivée distinct.

Le choix de suivre Link entre les zones est conservé après la fermeture
de l’application. Le marqueur reste utilisable avec le suivi de zone
désactivé.
Un clic sur Link depuis la carte d’Hyrule ouvre sa vue actuelle,
y compris un étage ou une sous-zone.
La barre latérale affiche aussi cette vue et permet de l’ouvrir.

Le lit de Link, le réveil à Kokiri et l’entrée du défi des boss
indiquent leurs points d’arrivée dans le Monde des rêves et la forêt.
Le passage entre le Temple du Temps et la Chambre des Sages affiche
les arrivées de la cinématique, avec un retour dans la vue adulte.

L’audit des scènes publiques place 1 100 des 1 103 checks du catalogue
de référence. Les nouveaux emplacements couvrent le cratère du Péril,
la Forteresse Gerudo et le centre d’entraînement. Le coffre du plafond
caché est sur la passerelle du labyrinthe. Le don des Sages, le coffre
près de l’épouvantail et la clé libre du labyrinthe restent sans
coordonnées confirmées. Le détail indique leur secteur dans OotrR.
La sélection du coffre ou de la clé ouvre l’étage correspondant du
centre d’entraînement. La passerelle affiche le repère de l’épouvantail
aux coordonnées de son acteur.
Le repère de l’alcôve permet de passer entre le labyrinthe et la
passerelle au même point sur les deux vues.

En vue adulte, le moulin de Cocorico mène aux souterrains du cimetière.
Chaque sens indique le point d’arrivée du jeu.
Les deux trajets de la course de Dampé sont visibles dans la vue
souterraine adulte. La tombe et le passage de remontée relient cette
vue à la surface du cimetière.

La Citadelle, le Château d’Hyrule et le Château de Ganon indiquent
leurs points d’arrivée respectifs. Le passage vers l’intérieur du
château de Ganon indique aussi son arrivée dans les deux sens.

Les passages de Cocorico au cimetière et au mont du Péril indiquent
les points d’arrivée de Link. Les liaisons du mont avec le Village
Goron et le cratère, ainsi que leur raccourci, les indiquent aussi.

Le suivi laisse un cycle de lecture à la sauvegarde active lorsqu’elle
disparaît pendant son remplacement. Une sauvegarde plus récente de
la même seed reste prioritaire.

Le Domaine Zora indique les arrivées depuis la rivière, la Fontaine
et le lac Hylia, dans les deux sens.

La route Gerudo entre la vallée et le Colosse indique les arrivées
de la forteresse, du désert et du centre d’entraînement.

Les passages entre la plaine et le pont de Kokiri, la Citadelle, Cocorico,
la rivière Zora et la vallée Gerudo indiquent les arrivées des deux côtés.
Il en va de même entre la vallée Gerudo et le lac Hylia.
Les libellés des checks dégagent les passages, notamment celui de
Cocorico près du vendeur Mojo de la plaine.

Les deux passages entre la Fontaine Zora et la Caverne de glace
sont cliquables et indiquent leur arrivée. La Caverne Dodongo,
le Temple du Feu, le Temple de l’Ombre, le Puits et Jabu-Jabu
indiquent aussi leurs points d’arrivée dans les deux sens.

Les entrées principales des temples de la Forêt, de l’Esprit et de
l’Eau indiquent le point d’apparition de Link dans les deux sens.

Les zones voisines restent accessibles dans une fenêtre étroite.
La barre affiche un menu quand les destinations ne tiennent plus.
Les commandes de suivi et de mémoire peuvent aussi passer à la ligne.

Le raccourci Goron indique les deux apparitions possibles dans la galerie.
Le retour dans les Bois Perdus indique leur point commun.
Les entrées de Kokiri et du Bosquet sacré indiquent aussi l’arrivée de Link.
Le passage entre la forêt Kokiri et l’Arbre Mojo indique les arrivées
des deux côtés.

Les mains du Colosse placent l’anneau d’arrivée au point d’apparition
de Link dans la scène, dans les deux sens. Le raccourci entre les Bois
Perdus et la rivière Zora utilise aussi ses deux points d’apparition.

Les coffres et les Skulltulas indexés dans la table d’étages du jeu
utilisent leur étage natif sur les plans Field Atlas. L’import
privilégie les données de la mise à jour du NUP.

Le repère de l’organisateur du Monde des rêves ouvre le défi des boss
ou le retour au lit de Link à Kokiri.

Le piédestal du Temple du Temps et la plateforme de la Chambre des
Sages donnent accès à leur carte réciproque. Les checks sur ces
repères restent sélectionnables dans le menu.

Le suivi de Link au Temple de l’Eau affiche le premier étage sur la
plateforme du coffre à l’est et le rez-de-chaussée dès l’accès à Morpha.

Les passages indiquent la porte d’arrivée quand le repère de retour
est disponible. Le diagnostic compare les marqueurs aux contours
dessinés sur les fonds Field Atlas déjà chargés.

Le vendeur Mojo du cratère a un marqueur vérifié sur la vue enfant.
L’audit du catalogue compte 1 088 checks positionnés sur 1 103.

Un passage reste accessible depuis le menu des marqueurs quand un
check le recouvre. L’audit des scènes publiques place les 134 passages
qui disposent d’un fond dans les limites de leur plan.

La recherche indique la vue des résultats situés ailleurs. Quand un
résultat ouvre une zone dont le fond se charge, le marqueur reste
centré après l’arrivée du fond.

Le suivi attend un nouveau cycle lorsque le fichier suivi devient
temporairement illisible. Si la lecture échoue encore, il peut choisir
une autre sauvegarde lisible de la même seed. Un fichier remplacé
par une autre seed efface les états qu’il fournissait.
Cette attente s’applique aussi au réimport de la même seed pendant
l’écriture, si le dossier de sauvegardes est identique.

Un réimport de la même seed garde la vue en cours quand elle existe
dans la nouvelle carte. Le réglage de suivi de l’âge est conservé,
ainsi que le dernier état vérifié jusqu’à la reconnexion.

Le build Windows vérifie la priorité de la mise à jour sur le jeu
de base lors de l’import, les ressources conservées du jeu de base
et les marqueurs des deux âges dans la fenêtre.

La carte d’Hyrule ouvre les sous-zones de Kokiri et de la Citadelle
depuis leurs repères. Les boutons d’âge restent utilisables sur la
carte générale. Les libellés se placent autour des repères.

Le plan du centre d’entraînement Gerudo trace les liaisons entre
salles et passe par les portes du jeu. La porte de la salle de la
statue permet d’ouvrir la vue de la passerelle et de revenir.
Le build vérifie l’import complet d’un NUP synthétique, du décodage
des deux couches jusqu’aux coordonnées dans la vue enfant.

Trois entrées historiques du centre d’entraînement Gerudo reprennent
les positions de leurs coffres dans le remake. Le build de ce jalon
inclut le suivi de Link lors d’un changement de vue dans une même scène.

Seize checks de récompense supplémentaires ont une position vérifiée.
Cela comprend les cinq récompenses des Skulltulas à Cocorico, les
deux Gorons roulants, la remise de l’ocarina de Saria sur le pont et
l’ocarina du Temps près de la Citadelle.

Les quatre checks détectés hors des fonds de Kokiri et des Bois
Perdus sont couverts. La plaine ouvre la vue du pont et le coffre
des pestes Mojo indique son accès à la surface.

La recherche par identifiant d’acteur couvre désormais toutes les
zones. Sur le catalogue de 1 103 checks et les scènes publiques,
elle porte le total de positions de 782 à 1 068.

Le Monde des rêves est relié à la forêt Kokiri. Le musée et la salle
intermédiaire ont chacun une vue. Les dix coffres de la salle sont
positionnés selon la scène et gardent chacun leur état dans le tracker.

Le Temple du Temps s’ouvre depuis la Citadelle aux deux âges. L’épée
de légende, Sheik, les Flèches de lumière et la récompense de départ
ont des positions vérifiées sur les vues du temple et de la Chambre
des Sages. Le suivi de Link reconnaît ces vues.

Le ranch Lon Lon est raccordé à la plaine. Le fond Field Atlas s’ouvre
aux deux âges et affiche cinq checks distincts. Les coordonnées
de Link permettent de suivre le passage entre les deux vues.

Le Temple de l’Eau est relié au lac adulte. Ses 20 checks sont
positionnés sur quatre fonds Field Atlas, dont le bassin de Morpha
sur le plan du rez-de-chaussée. Le build de ce jalon inclut le lac
Hylia et le temple.

Le lac Hylia affiche son fond Field Atlas et 13 checks distincts.
La plaine, la Vallée Gerudo et le Domaine Zora sont reliés au lac.
Le suivi change de carte entre le lac et la plaine à partir des
coordonnées de Link.

Le Temple de l’Esprit est relié au Colosse par l’entrée principale et
les deux mains. Les 41 checks du catalogue sont positionnés. Quatre
plans couvrent les étages, un schéma couvre l’arène de Twinrova et les
deux coffres extérieurs restent sur la carte du Colosse. Le build de
ce jalon inclut le temple et ses passages.

Le Désert hanté est relié à la forteresse adulte et affiche les quatre
checks du catalogue. Les deux âges utilisent le tracé du guide lu dans
la scène. Le passage du Colosse du désert fonctionne dans les deux sens
et la zone affiche les 27 checks du catalogue sur un fond Field Atlas.
Le build de ce jalon inclut le désert et le Colosse.

Le Centre d’entraînement est accessible depuis la forteresse adulte.
Un schéma représente les salles et un deuxième affiche la passerelle
du labyrinthe. Vingt checks ont été placés. Les neuf entrées historiques
du catalogue restent dans la liste. Ce build réunit la Vallée Gerudo,
la Forteresse et le Centre d’entraînement.

La Forteresse Gerudo est reliée à la vallée adulte et charge son fond
Field Atlas. Vingt-six checks ont été placés. Pour les quatre clés, les
acteurs natifs sont localisés et le lien avec les noms des prisons dans
le catalogue OotrR reste à recouper.

La Vallée Gerudo est reliée à la plaine dans les deux âges et affiche
les 32 checks du catalogue. Le fond Field Atlas est commun. Les deux
grottes utilisent leurs entrées.

La Citadelle adulte mène aux abords du Château de Ganon, qui chargent
un plan Field Atlas. Les six checks du catalogue ont été placés. Le
suivi de Link et le sélecteur du château distinguent les abords et
l’effondrement. Le passage des abords mène à l’intérieur, où les six
épreuves et la tour sont représentées sur six vues schématiques. Les
dix-huit checks intérieurs sont positionnés. Le build de ce jalon inclut
les abords, l’intérieur et l’effondrement.

La Citadelle est reliée à la plaine d’Hyrule et affiche les 61 checks du
catalogue. Les vues enfant et adulte chargent les fonds et placements
correspondants. Depuis la vue enfant, le Château d’Hyrule ajoute 14
checks. Onze sont aux abords et trois dans la cour. Le build de ce
jalon inclut la Citadelle et le Château d’Hyrule.

Le Puits de Cocorico est relié au village. Ses 42 checks se répartissent
entre deux plans Field Atlas. Le niveau profond contient la Loupe et le
coffre de la carte.
Le Temple de l’Ombre est relié au cimetière et affiche 48 checks sur
quatre plans et une vue d’arène. Le build de ce jalon inclut les deux
donjons.

L’Arbre Mojo est accessible depuis Kokiri. Les cinq plans et la vue de
l’arène affichent les 25 checks du catalogue. L’étage garde son plan même
lorsqu’aucun check de la seed n’y est placé. Le Temple de la Forêt est
relié au Bosquet sacré et affiche aussi 25 checks. Le build de ce jalon
embarque les deux donjons.

La rivière Zora affiche les 54 checks du catalogue de référence. Les deux
vues gardent les placements propres à leur âge et l’accès aux Bois Perdus.
Un deuxième passage relie la rivière à la plaine d’Hyrule dans les deux sens.
Le Domaine Zora est accessible depuis la rivière. Ses 26 checks de référence
sont placés. Le plan Field Atlas est commun aux deux âges, avec les acteurs
du mini-jeu, de la boutique et du roi selon la scène. La Fontaine Zora
affiche les 29 checks de référence sur deux fonds alignés, avec le retour
vers le Domaine. Un build Windows a été produit pour les zones Zora.
La Caverne de glace ajoute 14 placements et un aller-retour vers la
Fontaine adulte. Jabu-Jabu est raccordé à la Fontaine enfant. Le donjon
affiche 21 checks sur trois plans Field Atlas et une vue d’arène.
Le build suivant inclut ces deux donjons.

Le dézoom ouvre la carte générale d’Hyrule. Les cartes locales utilisent
Field Atlas et les options de changement de fond ont été retirées. Le plan
des Bois Perdus indique l’itinéraire normal jusqu’au Bosquet sacré, ainsi
que les raccourcis pour le Village Goron et la rivière Zora. Les boutons
Enfant et Adulte sont séparés du sélecteur de zone. Le marqueur de Link peut
lire la position directement sur la connexion mémoire OotrR. Cocher la
position active le suivi mémoire. Le changement automatique de zone se
désactive séparément.


Le Temple du Feu est relié au cratère. Les cinq plans partagent un repère
commun et le sélecteur reste disponible même sur un étage vide de la seed.
Les 40 checks du catalogue de référence ont été retrouvés dans les scènes
publiques. L’arène de Volvagia utilise une vue schématique.

Le cratère du Péril est relié au mont et au rez-de-chaussée du Village Goron.
Le fond Field Atlas est validé aux deux âges, les grottes ont leur vue et
le check de la Grande Fée est repéré par l’ancre de sa fontaine.
La position du vendeur enfant provient de son acteur de dialogue.

La caverne Dodongo est reliée au mont du Péril. Les deux fonds Field Atlas
sont alignés indépendamment. L’arène présente deux checks avec leurs
coordonnées d’acteur et leurs IDs de suivi. Les étages sont communs aux
deux âges. Le retour au mont du Péril reprend le dernier âge choisi ou suivi.

Le Village Goron est relié au mont du Péril. Le fond est vérifié pour les
deux âges. Les quatre étages et la grotte séparent les checks selon leurs
coordonnées. La vue conserve l’étage lors d’un changement d’âge si cet
étage est disponible. Les deux checks des Gorons roulants restent à
associer à un emplacement vérifié.

Le mont du Péril est relié à Cocorico. Les vues enfant et adulte utilisent
un fond Field Atlas validé. Les six rupees enfouies de la seed de référence
appartiennent à la vue souterraine. Chaque mise à jour du code lance les tests Windows et
seuls les jalons marqués `[preview]` déclenchent aussi un build.

Le cimetière est accessible depuis Cocorico. Field Atlas fournit le fond
de surface. Les checks en sous-sol ont une vue schématique par âge.
Les contours des intérieurs de tombe restent à dessiner.

Cocorico est relié à la plaine. Ses fonds enfant et adulte de Field Atlas
s’alignent automatiquement. Le suivi bascule vers la variante après
l’incendie quand les données de la seed et de la partie confirment la
condition utilisée par OotrR. La validation en jeu reste à faire.

La plaine d’Hyrule est accessible depuis Kokiri et utilise la carte Questfern.
La vue des zones voisines s’ouvre au dézoom. Le fond est vérifié par âge et
utilise un repère indépendant. Certains checks sont physiquement dans les
sous-zones du Ranch ou du Lac, qui restent à représenter séparément.

Le Bosquet sacré est accessible depuis les Bois Perdus. Son fond Questfern
est calibré avec des repères physiques et le marqueur de chaque coffre
souterrain pointe vers l’entrée de sa grotte.

Le cache local réutilise les fonds Questfern vérifiés après le premier
téléchargement. Dans les Bois Perdus, les deux checks du Théâtre Mojo pointent
vers la même entrée pour l’âge enfant. Le menu des points superposés permet
de choisir les deux checks avec la souris.

Le suivi de Kokiri a été confirmé par l’utilisateur sur son build. L’import
couvre désormais aussi les Bois Perdus. Le coffre partagé conserve un état
unique et les cinq checks d’événements associés à des acteurs identifiables
utilisent leurs positions dans les Bancs. Le cadeau de Saria reste dans la
liste en attendant une représentation vérifiée.
Le schéma sans icônes est disponible. Une vue aérienne détaillée et la
navigation continue entre zones à la molette restent à valider.

Branche : `dev/kokiri-foundation`.
Upstream : `283d3ec0f161d32e168afac45e502442c1ffb081`.

Terminé : lecture intégrale AGENTS.md, inspection des branches, audit initial des
sept modules prioritaires, licence MIT vérifiée, socle métadonnées/projection/
recherche/filtres et états passifs codé. Huit tests synthétiques passent.

Fichiers ajoutés : README.md, .gitignore, map_oot_rando/{__init__,model,metadata,state}.py,
tests/test_foundation.py et les quatre documents docs demandés. AGENTS.md inchangé.

Limites : aucun NUP disponible, aucune coordonnée réelle vérifiée. Aucun écran,
aucune synchronisation réelle, aucun mode simulation interactif, aucun exécutable.
L'audit initial identifie les points d'intégration mais ne constitue pas une revue
exhaustive du code upstream. Le premier jalon Kokiri Forest n'est pas terminé.

Difficultés identifiées : nom lisible distinct de l'ID ; coordonnées non conservées
par les chemins de sérialisation inspectés ; résumé de connexion upstream textuel ;
nécessité de publier les états sans concurrence avec refresh.

## Reprise

1. Compléter un export local read-only depuis scan_world et joindre checks.json.
2. Ajouter une fenêtre Tkinter : ressources séparées, pan/zoom, sélection/recherche,
   filtres, détails et simulation clairement identifiée.
3. Brancher la publication au propriétaire de TrackerSession après tracker-update,
   sans second lecteur ; formaliser mode de connexion et reset de sauvegarde.
4. Vérifier coordonnées réelles et événements, puis configurer build Windows x64.

Prompt de reprise : « Lis AGENTS.md et docs/PROGRESS.md sur dev/kokiri-foundation.
Continue l'export et la carte Tkinter
Kokiri Forest sans inventer de coordonnées ou de nomenclature de checks. »

# Deuxième checkpoint — interface et simulation

Autorisation : « Go ». PR : https://github.com/Hylieno/Map-oot-rando/pull/1

Ajoutés : gui.py, __main__.py, view.py, simulation.py, tests/test_gui.py,
tests/test_view.py, packaging/launcher.py, .github/workflows/windows.yml.
README et les quatre documents de continuité mis à jour. AGENTS.md inchangé.

Fonctionnel : carte Tkinter, zoom/pan/cadrage, recherche globale et sélection,
détails XYZ, séparation par ressource, filtres, simulation des quatre états et
déconnexion/reconnexion. Import JSON versionné ; aucune coordonnée inventée dans
les données réelles. Les exemples sont explicitement fictifs.

Validation : 14 tests passent, dont 3 tests Tk réellement exécutés ; contrôle
visuel de sélection/recoloration effectué. Le cadrage initial a été corrigé.
Workflow de préversion Windows x64 ajouté ; exécutable pas encore validé sur Windows.

Restent : extraction réelle locale et jointure avec catalogue de seed, intégration
événementielle de TrackerSession sans lecteur concurrent, diagnostic exhaustif des
checks sans position, correspondance âge/étage et validation réelle de Kokiri Forest.
Ce jalon n'est donc toujours pas terminé. Aucune autre zone développée.

Reprise : continuer sur cette branche avec l'export local
read-only et l'intégration au propriétaire de TrackerSession. Examiner d'abord le
résultat du workflow Windows de la PR pour éviter une compilation redondante.

CI Windows confirmée réussie après ce checkpoint :
https://github.com/Hylieno/Map-oot-rando/actions/runs/45064230917
Artifact : https://github.com/Hylieno/Map-oot-rando/actions/runs/45064230917/artifacts/14770488765
Tests Tk Windows et build réussis ; exécutable packagé non lancé manuellement.

# Troisième checkpoint

La grille X/Z suit le zoom et le déplacement. Le nouvel export CLI appelle le
scanner OotrR local, joint le catalogue et produit un JSON lisible dans la carte.
Les checks sans correspondance restent recherchables et sont signalés par l'export.
La validation locale utilise des données synthétiques. L'essai sur NUP et seed
réels et le raccordement des événements TrackerSession restent à faire.
La branche et la PR #1 restent les points de reprise.

Fichiers principaux : export.py, metadata.py, model.py, view.py, gui.py,
tests/test_export.py et tests/test_view.py. La documentation des cinq fichiers
de continuité a été actualisée.

# Import depuis la version portable Windows

Le bouton d’import lit un NUP et un catalogue OotrR locaux en arrière-plan,
puis affiche la carte. Un bouton permet d’enregistrer le JSON pour le rouvrir
sans refaire le scan. Le build embarque le scanner OotrR épinglé et sa licence.
Un test Tk simule le parcours et le workflow vérifie le scanner compilé avec
un fichier invalide. La validation avec les fichiers réels reste à faire.

Le retour du premier import réel a révélé plusieurs placements d’un même check
dans une même ressource. Le modèle conserve les positions distinctes et rassemble
les entrées identiques à l’affichage. Chaque placement partage l’identifiant et
l’état du check. La liste indique les coordonnées pour choisir une variante.

Le fond de Kokiri Forest utilise maintenant les repères calculés par OotrR à
partir du scan local. Les volumes de pièces sont dessinés en rectangles et les
repères ponctuels en losanges. Les checks restent au premier plan et la carte
limite la superposition des libellés. Les anciens JSON restent lisibles avec
la grille. Un nouvel import est requis pour y ajouter les repères.

Le bouton « Ajouter une vue aérienne… » permet d’aligner une image locale vue
de dessus sur trois repères relevés dans le jeu. Le fond et les checks partagent
le zoom et le déplacement. Le JSON conserve l’image et son alignement par
ressource. Une image de référence reste nécessaire pour valider la vue Kokiri.

Le fond Kokiri publié par Field Atlas est proposé depuis sa source sur demande.
L’image SVG reste hébergée par Field Atlas. La carte utilise le calibrage à
trois points et conserve le fond dans le JSON local à l’enregistrement.

Le chargement de Field Atlas aligne désormais le dessin sur au moins quatre
maisons présentes dans la vue. Les centres dessinés sont des repères visuels
et l’ajustement affine est contrôlé sur toutes les maisons appariées. Si les
repères manquent ou divergent, le fond actuel est conservé.

Les couches Static et Dynamic sont réunies dans les vues Enfant et Adulte. Le
fond Field Atlas se charge en arrière-plan à l’ouverture d’une vue sans fond
enregistré. Les checks hors du dessin restent dans la liste et leurs
coordonnées d’origine sont préservées.

La carte lit maintenant progress.sav via TrackerSession et actualise les
statuts au fil des sauvegardes. Le lecteur mémoire reste désactivé. La jointure
prend aussi en charge les anciens IDs avec hash d’acteur et champ de patch.
Le rapport de diagnostic permet de transmettre les coordonnées sans fichier
du jeu, sauvegarde ou image. Validation sur les données de la seed réelle
toujours requise avant de déclarer le prototype final.

Le diagnostic réel a révélé que certains noms de maisons sont décalés par
le classement des pièces dans la vue Enfant. L’alignement utilise les repères
Adulte si les trois entrées communes confirment les mêmes coordonnées.
OotrR est épinglé sur le tag v0.8.0 (générateur 0.12.8) pour correspondre à
la seed testée. Les anciens exports de coordonnées restent compatibles.

Un deuxième niveau de calibrage corrige localement le fond Field Atlas
quand une correspondance fiable existe. Il est vérifié sur le coffre de
l’épée de la seed fournie et sur des tests génériques à plusieurs repères.
Les anciens fonds Field Atlas enregistrés se recalibrent à l’ouverture.

Atlas principal changé vers le fond Kokiri du menu de jeu publié par
Questfern. Projection validée avec la seed réelle et des repères exclus du
calcul. Les backgrounds déjà géoréférencés s’ouvrent par world file.

Le parchemin reste droit et se fond dans le fond uni au dézoom. Les checks
inconnus sont violets, avec un contour clair et un libellé contrasté. La
projection sélectionne le modèle qui prédit le mieux les repères omis.

Le suivi se reconnecte à la réouverture de la seed, sauf après arrêt explicite.
Les checks sans indicateur peuvent être marqués et décochés dans leurs détails.
La collecte réelle en jeu et la synchronisation mémoire restent à valider.

La vue Enfant ou Adulte suit désormais le drapeau d’âge de la sauvegarde,
lorsqu’il est présent. Le choix manuel d’une vue suspend ce suivi.

Le suivi choisit le dernier progress.sav valide dans le dossier sélectionné.
Le mode mémoire utilise maintenant LiveGameData et TrackerSession d’OotrR,
avec repli sur la sauvegarde. Le test avec un jeu réellement lancé reste à faire.

## Mises à jour de l’application

- La carte vérifie les releases au démarrage et à la demande depuis le bas
  de la fenêtre. Elle reste utilisable si GitHub est inaccessible.
- L’application portable Windows télécharge et vérifie le ZIP après
  confirmation. Elle redémarre après l’installation et tente de restaurer la
  version précédente en cas d’échec. Depuis les sources, le dialogue
  propose d’ouvrir la page des releases.
- Les tests couvrent le choix de la release, la validation du ZIP, une
  nouvelle vérification après une erreur et l’installation sur Windows.
  Le workflow vérifie que le programme empaqueté contient sa version et le
  script d’installation.
- La révision OotrR reste `553c00e1b8be2ae47da2d480ddc4ba328934d8c5`. Pour les
  anciennes versions de la carte, le premier ZIP doté de la mise à jour
  automatique doit être téléchargé manuellement.
