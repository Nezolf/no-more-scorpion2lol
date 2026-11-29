import http.server
import json
import os
import re
import socketserver
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser


CLIENT_ID = "4x61civ06qolkslb5spgmbs28emm3l"
RAW_GITHUB_URL = (
    "https://raw.githubusercontent.com/Sayaniku/pseudo-scorpion2lol/main/README.md"
)
LOCAL_FILE = "pseudos_decryptes.txt"
DECALAGE_CESAR = 5



def decoder_cesar(texte, decalage=DECALAGE_CESAR):
  resultat = []
  for char in texte:
    if "a" <= char <= "z":
      resultat.append(chr((ord(char) - ord("a") - decalage) % 26 + ord("a")))
    elif "A" <= char <= "Z":
      resultat.append(chr((ord(char) - ord("A") - decalage) % 26 + ord("A")))
    else:
      resultat.append(char)
  return "".join(resultat)


def mettre_a_jour_liste():
  print("\n[INFO] Téléchargement de la liste depuis GitHub...")
  try:
    req = urllib.request.urlopen(RAW_GITHUB_URL)
    contenu = req.read().decode("utf-8")
  except Exception as e:
    print(f"[ERREUR] Impossible de récupérer le fichier GitHub : {e}")
    return []

  match = re.search(r"```\s*(.*?)\s*```", contenu, re.DOTALL)
  if not match:
    print(
        "[ERREUR] Format du fichier GitHub invalide (bloc de code"
        " introuvable)."
    )
    return []

  lignes_chiffrees = match.group(1).strip().splitlines()
  pseudos_uniques = []
  vus = set()

  for ligne in lignes_chiffrees:
    pseudo = decoder_cesar(ligne.strip()).lower()
    if pseudo and pseudo not in vus:
      vus.add(pseudo)
      pseudos_uniques.append(pseudo)

  with open(LOCAL_FILE, "w", encoding="utf-8") as f:
    for p in pseudos_uniques:
      f.write(p + "\n")

  print(
      f"[OK] Liste mise à jour, décryptée et sauvegardée dans '{LOCAL_FILE}'"
      f" ({len(pseudos_uniques)} pseudos uniques)."
  )
  return pseudos_uniques


def charger_liste_locale():
  if not os.path.exists(LOCAL_FILE):
    return []
  with open(LOCAL_FILE, "r", encoding="utf-8") as f:
    return [line.strip().lower() for line in f if line.strip()]


class OAuthHandler(http.server.BaseHTTPRequestHandler):

  def log_message(self, format, *args):
    pass

  def do_GET(self):
    if self.path == "/":
      html = """
            <html><body style="font-family:sans-serif;background:#18181b;color:#efeff1;text-align:center;padding-top:50px;">
            <h2>Connexion en cours...</h2>
            <script>
                const hash = window.location.hash.substring(1);
                const params = new URLSearchParams(hash);
                const token = params.get('access_token');
                if (token) {
                    window.location.href = '/callback?token=' + token;
                } else {
                    document.body.innerHTML = '<h2>Erreur : Token introuvable ou autorisation refusée.</h2>';
                }
            </script>
            </body></html>
            """
      self.send_response(200)
      self.send_header("Content-type", "text/html; charset=utf-8")
      self.end_headers()
      self.wfile.write(html.encode("utf-8"))

    elif self.path.startswith("/callback"):
      query = urllib.parse.urlparse(self.path).query
      params = urllib.parse.parse_qs(query)
      if "token" in params:
        self.server.access_token = params["token"][0]
        html = """
                <html><body style="font-family:sans-serif;background:#18181b;color:#00f593;text-align:center;padding-top:50px;">
                <h2>Connexion Twitch réussie !</h2>
                <p style="color:#efeff1;">Tu peux fermer cet onglet et retourner sur le programme.</p>
                </body></html>
                """
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))


def authentifier_twitch():
  scopes = "user:read:moderated_channels moderator:manage:banned_users"

  # Tente le port 80 (http://localhost), sinon bascule sur 8080 (http://localhost:8080)
  server = None
  redirect_uri = "http://localhost"

  for port in (80, 8080):
    try:
      server = socketserver.TCPServer(("localhost", port), OAuthHandler)
      redirect_uri = (
          "http://localhost" if port == 80 else f"http://localhost:{port}"
      )
      break
    except OSError:
      continue

  if server is None:
    print(
        "[ERREUR] Impossible d'ouvrir un port local (80 ou 8080) pour la"
        " connexion Twitch."
    )
    return None

  auth_url = (
      "https://id.twitch.tv/oauth2/authorize"
      f"?client_id={CLIENT_ID}"
      f"&redirect_uri={urllib.parse.quote(redirect_uri)}"
      "&response_type=token"
      f"&scope={urllib.parse.quote(scopes)}"
  )

  print("\n[CONNEXION] Ouverture de ton navigateur pour te connecter à Twitch...")
  print(
      "Si le navigateur ne s'ouvre pas tout seul, copie ce lien :\n"
      f" {auth_url}\n"
  )

  server.access_token = None
  webbrowser.open(auth_url)

  while server.access_token is None:
    server.handle_request()

  token = server.access_token
  server.server_close()
  return token


