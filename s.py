import sys
from datetime import datetime, timedelta
from PIL import Image, ImageDraw, ImageFont

# Constantes
NOM = "Emile Dubois--Darthenucq"
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
COULEURS_JOURS = ["#7FB3D5", "#76D7C4", "#F9E79F", "#F5B7B1", "#BB8FCE", "#FAD7A0", "#D5DBDB"]

HEURE_DEBUT = 8
HEURE_FIN = 20
HAUTEUR_HEURE = 50
LARGEUR_COLONNE = 130
MARGE_GAUCHE = 100
MARGE_HAUT = 140
LARGEUR_IMAGE = MARGE_GAUCHE + LARGEUR_COLONNE * 7 + 50
HAUTEUR_IMAGE = MARGE_HAUT + HAUTEUR_HEURE * (HEURE_FIN - HEURE_DEBUT) + 150

def get_current_week_dates(offset_weeks=0):
    today = datetime.today()
    start = today - timedelta(days=today.weekday(), weeks=offset_weeks)
    end = start + timedelta(days=6)
    return start, end

def parse_decimal_time(val):
    try:
        h = int(float(val))
        m = round((float(val) - h) * 100)
        return h * 60 + m
    except:
        return None

def format_minutes_to_hm(mins):
    h = mins // 60
    m = mins % 60
    return f"{h}h{m:02d}"

def draw_grid(draw, font, heures_range):
    for i, heure in enumerate(range(HEURE_DEBUT, HEURE_FIN + 1)):
        y = MARGE_HAUT + i * HAUTEUR_HEURE
        draw.line([(MARGE_GAUCHE, y), (LARGEUR_IMAGE - 50, y)], fill="#DDDDDD", width=1)
        draw.text((10, y - 10), f"{heure}h", font=font, fill="#555")
    for i in range(8):
        x = MARGE_GAUCHE + i * LARGEUR_COLONNE
        draw.line([(x, MARGE_HAUT), (x, HAUTEUR_IMAGE - 100)], fill="#CCCCCC", width=1)

def generer_image(emploi_du_temps, offset_weeks=0):
    date_debut, date_fin = get_current_week_dates(offset_weeks)
    nom_fichier = f"emploi_du_temps_{date_debut.strftime('%d-%m')}_{date_fin.strftime('%d-%m')}.png"

    image = Image.new("RGB", (LARGEUR_IMAGE, HAUTEUR_IMAGE), "white")
    draw = ImageDraw.Draw(image)

    try:
        font_titre = ImageFont.truetype("arial.ttf", 36)
        font_jour = ImageFont.truetype("arial.ttf", 20)
        font_heure = ImageFont.truetype("arial.ttf", 18)
        font_task = ImageFont.truetype("arial.ttf", 16)
    except IOError:
        font_titre = ImageFont.load_default()
        font_jour = ImageFont.load_default()
        font_heure = ImageFont.load_default()
        font_task = ImageFont.load_default()

    draw.text((MARGE_GAUCHE, 20), f"Emploi du temps - {NOM}", fill="black", font=font_titre)
    draw.text((MARGE_GAUCHE, 75), f"Semaine du {date_debut.strftime('%d/%m/%Y')} au {date_fin.strftime('%d/%m/%Y')}", fill="gray", font=font_jour)

    draw_grid(draw, font_heure, range(HEURE_DEBUT, HEURE_FIN + 1))

    total_minutes = 0

    for j, (minutes, tache) in enumerate(emploi_du_temps):
        x = MARGE_GAUCHE + j * LARGEUR_COLONNE
        jour = JOURS[j]
        couleur = COULEURS_JOURS[j]

        draw.text((x + 10, MARGE_HAUT - 30), jour, font=font_jour, fill="black")

        if minutes == 0:
            draw.text((x + 20, MARGE_HAUT + 10), "Vacances", font=font_jour, fill="#888888")
            continue

        total_minutes += minutes

        total_day_minutes = (HEURE_FIN - HEURE_DEBUT) * 60
        debut_minutes = HEURE_DEBUT * 60 + (total_day_minutes - minutes) // 2
        fin_minutes = debut_minutes + minutes

        y1 = MARGE_HAUT + int((debut_minutes - HEURE_DEBUT * 60) / total_day_minutes * (HAUTEUR_HEURE * (HEURE_FIN - HEURE_DEBUT)))
        y2 = MARGE_HAUT + int((fin_minutes - HEURE_DEBUT * 60) / total_day_minutes * (HAUTEUR_HEURE * (HEURE_FIN - HEURE_DEBUT)))

        draw.rectangle([x + 12, y1 + 2, x + LARGEUR_COLONNE - 8, y2 + 2], fill="#999999")
        draw.rectangle([x + 10, y1, x + LARGEUR_COLONNE - 10, y2], fill=couleur, outline="black")

        text_bbox = draw.textbbox((0, 0), tache, font=font_task)
        text_w = text_bbox[2] - text_bbox[0]
        text_h = text_bbox[3] - text_bbox[1]

        text_x = x + 10 + (LARGEUR_COLONNE - 20 - text_w) / 2
        text_y = y1 + (y2 - y1 - text_h) / 2
        draw.text((text_x, text_y), tache, font=font_task, fill="black")

        draw.text((x + 15, y2 + 5), f"{format_minutes_to_hm(debut_minutes)} - {format_minutes_to_hm(fin_minutes)}", font=font_heure, fill="black")

    total_h = format_minutes_to_hm(total_minutes)
    draw.text((MARGE_GAUCHE, HAUTEUR_IMAGE - 70), f"🕒 Total heures semaine : {total_h}", font=font_jour, fill="black")
    image.save(nom_fichier)
    print(f"✅ Image générée : {nom_fichier}")

def main():
    if len(sys.argv) not in [15, 16]:
        print(f"Erreur : le nombre d'arguments est incorrect (attendu 14 ou 15, reçu {len(sys.argv)-1})")
        print("Utilisation : python s.py [-1] <durée_lundi> <tâche_lundi> ... <durée_dimanche> <tâche_dimanche>")
        sys.exit(1)

    offset = 0
    arg_start_index = 1

    # Permettre n'importe quel entier négatif comme offset de semaine
    # Si le premier argument existe et est un entier négatif, alors offset = abs(valeur)
    # Sinon, offset = 0 (semaine en cours)
    if len(sys.argv) > 1:
        try:
            first_arg_int = int(sys.argv[1])
            if first_arg_int < 0:
                offset = abs(first_arg_int)
                arg_start_index = 2
        except ValueError:
            pass

    print(f"Arguments reçus : {sys.argv}")

    emploi_du_temps = []
    for i in range(arg_start_index, len(sys.argv), 2):
        minutes = parse_decimal_time(sys.argv[i])
        if minutes is None:
            print(f"Erreur : durée invalide '{sys.argv[i]}' (ex: 6.42)")
            sys.exit(1)
        nom_tache = sys.argv[i + 1]
        emploi_du_temps.append((minutes, nom_tache if nom_tache else "Vacances"))

    print(f"Emploi du temps préparé : {emploi_du_temps}")
    generer_image(emploi_du_temps, offset)

if __name__ == "__main__":
    main()
