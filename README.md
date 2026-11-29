# 🛡️ No More Scorpion2lol — Outil de bannissement préventif (Modération)

Outil autonome pour Windows permettant aux **streameurs et modérateurs Twitch** de bannir automatiquement et en masse une liste connue de comptes multiples utilisés pour du harcèlement ciblé.

---

## ⚠️ Avertissement important (À lire avant utilisation)

> **Les pseudos présents dans la liste n'ont pas tous été vérifiés individuellement.**  
> En lançant ce programme, vous appliquez un bannissement définitif à l'ensemble des comptes actifs de cette liste sur la ou les chaînes sélectionnées. Assurez-vous d'avoir **entière confiance en la personne qui maintient la liste d'origine** (`Sayaniku`) avant d'exécuter l'outil.

---

## 📥 1. Comment télécharger le logiciel (Windows)

Vous n'avez **pas** besoin d'installer Python ni de toucher au code. Tout est regroupé dans un seul fichier exécutable (`.exe`).

1. Sur cette page GitHub, regardez la colonne de droite et cliquez sur la section **Releases** *(ou cliquez directement sur **[la dernière version ici](https://github.com/Nezolf/no-more-scorpion2lol/releases/latest)**)*.
2. En bas de la page de version, dans l'encadré **Assets**, cliquez sur **`NoMoreScorpion2lol.exe`** pour lancer le téléchargement.
3. Placez le fichier `NoMoreScorpion2lol.exe` dans un dossier dédié sur votre PC *(par exemple sur votre Bureau ou dans un dossier `Outils Twitch`)*, car il créera un petit fichier texte à côté de lui pour sauvegarder la liste.

---

## 🚀 2. Comment l'utiliser

### Étape A : Lancer le programme (Alerte Windows)
Double-cliquez sur **`NoMoreScorpion2lol.exe`**.

> 💡 **Windows bloque le lancement avec un écran bleu ?**  
> C'est normal : comme il s'agit d'un outil communautaire gratuit (non signé numériquement auprès de Microsoft), Windows affiche une protection par défaut.  
> Pour passer outre : cliquez sur **Informations complémentaires**, puis sur **Exécuter quand même**.

### Étape B : Suivre les instructions dans la fenêtre
1. **Mise à jour de la liste :** Tapez `o` (oui) puis appuyez sur `Entrée` pour télécharger la dernière version de la liste depuis GitHub et la décrypter automatiquement.
2. **Connexion à Twitch :** Votre navigateur internet va s'ouvrir automatiquement sur la page officielle de Twitch. Cliquez sur **Autoriser** pour permettre à l'outil de voir les chaînes où vous êtes modérateur et d'y appliquer des bans. *(Vous pouvez fermer l'onglet une fois le message de confirmation affiché).*
3. **Choix de la chaîne :** Le programme affiche votre propre chaîne ainsi que toutes celles où vous êtes modérateur. Tapez le **numéro** correspondant à la chaîne souhaitée *(ex: `2` ou `1,2` pour plusieurs chaînes)* et validez avec `Entrée`.
4. **Confirmation & Bannissement :** Confirmez en tapant `o`. L'outil va d'abord vérifier quels comptes existent encore sur Twitch, puis les bannir automatiquement en respectant les limites de vitesse de Twitch *(comptez environ 1 à 2 minutes pour 2 000 comptes)*.

---

## 🔒 Sécurité & Confidentialité

* **Zéro mot de passe demandé :** La connexion passe uniquement par le système officiel d'autorisation de Twitch (OAuth). Votre mot de passe n'est jamais demandé ni visible par le programme.
* **Exécution 100 % locale :** Le logiciel tourne uniquement sur votre ordinateur et communique exclusivement avec GitHub (pour récupérer la liste) et les serveurs officiels de Twitch.
* **Code source ouvert :** Le script complet est disponible directement dans ce dépôt pour toute personne souhaitant vérifier son fonctionnement avant utilisation.
