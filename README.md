# NovaTV • France

## Lien TiviMate (dépôt public)

https://raw.githubusercontent.com/elchorizo2/NovaTV/main/novatv.m3u

## Accès rapide

Dans la liste principale, VOD suit la TNT. Le groupe Secours propose des variantes quand une autre source répond. TF1 privilégie le flux adaptatif Redge. Canal+ en clair dépend des plages de diffusion en clair. Les liens de secours sont à choisir manuellement.

- [VOD uniquement](https://raw.githubusercontent.com/elchorizo2/NovaTV/main/vod.m3u)
- [Direct uniquement](https://raw.githubusercontent.com/elchorizo2/NovaTV/main/direct.m3u)
- [TNT uniquement](https://raw.githubusercontent.com/elchorizo2/NovaTV/main/tnt.m3u)

Après une mise à jour, actualise la playlist dans le lecteur. Un groupe M3U ne garantit pas la création d’un onglet Films ou Séries.

## Sur Android TV
Dans TiviMate, ajoute une playlist M3U. Choisis le fichier novatv.m3u copié sur la TV ou sur une clé USB. Utilise direct.m3u pour les chaînes seules, tnt.m3u pour les principales ou vod.m3u pour les vidéos. Si ton lecteur ne propose pas de rubrique vidéo, cherche le groupe VOD après la TNT ou ouvre vod.m3u dans VLC. La langue des classiques varie. Les épisodes de Sherlock Holmes sont en VO.

Le guide est partiel. Si le lecteur ignore le guide intégré, ajoute cette source XMLTV dans les réglages EPG et affecte-la à la playlist.

https://epgshare01.online/epgshare01/epg_ripper_FR1.xml.gz

## Sur le Mac et l’iPhone
Pour un export ponctuel, ouvre index.html dans un navigateur sur ton Mac. Clique sur l’étoile pour placer une chaîne en tête, sur la coche pour la retirer. Le retrait groupé concerne les résultats visibles. Télécharge ta sélection et importe le fichier sur la TV. Les préférences sont mémorisées dans le navigateur lorsque le stockage est autorisé.

Pour disposer d’un lien sur le Wi-Fi de la maison, décompresse le dossier et lance Lancer.command sur Mac avec Python 3.10+ et curl. Tu peux aussi exécuter `python3 local.py` depuis le dossier dans Terminal. Autorise le réseau local uniquement sur ton réseau privé. Le Mac affiche deux liens.

1. Entre le lien ma-tv.m3u dans TiviMate comme adresse M3U.
2. Ouvre le lien iPhone complet dans Safari sur le même Wi-Fi. Choisis tes favoris, enregistre sur le Mac et actualise la playlist dans TiviMate.
3. Garde le Mac éveillé et le terminal ouvert pour les actualisations toutes les six heures. Ctrl+C arrête le serveur. Le lien iPhone est renouvelé au redémarrage. Si l’adresse IP du Mac change, modifie le lien TV. Une adresse 127.0.0.1 est uniquement accessible sur le Mac. Reconnecte le Wi-Fi et relance.

Toute personne du réseau peut lire la sélection. Garde le lien iPhone privé. Ne redirige pas le port 8790 sur Internet. Aucun flux vidéo ne transite par le Mac.

## Mise à jour
Le fichier copié est fixe. Pour le reconstruire, lance `python3 build.py` puis `python3 tests.py` depuis le dossier. GitHub Actions peut le faire toutes les six heures si le projet est publié avec .github/workflows/actualiser.yml et les droits en écriture. Les horaires peuvent varier. Utilise alors le lien Raw de novatv.m3u. L’export selection.json personnalise uniquement les directs à la prochaine construction. Toute sélection envoyée dans un dépôt public sera visible.

Le générateur filtre et dédoublonne les annuaires puis privilégie la résolution annoncée jusqu’à 1080p. Il vérifie les listes HLS et la signature de fichier MP4 dans les premiers octets. Un contrôle réussi ne garantit ni le décodage ni la disponibilité en France. Si trop de chaînes disparaissent, la publication s’arrête. Certains diffuseurs imposent des restrictions géographiques ou horaires. Utilise uniquement les flux auxquels tu as droit.

## Sources
- [ParaTV](https://github.com/Paradise-91/ParaTV) et [Pluto FR](https://github.com/BuddyChewChew/app-m3u-generator)
- [Doubo Public Channel Directory](https://github.com/streamline-iptv/iptv-playlists) sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Sélection française filtrée, renommée, dédoublonnée et reclassée.
- [EPGShare01](https://epgshare01.online/), [Internet Archive](https://archive.org/), [index de films](https://github.com/dearbulut/iptv) et [Blender Studio](https://studio.blender.org/films/).
Les programmes et logos restent la propriété de leurs ayants droit. Aucun média n’est inclus dans le dossier.