def requete_twitch(endpoint, token, method="GET", data=None):
  url = f"https://api.twitch.tv/helix/{endpoint}"
  headers = {"Authorization": f"Bearer {token}", "Client-Id": CLIENT_ID}
  body = None
  if data is not None:
    headers["Content-Type"] = "application/json"
    body = json.dumps(data).encode("utf-8")

  req = urllib.request.Request(url, data=body, headers=headers, method=method)
  try:
    with urllib.request.urlopen(req) as resp:
      return resp.status, json.loads(resp.read().decode("utf-8"))
  except urllib.error.HTTPError as e:
    err_body = e.read().decode("utf-8")
    try:
      return e.code, json.loads(err_body)
    except Exception:
      return e.code, {"message": err_body}


def main():
  print("=" * 70)
  print("  OUTIL DE BANNISSEMENT DE MASSE TWITCH (MODÉRATION)")
  print("=" * 70)
  print(
      "\n[AVERTISSEMENT IMPORTANT]\n"
      "Les pseudos contenus dans cette liste n'ont PAS été vérifiés un par"
      " un.\n"
      "Avant de continuer, assure-toi d'avoir une entière confiance en la"
      " personne\n"
      "qui maintient cette liste (Sayaniku), car tous ces comptes seront"
      " bannis.\n"
  )
  print("=" * 70)

  if CLIENT_ID == "TON_CLIENT_ID_ICI":
    print(
        "\n[ERREUR CONFIG] Le CLIENT_ID n'a pas été configuré dans le script."
    )
    input("Appuie sur Entrée pour quitter...")
    return

  # 1. Mise à jour de la liste
  choix_maj = (
      input(
          "\nSouhaites-tu télécharger et mettre à jour la liste depuis GitHub"
          " ? (o/n) : "
      )
      .strip()
      .lower()
  )
  if choix_maj in ["o", "oui", "y", "yes"]:
    pseudos = mettre_a_jour_liste()
  else:
    pseudos = charger_liste_locale()
    if not pseudos:
      print(
          f"[INFO] Aucun fichier local '{LOCAL_FILE}' trouvé. Téléchargement"
          " obligatoire..."
      )
      pseudos = mettre_a_jour_liste()
    else:
      print(
          f"[OK] Liste locale chargée ({len(pseudos)} pseudos) depuis"
          f" '{LOCAL_FILE}'."
      )

  if not pseudos:
    print("[ARRÊT] Aucune liste de pseudos disponible.")
    input("Appuie sur Entrée pour quitter...")
    return

  # 2. Connexion Twitch
  token = authentifier_twitch()
  if not token:
    input("Appuie sur Entrée pour quitter...")
    return

  # Récupérer l'ID de l'utilisateur connecté
  status, user_data = requete_twitch("users", token)
  if status != 200 or not user_data.get("data"):
    print("[ERREUR] Impossible de récupérer les infos de ton compte Twitch.")
    input("Appuie sur Entrée pour quitter...")
    return

  mod_info = user_data["data"][0]
  mod_id = mod_info["id"]
  mod_name = mod_info["display_name"]
  print(f"\n[OK] Connecté en tant que : {mod_name}")

  # 3. Récupération des chaînes modérées + sa propre chaîne
  chaines = [
      {"id": mod_id, "name": f"{mod_name} (Ta propre chaîne)", "login": mod_name}
  ]

  cursor = ""
  while True:
    endpoint = f"moderation/channels?user_id={mod_id}&first=100"
    if cursor:
      endpoint += f"&after={cursor}"
    status, mod_data = requete_twitch(endpoint, token)
    if status == 200:
      for ch in mod_data.get("data", []):
        chaines.append({
            "id": ch["broadcaster_id"],
            "name": ch["broadcaster_name"],
            "login": ch["broadcaster_login"],
        })
      cursor = mod_data.get("pagination", {}).get("cursor", "")
      if not cursor:
        break
    else:
      break

  if len(chaines) == 1:
    print(
        "\n[INFO] Tu n'es modérateur sur aucune autre chaîne Twitch (uniquement"
        " la tienne est disponible)."
    )

  print("\nChaînes disponibles :")
  for idx, ch in enumerate(chaines, 1):
    print(f"  {idx}. {ch['name']}")

  selection = input(
      "\nEntre le(s) numéro(s) des chaînes où appliquer les bans (ex: 1 ou"
      " 1,2,3) : "
  ).strip()
  chaines_cibles = []
  for part in selection.split(","):
    part = part.strip()
    if part.isdigit():
      idx = int(part) - 1
      if 0 <= idx < len(chaines) and chaines[idx] not in chaines_cibles:
        chaines_cibles.append(chaines[idx])

  if not chaines_cibles:
    print("[ANNULÉ] Aucune chaîne valide sélectionnée.")
    input("Appuie sur Entrée pour quitter...")
    return

  noms_cibles = ", ".join([c["name"] for c in chaines_cibles])
  confirm = (
      input(
          f"\n⚠️ Tu vas bannir {len(pseudos)} comptes sur : {noms_cibles}.\n"
          "Es-tu sûr de vouloir lancer l'opération ? (o/n) : "
      )
      .strip()
      .lower()
  )

  if confirm not in ["o", "oui", "y", "yes"]:
    print("[ANNULÉ] Opération annulée.")
    input("Appuie sur Entrée pour quitter...")
    return

  # 4. Résolution des pseudos en IDs Twitch (par paquets de 100)
  print(
      "\n[ÉTAPE 1/2] Vérification de l'existence des comptes sur Twitch"
      " (conversion en IDs)..."
  )
  users_a_bannir = []
  taille_paquet = 100

  for i in range(0, len(pseudos), taille_paquet):
    paquet = pseudos[i : i + taille_paquet]
    paquet_valide = [p for p in paquet if re.match(r"^[a-z0-9_]{3,25}$", p)]
    if not paquet_valide:
      continue

    query = "&".join([f"login={p}" for p in paquet_valide])
    status, res = requete_twitch(f"users?{query}", token)
    if status == 200:
      for u in res.get("data", []):
        users_a_bannir.append((u["id"], u["login"]))

    print(
        f"  Progression analyse : {min(i + taille_paquet, len(pseudos))}/{len(pseudos)}"
        f" pseudos vérifiés ({len(users_a_bannir)} comptes existants trouvés)",
        end="\r",
    )

  print(
      f"\n[OK] {len(users_a_bannir)} comptes actifs trouvés sur Twitch (les"
      " autres sont déjà supprimés/bannis par Twitch)."
  )

  if not users_a_bannir:
    print("[FIN] Aucun compte actif à bannir !")
    input("Appuie sur Entrée pour quitter...")
    return

  # 5. Bannissement sur chaque chaîne sélectionnée
  print("\n[ÉTAPE 2/2] Lancement des bannissements...")
  raison = "Ban préventif (harcelement multicompte)"

  for ch in chaines_cibles:
    print(f"\n--- Traitement de la chaîne : {ch['name']} ---")
    bannis = 0
    deja_bannis = 0
    erreurs = 0

    for idx, (target_id, target_login) in enumerate(users_a_bannir, 1):
      if target_id == ch["id"] or target_id == mod_id:
        continue

      endpoint = (
          f"moderation/bans?broadcaster_id={ch['id']}&moderator_id={mod_id}"
      )
      payload = {"data": {"user_id": target_id, "reason": raison}}

      while True:
        status, res = requete_twitch(
            endpoint, token, method="POST", data=payload
        )
        if status == 200:
          bannis += 1
          break
        elif status == 400 and "already banned" in str(res).lower():
          deja_bannis += 1
          break
        elif status == 429:
          print(
              "\n  [PAUSE] Limite de requêtes Twitch atteinte, pause de 5"
              " secondes..."
          )
          time.sleep(5)
        else:
          erreurs += 1
          break

      print(
          f"  Progression : {idx}/{len(users_a_bannir)} | Nouveaux bans :"
          f" {bannis} | Déjà bannis : {deja_bannis} | Ignorés/Err : {erreurs}",
          end="\r",
      )
      time.sleep(0.25)

    print(
        f"\n[TERMINÉ pour {ch['name']}] Nouveaux bans : {bannis} | Déjà bannis"
        f" : {deja_bannis} | Erreurs : {erreurs}"
    )

  print("\nToutes les opérations sont terminées !")
  input("Appuie sur Entrée pour fermer le programme...")


if __name__ == "__main__":
  main()