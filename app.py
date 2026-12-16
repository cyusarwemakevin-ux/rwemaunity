from flask import Flask, request, redirect, url_for, session, flash, render_template_string, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from datetime import date, datetime, timedelta, timezone
from markupsafe import Markup
from sqlalchemy import UniqueConstraint, inspect, text
from sqlalchemy.exc import SQLAlchemyError
import calendar
import io
import os
import math
import uuid
from urllib.parse import urlsplit

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key-before-deployment")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL") or "sqlite:///karate_club.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

SPORTS = ["Karate", "Acrobats", "Gymnastics", "Traditional Troupe"]
BELTS = ["White Belt", "Yellow Belt", "Orange Belt", "Green Belt",
         "Blue Belt", "Brown Belt", "Black Belt"]
ATTENDANCE_STATUSES = ["Present", "Absent", "Late"]
MEDALS = ["Gold", "Silver", "Bronze"]
WHATSAPP_NUMBER = "250782287587"
MAX_LOGO_SIZE = 2 * 1024 * 1024
LOGO_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
MAX_GALLERY_PHOTO_SIZE = 5 * 1024 * 1024
MAX_COACH_PHOTO_SIZE = 5 * 1024 * 1024
MAX_CERTIFICATE_SIZE = 10 * 1024 * 1024
CERTIFICATE_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}
CERTIFICATE_MIME_TYPES = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}
MAX_LEARNING_UPLOAD_SIZE = 50 * 1024 * 1024
LEARNING_RESOURCE_EXTENSIONS = {".mp4", ".webm", ".mov", ".pdf", ".png", ".jpg", ".jpeg", ".webp"}
EVENT_TYPES = ["Competition", "Seminar", "Graduation", "Meeting", "Special Event"]
MAX_GALLERY_UPLOAD_SIZE = 20 * 1024 * 1024
MAX_GALLERY_PHOTOS = 10
EQUIPMENT_CATEGORIES = ["Uniform", "Belt", "Protective Equipment", "Other"]
LANGUAGES = {
    "en": "English",
    "rw": "Kinyarwanda",
    "fr": "Français",
    "sw": "Kiswahili",
}
TRANSLATIONS = {
    "rw": {
        "Home": "Ahabanza", "News": "Amakuru", "Schedule": "Gahunda",
        "Activities": "Ibikorwa", "Gallery": "Amafoto", "Coaches": "Abatoza",
        "Belts": "Imikandara", "About": "Ibyerekeye", "Dashboard": "Imbonerahamwe",
        "Messages": "Ubutumwa", "Logout": "Sohoka", "Register": "Iyandikishe",
        "Login": "Injira", "Select language": "Hitamo ururimi", "Apply language": "Hindura ururimi",
        "Discipline • Respect • Strength • Excellence": "Ikinyabupfura • Icyubahiro • Imbaraga • Ubuhanga",
        "Train • Grow • Achieve": "Itoze • Tera imbere • Geraho",
        "Build": "Wubake", "Confidence": "Icyizere", "at": "muri",
        "Professional martial arts and youth development programs built on discipline, respect and excellence.": "Amahugurwa y'imikino njyarugamba n'iterambere ry'urubyiruko ashingiye ku kinyabupfura, icyubahiro n'ubuhanga.",
        "Register your child": "Iyandikishe umwana wawe", "Explore belt levels": "Reba ibyiciro by'imikandara",
        "Our purpose": "Intego yacu", "More than training - a foundation for life.": "Amahugurwa arenze siporo: ni umusingi w'ubuzima.",
        "Our Vision": "Icyerekezo cyacu",
        "To develop disciplined, confident and responsible young people through martial arts, sports and cultural activities.": "Guteza imbere urubyiruko rufite ikinyabupfura, icyizere n'inshingano binyuze mu mikino njyarugamba, siporo n'umuco.",
        "Our Mission": "Inshingano yacu",
        "To provide quality sports training that promotes respect, teamwork, physical fitness and personal development.": "Gutanga amahugurwa meza ya siporo ateza imbere icyubahiro, gukorera hamwe, ubuzima bwiza n'iterambere bwite.",
        "Our programs": "Porogaramu zacu", "Find the right activity for every learner.": "Hitamo igikorwa kibereye buri munyeshuri.",
        "Develop strong technique, confidence and character with guided training.": "Teza imbere ubuhanga, icyizere n'imico myiza binyuze mu mahugurwa ayobowe.",
        "Join program": "Jya muri porogaramu", "Latest announcements": "Amatangazo aheruka",
        "Stay informed about academy updates.": "Menya amakuru mashya y'ikigo.",
        "No announcements available.": "Nta matangazo ahari.",
        "Parent registration": "Iyandikishe nk'umubyeyi", "Strong skills.": "Ubuhanga bukomeye.",
        "Stronger character.": "Imico irushijeho kuba myiza.",
        "Give your child a positive place to learn, move and grow through sport.": "Ha umwana wawe ahantu heza ho kwiga, gukora siporo no gutera imbere.",
        "Training that builds focus and confidence": "Amahugurwa ateza imbere kwibanda n'icyizere",
        "Karate and cultural sports programs": "Porogaramu za karate n'imikino gakondo",
        "Stay connected through your parent account": "Komeza kuvugana ukoresheje konti y'umubyeyi",
        "Create your account": "Fungura konti yawe",
        "Start with your details and add your child to an academy program.": "Tanga amakuru yawe maze wongere umwana muri porogaramu y'ikigo.",
        "Parent's full name": "Amazina yose y'umubyeyi", "Child's full name": "Amazina yose y'umwana",
        "Email address": "Aderesi ya imeri", "Telephone number": "Nimero ya telefoni",
        "Password (minimum 8 characters)": "Ijambo ry'ibanga (inyuguti nibura 8)",
        "Select program": "Hitamo porogaramu", "Choose program": "Hitamo porogaramu",
        "Sex": "Igitsina", "Select sex": "Hitamo igitsina", "Location": "Ahantu",
        "Academic level / age": "Icyiciro cy'amashuri / imyaka",
        "e.g. Primary 4 or 12 years": "urugero: umwaka wa 4 cyangwa imyaka 12",
        "Already registered?": "Wiyandikishije mbere?", "Log in": "Injira",
        "Welcome to the academy": "Murakaza neza mu kigo",
        "Your journey.": "Urugendo rwawe.", "Your progress.": "Iterambere ryawe.",
        "Sign in to stay connected with your training, account information and the Unity Karate Academy community.": "Injira ukomeze gukurikirana amahugurwa yawe, amakuru ya konti n'umuryango wa Unity Karate Academy.",
        "Check your program and account details": "Reba porogaramu yawe n'amakuru ya konti",
        "Keep up with schedules and announcements": "Kurikirana gahunda n'amatangazo",
        "Contact the academy team": "Vugana n'itsinda ry'ikigo",
        "Member access": "Kwinjira kw'abanyamuryango", "Welcome back": "Urakaza neza",
        "Log in to access your academy account.": "Injira ukoresheje konti yawe y'ikigo.",
        "Your account is protected by secure password authentication.": "Konti yawe irinzwe n'ijambo ry'ibanga.",
        "New to the academy?": "Ni ubwa mbere mu kigo?", "Create an account": "Fungura konti",
        "Administrator Dashboard": "Imbonerahamwe y'ubuyobozi", "Accounts": "Konti",
        "Students": "Abanyeshuri", "Payments": "Kwishyura", "Announcements": "Amatangazo",
        "Management Panel": "Ibikorwa by'ubuyobozi", "Manage Students": "Genzura abanyeshuri",
        "Academy logo": "Ikirango cy'ikigo", "Create Staff Account": "Fungura konti y'umukozi",
        "Manage Students and Belt Levels": "Genzura abanyeshuri n'imikandara",
        "Child": "Umwana", "Parent": "Umubyeyi", "Sport": "Siporo", "Update": "Hindura",
        "Save": "Bika", "No students registered.": "Nta banyeshuri biyandikishije.",
        "Parent Dashboard": "Imbonerahamwe y'umubyeyi", "Your Children": "Abana bawe",
        "Accountant Dashboard": "Imbonerahamwe y'umucungamari",
        "Club Announcements": "Amatangazo y'ikigo", "Publish Announcement": "Tangaza amakuru",
        "Title": "Umutwe", "Announcement": "Itangazo", "PUBLISH": "TANGAZA",
        "Training Day Schedule": "Gahunda y'imyitozo", "Add Schedule": "Ongeraho gahunda",
        "Day": "Umunsi", "Starting Time": "Igihe cyo gutangira", "Ending Time": "Igihe cyo kurangiza",
        "No schedules yet.": "Nta gahunda irashyirwaho.",
        "Payment Management": "Genzura ubwishyu", "Record Student Payment": "Andika ubwishyu bw'umunyeshuri",
        "Payment History": "Amateka y'ubwishyu", "Select Student": "Hitamo umunyeshuri",
        "Amount (RWF)": "Amafaranga (RWF)", "Payment Method": "Uburyo bwo kwishyura",
        "Payment Reference": "Inomero y'ubwishyu", "RECORD PAYMENT": "ANDIKA UBUISHYU",
        "No payments recorded.": "Nta bwishyu bwanditswe.",
        "Club Entertainment and Activities": "Imyidagaduro n'ibikorwa by'ikigo",
        "Add Activity": "Ongeraho igikorwa", "Activity Title": "Umutwe w'igikorwa",
        "Description": "Ibisobanuro", "Activity Date": "Itariki y'igikorwa",
        "ADD ACTIVITY": "ONGERAHO IGIKORWA", "No activities available.": "Nta bikorwa bihari.",
        "Our Coaches and Their History": "Abatoza bacu n'amateka yabo",
        "Add Coach": "Ongeraho umutoza", "Coach Full Name": "Amazina yose y'umutoza",
        "Specialization": "Umwihariko", "Experience": "Uburambe",
        "Biography and History": "Ubuzima n'amateka", "ADD COACH": "ONGERAHO UMUTOZA",
        "No coaches registered.": "Nta batoza biyandikishije.",
        "Messages": "Ubutumwa", "Send a Message": "Ohereza ubutumwa",
        "Write your message...": "Andika ubutumwa bwawe...", "SEND MESSAGE": "OHEREZA UBUTUMWA",
        "Message History": "Amateka y'ubutumwa", "Help and Support": "Ubufasha n'ubuyobozi",
        "Our Club History": "Amateka y'ikigo", "Our Values": "Indangagaciro zacu",
        "Karate Levels and Belts": "Inzego za karate n'imikandara",
        "Connect With Our Club": "Tuvugishe", "Sports photo gallery": "Amafoto ya siporo",
        "Explore moments from training, competitions and academy activities, organized by sport.": "Reba amafoto y'imyitozo, amarushanwa n'ibikorwa by'ikigo, ashyizwe mu byiciro bya siporo.",
        "Upload sports photos": "Ongeraho amafoto ya siporo",
        "Choose a sport for this group of images. Upload up to 10 PNG, JPG or WebP photos, 5 MB each (20 MB total).": "Hitamo siporo y'aya mafoto. Ongeraho amafoto agera kuri 10 ya PNG, JPG cyangwa WebP, buri foto itarengeje 5 MB (20 MB yose hamwe).",
        "Caption (optional)": "Ibisobanuro (si ngombwa)", "Add a note about these photos": "Andika ibisobanuro by'aya mafoto",
        "Select photos": "Hitamo amafoto", "Upload photos": "Ongeraho amafoto",
        "No sports photos yet": "Nta mafoto ya siporo arahari",
        "Academy photos will appear here after they are uploaded.": "Amafoto y'ikigo azagaragara hano amaze gushyirwaho.",
        "Facebook": "Facebook", "Instagram": "Instagram", "YouTube": "YouTube",
        "Please complete all registration fields.": "Uzuza ahantu hose ho kwiyandikisha.",
        "Password must contain at least 8 characters.": "Ijambo ry'ibanga rigomba kugira inyuguti nibura 8.",
        "Registration successful. Please log in.": "Kwiyandikisha byagenze neza. Injira.",
        "Incorrect email or password.": "Imeri cyangwa ijambo ry'ibanga si byo.",
        "Please log in first.": "Banza winjire.", "You have logged out.": "Wasohotse muri konti.",
        "Upload a logo (PNG, JPG or WebP; maximum 2 MB)": "Ongeraho ikirango (PNG, JPG cyangwa WebP; ntikirenge 2 MB)",
        "Upload photos": "Ongeraho amafoto", "Chat on WhatsApp": "Twandikire kuri WhatsApp",
        "Chat with Unity Karate Academy on WhatsApp": "Vugana na Unity Karate Academy kuri WhatsApp",
        "Karate": "Karate", "Acrobats": "Abakora imikino y'ubuhanga",
        "Gymnastics": "Imikino ngororamubiri", "Traditional Troupe": "Itsinda ry'umuco",
        "Male": "Gabo", "Female": "Gore",
        "Please select valid options.": "Hitamo amahitamo yemewe.",
        "This email address is already registered.": "Iyi imeri yamaze kwandikwa.",
        "Please select a supported language.": "Hitamo ururimi rushyigikiwe.",
        "Monday": "Kuwa mbere", "Tuesday": "Kuwa kabiri", "Wednesday": "Kuwa gatatu",
        "Thursday": "Kuwa kane", "Friday": "Kuwa gatanu", "Saturday": "Kuwa gatandatu",
        "Sunday": "Ku cyumweru",
    },
    "fr": {
        "Home": "Accueil", "News": "Actualités", "Schedule": "Planning",
        "Activities": "Activités", "Gallery": "Galerie", "Coaches": "Entraîneurs",
        "Belts": "Ceintures", "About": "À propos", "Dashboard": "Tableau de bord",
        "Messages": "Messages", "Logout": "Déconnexion", "Register": "Inscription",
        "Login": "Connexion", "Select language": "Choisir la langue", "Apply language": "Appliquer",
        "Discipline • Respect • Strength • Excellence": "Discipline • Respect • Force • Excellence",
        "Train • Grow • Achieve": "S’entraîner • Grandir • Réussir",
        "Build": "Développez", "Confidence": "la confiance", "at": "à",
        "Professional martial arts and youth development programs built on discipline, respect and excellence.": "Des programmes d’arts martiaux et de développement des jeunes fondés sur la discipline, le respect et l’excellence.",
        "Register your child": "Inscrire votre enfant", "Explore belt levels": "Découvrir les ceintures",
        "Our purpose": "Notre objectif", "More than training - a foundation for life.": "Bien plus qu’un entraînement : des bases pour la vie.",
        "Our Vision": "Notre vision",
        "To develop disciplined, confident and responsible young people through martial arts, sports and cultural activities.": "Former des jeunes disciplinés, confiants et responsables grâce aux arts martiaux, au sport et aux activités culturelles.",
        "Our Mission": "Notre mission",
        "To provide quality sports training that promotes respect, teamwork, physical fitness and personal development.": "Offrir un entraînement sportif de qualité qui favorise le respect, le travail d’équipe, la forme physique et l’épanouissement personnel.",
        "Our programs": "Nos programmes", "Find the right activity for every learner.": "Trouvez l’activité adaptée à chaque élève.",
        "Develop strong technique, confidence and character with guided training.": "Développez votre technique, votre confiance et votre caractère grâce à un encadrement adapté.",
        "Join program": "Rejoindre le programme", "Latest announcements": "Dernières annonces",
        "Stay informed about academy updates.": "Restez informé des actualités de l’académie.",
        "No announcements available.": "Aucune annonce pour le moment.",
        "Parent registration": "Inscription des parents", "Strong skills.": "De solides compétences.",
        "Stronger character.": "Un caractère plus fort.",
        "Give your child a positive place to learn, move and grow through sport.": "Offrez à votre enfant un cadre positif pour apprendre, bouger et grandir grâce au sport.",
        "Training that builds focus and confidence": "Un entraînement qui développe concentration et confiance",
        "Karate and cultural sports programs": "Programmes de karaté et de sports culturels",
        "Stay connected through your parent account": "Restez en contact grâce à votre compte parent",
        "Create your account": "Créer votre compte",
        "Start with your details and add your child to an academy program.": "Renseignez vos informations et inscrivez votre enfant à un programme de l’académie.",
        "Parent's full name": "Nom complet du parent", "Child's full name": "Nom complet de l’enfant",
        "Email address": "Adresse e-mail", "Telephone number": "Numéro de téléphone",
        "Password (minimum 8 characters)": "Mot de passe (8 caractères minimum)",
        "Select program": "Choisir un programme", "Choose program": "Choisir un programme",
        "Sex": "Sexe", "Select sex": "Choisir le sexe", "Location": "Lieu",
        "Academic level / age": "Niveau scolaire / âge",
        "e.g. Primary 4 or 12 years": "ex. CM1 ou 12 ans",
        "Already registered?": "Déjà inscrit ?", "Log in": "Se connecter",
        "Welcome to the academy": "Bienvenue à l’académie",
        "Your journey.": "Votre parcours.", "Your progress.": "Vos progrès.",
        "Sign in to stay connected with your training, account information and the Unity Karate Academy community.": "Connectez-vous pour suivre votre entraînement, consulter votre compte et rester en contact avec Unity Karate Academy.",
        "Check your program and account details": "Consultez votre programme et votre compte",
        "Keep up with schedules and announcements": "Suivez les horaires et les annonces",
        "Contact the academy team": "Contactez l’équipe de l’académie",
        "Member access": "Espace membre", "Welcome back": "Bon retour",
        "Log in to access your academy account.": "Connectez-vous à votre compte de l’académie.",
        "Your account is protected by secure password authentication.": "Votre compte est protégé par une authentification sécurisée.",
        "New to the academy?": "Nouveau à l’académie ?", "Create an account": "Créer un compte",
        "Administrator Dashboard": "Tableau de bord administrateur", "Accounts": "Comptes",
        "Students": "Élèves", "Payments": "Paiements", "Announcements": "Annonces",
        "Management Panel": "Panneau de gestion", "Manage Students": "Gérer les élèves",
        "Academy logo": "Logo de l’académie", "Create Staff Account": "Créer un compte employé",
        "Manage Students and Belt Levels": "Gérer les élèves et les ceintures",
        "Child": "Enfant", "Parent": "Parent", "Sport": "Sport", "Update": "Modifier",
        "Save": "Enregistrer", "No students registered.": "Aucun élève inscrit.",
        "Parent Dashboard": "Espace parent", "Your Children": "Vos enfants",
        "Accountant Dashboard": "Tableau de bord comptable",
        "Club Announcements": "Annonces du club", "Publish Announcement": "Publier une annonce",
        "Title": "Titre", "Announcement": "Annonce", "PUBLISH": "PUBLIER",
        "Training Day Schedule": "Planning des entraînements", "Add Schedule": "Ajouter un horaire",
        "Day": "Jour", "Starting Time": "Heure de début", "Ending Time": "Heure de fin",
        "No schedules yet.": "Aucun horaire pour le moment.",
        "Payment Management": "Gestion des paiements", "Record Student Payment": "Enregistrer un paiement",
        "Payment History": "Historique des paiements", "Select Student": "Choisir un élève",
        "Amount (RWF)": "Montant (RWF)", "Payment Method": "Mode de paiement",
        "Payment Reference": "Référence de paiement", "RECORD PAYMENT": "ENREGISTRER LE PAIEMENT",
        "No payments recorded.": "Aucun paiement enregistré.",
        "Club Entertainment and Activities": "Activités et loisirs du club",
        "Add Activity": "Ajouter une activité", "Activity Title": "Titre de l’activité",
        "Description": "Description", "Activity Date": "Date de l’activité",
        "ADD ACTIVITY": "AJOUTER L’ACTIVITÉ", "No activities available.": "Aucune activité disponible.",
        "Our Coaches and Their History": "Nos entraîneurs et leur parcours",
        "Add Coach": "Ajouter un entraîneur", "Coach Full Name": "Nom complet de l’entraîneur",
        "Specialization": "Spécialité", "Experience": "Expérience",
        "Biography and History": "Biographie et parcours", "ADD COACH": "AJOUTER L’ENTRAÎNEUR",
        "Send a Message": "Envoyer un message", "Write your message...": "Écrivez votre message...",
        "SEND MESSAGE": "ENVOYER LE MESSAGE", "Message History": "Historique des messages",
        "Help and Support": "Aide et assistance", "Our Club History": "Histoire du club",
        "Our Values": "Nos valeurs", "Karate Levels and Belts": "Niveaux et ceintures de karaté",
        "Connect With Our Club": "Contactez notre club", "Sports photo gallery": "Galerie photos des sports",
        "Explore moments from training, competitions and academy activities, organized by sport.": "Découvrez les entraînements, compétitions et activités de l’académie, classés par sport.",
        "Upload sports photos": "Téléverser des photos sportives",
        "Caption (optional)": "Légende (facultative)", "Add a note about these photos": "Ajouter une légende",
        "Select photos": "Choisir des photos", "Upload photos": "Téléverser les photos",
        "No sports photos yet": "Aucune photo sportive pour le moment",
        "Academy photos will appear here after they are uploaded.": "Les photos de l’académie apparaîtront ici après leur ajout.",
        "Facebook": "Facebook", "Instagram": "Instagram", "YouTube": "YouTube",
        "Please complete all registration fields.": "Veuillez remplir tous les champs d’inscription.",
        "Password must contain at least 8 characters.": "Le mot de passe doit contenir au moins 8 caractères.",
        "Registration successful. Please log in.": "Inscription réussie. Veuillez vous connecter.",
        "Incorrect email or password.": "Adresse e-mail ou mot de passe incorrect.",
        "Please log in first.": "Veuillez d’abord vous connecter.", "You have logged out.": "Vous êtes déconnecté.",
        "Upload sports photos": "Téléverser des photos sportives",
        "Chat on WhatsApp": "Discuter sur WhatsApp",
        "Chat with Unity Karate Academy on WhatsApp": "Contacter Unity Karate Academy sur WhatsApp",
        "Karate": "Karaté", "Acrobats": "Acrobaties",
        "Gymnastics": "Gymnastique", "Traditional Troupe": "Troupe traditionnelle",
        "Male": "Masculin", "Female": "Féminin",
        "Please select valid options.": "Veuillez sélectionner des options valides.",
        "This email address is already registered.": "Cette adresse e-mail est déjà inscrite.",
        "Please select a supported language.": "Veuillez choisir une langue prise en charge.",
        "Monday": "Lundi", "Tuesday": "Mardi", "Wednesday": "Mercredi",
        "Thursday": "Jeudi", "Friday": "Vendredi", "Saturday": "Samedi",
        "Sunday": "Dimanche",
    },
    "sw": {
        "Home": "Nyumbani", "News": "Habari", "Schedule": "Ratiba",
        "Activities": "Shughuli", "Gallery": "Picha", "Coaches": "Makocha",
        "Belts": "Mikanda", "About": "Kuhusu", "Dashboard": "Dashibodi",
        "Messages": "Ujumbe", "Logout": "Toka", "Register": "Jisajili",
        "Login": "Ingia", "Select language": "Chagua lugha", "Apply language": "Tumia lugha",
        "Discipline • Respect • Strength • Excellence": "Nidhamu • Heshima • Nguvu • Ubora",
        "Train • Grow • Achieve": "Fanya mazoezi • Kua • Fikia malengo",
        "Build": "Jenga", "Confidence": "kujiamini", "at": "katika",
        "Professional martial arts and youth development programs built on discipline, respect and excellence.": "Programu za kitaalamu za karate na maendeleo ya vijana zinazojengwa kwa nidhamu, heshima na ubora.",
        "Register your child": "Msajili mtoto wako", "Explore belt levels": "Angalia viwango vya mikanda",
        "Our purpose": "Lengo letu", "More than training - a foundation for life.": "Zaidi ya mafunzo — msingi wa maisha.",
        "Our Vision": "Maono yetu",
        "To develop disciplined, confident and responsible young people through martial arts, sports and cultural activities.": "Kukuza vijana wenye nidhamu, kujiamini na uwajibikaji kupitia karate, michezo na shughuli za kitamaduni.",
        "Our Mission": "Dhamira yetu",
        "To provide quality sports training that promotes respect, teamwork, physical fitness and personal development.": "Kutoa mafunzo bora ya michezo yanayokuza heshima, ushirikiano, afya ya mwili na maendeleo binafsi.",
        "Our programs": "Programu zetu", "Find the right activity for every learner.": "Chagua shughuli inayomfaa kila mwanafunzi.",
        "Develop strong technique, confidence and character with guided training.": "Jenga mbinu, kujiamini na tabia njema kupitia mafunzo yanayoongozwa.",
        "Join program": "Jiunge na programu", "Latest announcements": "Matangazo ya hivi karibuni",
        "Stay informed about academy updates.": "Pata taarifa kuhusu masasisho ya akademia.",
        "No announcements available.": "Hakuna matangazo kwa sasa.",
        "Parent registration": "Usajili wa mzazi", "Strong skills.": "Ujuzi imara.",
        "Stronger character.": "Tabia imara zaidi.",
        "Give your child a positive place to learn, move and grow through sport.": "Mpe mtoto wako mazingira mazuri ya kujifunza, kufanya mazoezi na kukua kupitia michezo.",
        "Training that builds focus and confidence": "Mafunzo yanayojenga umakini na kujiamini",
        "Karate and cultural sports programs": "Programu za karate na michezo ya utamaduni",
        "Stay connected through your parent account": "Endelea kuwasiliana kupitia akaunti yako ya mzazi",
        "Create your account": "Fungua akaunti yako",
        "Start with your details and add your child to an academy program.": "Weka taarifa zako na umsajili mtoto wako kwenye programu ya akademia.",
        "Parent's full name": "Jina kamili la mzazi", "Child's full name": "Jina kamili la mtoto",
        "Email address": "Anwani ya barua pepe", "Telephone number": "Nambari ya simu",
        "Password (minimum 8 characters)": "Nenosiri (angalau herufi 8)",
        "Select program": "Chagua programu", "Choose program": "Chagua programu",
        "Sex": "Jinsia", "Select sex": "Chagua jinsia", "Location": "Mahali",
        "Academic level / age": "Kiwango cha shule / umri",
        "e.g. Primary 4 or 12 years": "mfano: darasa la nne au miaka 12",
        "Already registered?": "Tayari umejisajili?", "Log in": "Ingia",
        "Welcome to the academy": "Karibu akademiani",
        "Your journey.": "Safari yako.", "Your progress.": "Maendeleo yako.",
        "Sign in to stay connected with your training, account information and the Unity Karate Academy community.": "Ingia ili kufuatilia mafunzo yako, taarifa za akaunti na jumuiya ya Unity Karate Academy.",
        "Check your program and account details": "Angalia programu na taarifa za akaunti yako",
        "Keep up with schedules and announcements": "Fuatilia ratiba na matangazo",
        "Contact the academy team": "Wasiliana na timu ya akademia",
        "Member access": "Ufikiaji wa mwanachama", "Welcome back": "Karibu tena",
        "Log in to access your academy account.": "Ingia kwenye akaunti yako ya akademia.",
        "Your account is protected by secure password authentication.": "Akaunti yako inalindwa kwa nenosiri salama.",
        "New to the academy?": "Mgeni katika akademia?", "Create an account": "Fungua akaunti",
        "Administrator Dashboard": "Dashibodi ya msimamizi", "Accounts": "Akaunti",
        "Students": "Wanafunzi", "Payments": "Malipo", "Announcements": "Matangazo",
        "Management Panel": "Jopo la usimamizi", "Manage Students": "Simamia wanafunzi",
        "Academy logo": "Nembo ya akademia", "Create Staff Account": "Fungua akaunti ya mfanyakazi",
        "Manage Students and Belt Levels": "Simamia wanafunzi na viwango vya mikanda",
        "Child": "Mtoto", "Parent": "Mzazi", "Sport": "Mchezo", "Update": "Sasisha",
        "Save": "Hifadhi", "No students registered.": "Hakuna wanafunzi waliojisajili.",
        "Parent Dashboard": "Dashibodi ya mzazi", "Your Children": "Watoto wako",
        "Accountant Dashboard": "Dashibodi ya mhasibu",
        "Club Announcements": "Matangazo ya klabu", "Publish Announcement": "Chapisha tangazo",
        "Title": "Kichwa", "Announcement": "Tangazo", "PUBLISH": "CHAPISHA",
        "Training Day Schedule": "Ratiba ya mafunzo", "Add Schedule": "Ongeza ratiba",
        "Day": "Siku", "Starting Time": "Muda wa kuanza", "Ending Time": "Muda wa kumaliza",
        "No schedules yet.": "Hakuna ratiba bado.",
        "Payment Management": "Usimamizi wa malipo", "Record Student Payment": "Rekodi malipo ya mwanafunzi",
        "Payment History": "Historia ya malipo", "Select Student": "Chagua mwanafunzi",
        "Amount (RWF)": "Kiasi (RWF)", "Payment Method": "Njia ya malipo",
        "Payment Reference": "Nambari ya malipo", "RECORD PAYMENT": "REKODI MALIPO",
        "No payments recorded.": "Hakuna malipo yaliyorekodiwa.",
        "Club Entertainment and Activities": "Burudani na shughuli za klabu",
        "Add Activity": "Ongeza shughuli", "Activity Title": "Kichwa cha shughuli",
        "Description": "Maelezo", "Activity Date": "Tarehe ya shughuli",
        "ADD ACTIVITY": "ONGEZA SHUGHULI", "No activities available.": "Hakuna shughuli kwa sasa.",
        "Our Coaches and Their History": "Makocha wetu na historia yao",
        "Add Coach": "Ongeza kocha", "Coach Full Name": "Jina kamili la kocha",
        "Specialization": "Utaalamu", "Experience": "Uzoefu",
        "Biography and History": "Wasifu na historia", "ADD COACH": "ONGEZA KOCHA",
        "Send a Message": "Tuma ujumbe", "Write your message...": "Andika ujumbe wako...",
        "SEND MESSAGE": "TUMA UJUMBE", "Message History": "Historia ya ujumbe",
        "Help and Support": "Msaada", "Our Club History": "Historia ya klabu",
        "Our Values": "Maadili yetu", "Karate Levels and Belts": "Viwango vya karate na mikanda",
        "Connect With Our Club": "Wasiliana na klabu yetu", "Sports photo gallery": "Picha za michezo",
        "Explore moments from training, competitions and academy activities, organized by sport.": "Tazama picha za mafunzo, mashindano na shughuli za akademia zilizopangwa kwa michezo.",
        "Upload sports photos": "Pakia picha za michezo",
        "Caption (optional)": "Maelezo ya picha (si lazima)", "Add a note about these photos": "Ongeza maelezo ya picha",
        "Select photos": "Chagua picha", "Upload photos": "Pakia picha",
        "No sports photos yet": "Hakuna picha za michezo bado",
        "Academy photos will appear here after they are uploaded.": "Picha za akademia zitaonekana hapa baada ya kupakiwa.",
        "Facebook": "Facebook", "Instagram": "Instagram", "YouTube": "YouTube",
        "Please complete all registration fields.": "Tafadhali jaza sehemu zote za usajili.",
        "Password must contain at least 8 characters.": "Nenosiri lazima liwe na angalau herufi 8.",
        "Registration successful. Please log in.": "Usajili umefanikiwa. Tafadhali ingia.",
        "Incorrect email or password.": "Barua pepe au nenosiri si sahihi.",
        "Please log in first.": "Tafadhali ingia kwanza.", "You have logged out.": "Umetoka kwenye akaunti.",
        "Chat on WhatsApp": "Wasiliana kupitia WhatsApp",
        "Chat with Unity Karate Academy on WhatsApp": "Wasiliana na Unity Karate Academy kupitia WhatsApp",
        "Karate": "Karate", "Acrobats": "Sarakasi",
        "Gymnastics": "Mazoezi ya viungo", "Traditional Troupe": "Kikundi cha utamaduni",
        "Male": "Mwanaume", "Female": "Mwanamke",
        "Please select valid options.": "Tafadhali chagua machaguo sahihi.",
        "This email address is already registered.": "Anwani hii ya barua pepe imesajiliwa tayari.",
        "Please select a supported language.": "Tafadhali chagua lugha inayotumika.",
        "Monday": "Jumatatu", "Tuesday": "Jumanne", "Wednesday": "Jumatano",
        "Thursday": "Alhamisi", "Friday": "Ijumaa", "Saturday": "Jumamosi",
        "Sunday": "Jumapili",
    },
}
TRANSLATIONS["rw"].update({
    "Admin Dashboard": "Imbonerahamwe y'ubuyobozi", "Equipment Inventory": "Ibarura ry'ibikoresho",
    "Developed by": "Yateguwe na",
    "Home | Unity Karate Academy": "Ahabanza | Unity Karate Academy",
    "Register | Unity Karate Academy": "Iyandikishe | Unity Karate Academy",
    "Login | Unity Karate Academy": "Injira | Unity Karate Academy",
    "Gallery | Unity Karate Academy": "Amafoto | Unity Karate Academy",
    "Schedules": "Gahunda", "Sports Gallery": "Amafoto ya siporo",
    "UPLOAD LOGO": "ONGERAHO IKIRANGO", "No custom logo uploaded yet.": "Nta kirango cyihariye kirashyirwaho.",
    "Full Name": "Amazina yose", "Email": "Imeri", "Telephone": "Telefoni",
    "Account Type": "Ubwoko bwa konti", "Accountant": "Umucungamari",
    "CREATE ACCOUNT": "FUNGURA KONTI", "No children registered.": "Nta bana biyandikishije.",
    "Academic Level / Age:": "Icyiciro cy'amashuri / imyaka:", "Belt:": "Umukandara:",
    "Registration:": "Kwiyandikisha:", "View Payments": "Reba ubwishyu",
    "Total Recorded Payments": "Ubwishyu bwose bwanditswe",
    "Recent Payments": "Ubwishyu buheruka", "Student": "Umunyeshuri",
    "Amount": "Amafaranga", "Method": "Uburyo", "Status": "Imimerere",
    "No payments yet.": "Nta bwishyu buraboneka.",
    "No announcements published.": "Nta matangazo yashyizweho.",
    "ADD SCHEDULE": "ONGERAHO GAHUNDA", "Start": "Tangira", "End": "Rangiza",
    "Cash": "Amafaranga", "Mobile Money": "Mobile Money", "Bank Transfer": "Kohereza kuri banki",
    "Date:": "Itariki:", "No messages available.": "Nta butumwa buhari.",
    "How can I register my child?": "Niyandikisha nte umwana wanjye?",
    "Open the registration page and complete the parent and child information.": "Fungura urupapuro rwo kwiyandikisha wuzuze amakuru y'umubyeyi n'umwana.",
    "How can I view payments?": "Nareba nte ubwishyu?",
    "Log in using your parent account and open the payment section.": "Injira muri konti y'umubyeyi maze ufungure igice cy'ubwishyu.",
    "How can I contact the club?": "Navugana nte n'ikigo?",
    "Log in and use the messaging system to contact the administrator.": "Injira ukoreshe ubutumwa uvugane n'umuyobozi.",
    "How can I know my child's belt level?": "Namenya nte umukandara w'umwana wanjye?",
    "Open your parent dashboard to see your child's current belt level.": "Fungura imbonerahamwe y'umubyeyi urebe umukandara umwana afite.",
    "Our club is committed to developing talented athletes, promoting martial arts and preserving traditional culture.": "Ikigo cyacu giteza imbere abakinnyi bafite impano, imikino njyarugamba no kubungabunga umuco gakondo.",
    "Discipline": "Ikinyabupfura", "Respect": "Icyubahiro", "Teamwork": "Gukorera hamwe",
    "Hard work": "Gukorana umwete", "Excellence": "Ubuhanga",
    "The administrator can update this page with the club's official history and achievements.": "Ubuyobozi bushobora kuvugurura amateka n'ibikorwa by'ikigo kuri uru rupapuro.",
    "Students progress through training and examinations according to their skills and instructor evaluation.": "Abanyeshuri batera imbere mu myitozo n'ibizamini hakurikijwe ubuhanga bwabo n'isuzuma ry'umutoza.",
    "White Belt": "Umukandara w'umweru", "Yellow Belt": "Umukandara w'umuhondo",
    "Orange Belt": "Umukandara wa oranje", "Green Belt": "Umukandara w'icyatsi",
    "Blue Belt": "Umukandara w'ubururu", "Brown Belt": "Umukandara w'umukara werurutse",
    "Black Belt": "Umukandara w'umukara",
    "Choose a sport": "Hitamo siporo",
    "Choose a sport for this group of images. Upload up to 10 PNG, JPG or WebP photos, 5 MB each (20 MB total).": "Hitamo siporo y'aya mafoto. Ongeraho amafoto agera kuri 10 ya PNG, JPG cyangwa WebP, buri foto itarengeje 5 MB (20 MB yose hamwe).",
    "Password": "Ijambo ry'ibanga", "Create account": "Fungura konti",
    "Select student": "Hitamo umunyeshuri", "Choose a sport": "Hitamo siporo",
    "Schedules": "Gahunda", "ADD COACH": "ONGERAHO UMUTOZA",
    "e.g. 10 years": "urugero: imyaka 10", "Current logo:": "Ikirango kiriho:",
    "Start": "Tangira", "End": "Rangiza",
    "Select a sport for this group of images.": "Hitamo siporo y'aya mafoto.",
    "Upload a logo (PNG, JPG or WebP; maximum 2 MB)": "Ongeraho ikirango (PNG, JPG cyangwa WebP; ntikirenge 2 MB)",
    "No messages available.": "Nta butumwa buhari.",
})
TRANSLATIONS["fr"].update({
    "Admin Dashboard": "Tableau de bord administrateur", "Equipment Inventory": "Inventaire des équipements",
    "Developed by": "Développé par",
    "Home | Unity Karate Academy": "Accueil | Unity Karate Academy",
    "Register | Unity Karate Academy": "Inscription | Unity Karate Academy",
    "Login | Unity Karate Academy": "Connexion | Unity Karate Academy",
    "Gallery | Unity Karate Academy": "Galerie | Unity Karate Academy",
    "Schedules": "Horaires", "Sports Gallery": "Galerie sportive",
    "UPLOAD LOGO": "TÉLÉVERSER LE LOGO", "No custom logo uploaded yet.": "Aucun logo personnalisé n’a encore été ajouté.",
    "Full Name": "Nom complet", "Email": "E-mail", "Telephone": "Téléphone",
    "Account Type": "Type de compte", "Accountant": "Comptable",
    "CREATE ACCOUNT": "CRÉER LE COMPTE", "No children registered.": "Aucun enfant inscrit.",
    "Academic Level / Age:": "Niveau scolaire / âge :", "Belt:": "Ceinture :",
    "Registration:": "Inscription :", "View Payments": "Voir les paiements",
    "Total Recorded Payments": "Total des paiements enregistrés",
    "Recent Payments": "Paiements récents", "Student": "Élève",
    "Amount": "Montant", "Method": "Mode", "Status": "Statut",
    "No payments yet.": "Aucun paiement pour le moment.",
    "No announcements published.": "Aucune annonce publiée.",
    "ADD SCHEDULE": "AJOUTER L’HORAIRE", "Start": "Début", "End": "Fin",
    "Cash": "Espèces", "Mobile Money": "Mobile Money", "Bank Transfer": "Virement bancaire",
    "Date:": "Date :", "No messages available.": "Aucun message disponible.",
    "How can I register my child?": "Comment inscrire mon enfant ?",
    "Open the registration page and complete the parent and child information.": "Ouvrez la page d’inscription et renseignez les informations du parent et de l’enfant.",
    "How can I view payments?": "Comment consulter les paiements ?",
    "Log in using your parent account and open the payment section.": "Connectez-vous avec votre compte parent et ouvrez la section des paiements.",
    "How can I contact the club?": "Comment contacter le club ?",
    "Log in and use the messaging system to contact the administrator.": "Connectez-vous et utilisez la messagerie pour contacter l’administrateur.",
    "How can I know my child's belt level?": "Comment connaître le niveau de ceinture de mon enfant ?",
    "Open your parent dashboard to see your child's current belt level.": "Ouvrez votre espace parent pour consulter la ceinture actuelle de votre enfant.",
    "Our club is committed to developing talented athletes, promoting martial arts and preserving traditional culture.": "Notre club s’engage à former des athlètes talentueux, à promouvoir les arts martiaux et à préserver la culture traditionnelle.",
    "Discipline": "Discipline", "Respect": "Respect", "Teamwork": "Travail d’équipe",
    "Hard work": "Travail", "Excellence": "Excellence",
    "The administrator can update this page with the club's official history and achievements.": "L’administrateur peut compléter cette page avec l’histoire officielle et les réalisations du club.",
    "Students progress through training and examinations according to their skills and instructor evaluation.": "Les élèves progressent grâce aux entraînements et aux examens, selon leurs compétences et l’évaluation de leur instructeur.",
    "White Belt": "Ceinture blanche", "Yellow Belt": "Ceinture jaune",
    "Orange Belt": "Ceinture orange", "Green Belt": "Ceinture verte",
    "Blue Belt": "Ceinture bleue", "Brown Belt": "Ceinture marron",
    "Black Belt": "Ceinture noire", "Choose a sport": "Choisir un sport",
    "Choose a sport for this group of images. Upload up to 10 PNG, JPG or WebP photos, 5 MB each (20 MB total).": "Choisissez un sport pour ces images. Ajoutez jusqu’à 10 photos PNG, JPG ou WebP, de 5 Mo chacune (20 Mo au total).",
    "Password": "Mot de passe", "Create account": "Créer un compte",
    "Select student": "Choisir un élève", "Choose a sport": "Choisir un sport",
    "e.g. 10 years": "ex. 10 ans", "Current logo:": "Logo actuel :",
    "Select a sport for this group of images.": "Choisissez un sport pour ces images.",
    "Upload a logo (PNG, JPG or WebP; maximum 2 MB)": "Téléverser un logo (PNG, JPG ou WebP ; 2 Mo maximum)",
    "e.g. Primary 4 or 12 years": "ex. CM1 ou 12 ans",
})
TRANSLATIONS["sw"].update({
    "Admin Dashboard": "Dashibodi ya msimamizi", "Equipment Inventory": "Orodha ya vifaa",
    "Developed by": "Imetengenezwa na",
    "Home | Unity Karate Academy": "Nyumbani | Unity Karate Academy",
    "Register | Unity Karate Academy": "Jisajili | Unity Karate Academy",
    "Login | Unity Karate Academy": "Ingia | Unity Karate Academy",
    "Gallery | Unity Karate Academy": "Picha | Unity Karate Academy",
    "Schedules": "Ratiba", "Sports Gallery": "Picha za michezo",
    "UPLOAD LOGO": "PAKIA NEMBO", "No custom logo uploaded yet.": "Bado hakuna nembo maalum iliyowekwa.",
    "Full Name": "Jina kamili", "Email": "Barua pepe", "Telephone": "Simu",
    "Account Type": "Aina ya akaunti", "Accountant": "Mhasibu",
    "CREATE ACCOUNT": "FUNGUA AKAUNTI", "No children registered.": "Hakuna watoto waliosajiliwa.",
    "Academic Level / Age:": "Kiwango cha shule / umri:", "Belt:": "Mkanda:",
    "Registration:": "Usajili:", "View Payments": "Angalia malipo",
    "Total Recorded Payments": "Jumla ya malipo yaliyorekodiwa",
    "Recent Payments": "Malipo ya hivi karibuni", "Student": "Mwanafunzi",
    "Amount": "Kiasi", "Method": "Njia", "Status": "Hali",
    "No payments yet.": "Hakuna malipo bado.",
    "No announcements published.": "Hakuna matangazo yaliyochapishwa.",
    "ADD SCHEDULE": "ONGEZA RATIBA", "Start": "Anza", "End": "Maliza",
    "Cash": "Pesa taslimu", "Mobile Money": "Mobile Money", "Bank Transfer": "Hamisho la benki",
    "Date:": "Tarehe:", "No messages available.": "Hakuna ujumbe kwa sasa.",
    "How can I register my child?": "Ninawezaje kumsajili mtoto wangu?",
    "Open the registration page and complete the parent and child information.": "Fungua ukurasa wa usajili na ujaze taarifa za mzazi na mtoto.",
    "How can I view payments?": "Ninawezaje kuona malipo?",
    "Log in using your parent account and open the payment section.": "Ingia kwa akaunti yako ya mzazi na ufungue sehemu ya malipo.",
    "How can I contact the club?": "Ninawezaje kuwasiliana na klabu?",
    "Log in and use the messaging system to contact the administrator.": "Ingia na utumie mfumo wa ujumbe kuwasiliana na msimamizi.",
    "How can I know my child's belt level?": "Ninawezaje kujua kiwango cha mkanda wa mtoto wangu?",
    "Open your parent dashboard to see your child's current belt level.": "Fungua dashibodi yako ya mzazi kuona kiwango cha sasa cha mkanda wa mtoto.",
    "Our club is committed to developing talented athletes, promoting martial arts and preserving traditional culture.": "Klabu yetu imejitolea kukuza wanamichezo wenye vipaji, kuendeleza karate na kuhifadhi utamaduni wa jadi.",
    "Discipline": "Nidhamu", "Respect": "Heshima", "Teamwork": "Ushirikiano",
    "Hard work": "Bidii", "Excellence": "Ubora",
    "The administrator can update this page with the club's official history and achievements.": "Msimamizi anaweza kusasisha ukurasa huu kwa historia rasmi na mafanikio ya klabu.",
    "Students progress through training and examinations according to their skills and instructor evaluation.": "Wanafunzi huendelea kupitia mafunzo na mitihani kulingana na ujuzi wao na tathmini ya mkufunzi.",
    "White Belt": "Mkanda mweupe", "Yellow Belt": "Mkanda wa njano",
    "Orange Belt": "Mkanda wa machungwa", "Green Belt": "Mkanda wa kijani",
    "Blue Belt": "Mkanda wa bluu", "Brown Belt": "Mkanda wa kahawia",
    "Black Belt": "Mkanda mweusi", "Choose a sport": "Chagua mchezo",
    "Choose a sport for this group of images. Upload up to 10 PNG, JPG or WebP photos, 5 MB each (20 MB total).": "Chagua mchezo wa picha hizi. Pakia hadi picha 10 za PNG, JPG au WebP, kila moja MB 5 (jumla MB 20).",
    "Password": "Nenosiri", "Create account": "Fungua akaunti",
    "Select student": "Chagua mwanafunzi", "Choose a sport": "Chagua mchezo",
    "e.g. 10 years": "mfano: miaka 10", "Current logo:": "Nembo ya sasa:",
    "Select a sport for this group of images.": "Chagua mchezo wa picha hizi.",
    "Upload a logo (PNG, JPG or WebP; maximum 2 MB)": "Pakia nembo (PNG, JPG au WebP; isizidi MB 2)",
    "e.g. Primary 4 or 12 years": "mfano: darasa la nne au miaka 12",
})
TRANSLATIONS["rw"].update({
    "Competitions": "Amarushanwa", "Competitions and Tournaments": "Amarushanwa",
    "Student Attendance": "Kwitabira kw'abanyeshuri", "Monthly Attendance Report": "Raporo y'ukwitabira ya buri kwezi",
    "Attendance date": "Itariki y'ukwitabira", "Show attendance": "Erekana ukwitabira",
    "Record each student's status for the selected date. Saving again updates that day's record.": "Andika uko umunyeshuri yitabiriye ku itariki wahisemo. Kubika bundi bushya bivugurura iby'uwo munsi.",
    "Status and notes": "Imimerere n'ibisobanuro", "Present": "Yitabiriye", "Absent": "Ntiyitabiriye", "Late": "Yatinze",
    "Optional notes": "Ibisobanuro (si ngombwa)", "View monthly report": "Reba raporo y'ukwezi",
    "View monthly attendance report": "Reba raporo y'ukwitabira ya buri kwezi",
    "Report month": "Ukwezi kwa raporo", "View report": "Reba raporo",
    "Attendance details": "Ibisobanuro by'ukwitabira", "No attendance records for this month.": "Nta makuru yo kwitabira muri uku kwezi.",
    "No students found for this account.": "Nta banyeshuri babonetse kuri iyi konti.",
    "Belt Examinations": "Ibizamini by'imikandara", "Schedule an examination": "Teganya ikizamini",
    "Students may be scheduled for the next belt level after their current rank.": "Umunyeshuri ashobora guteganyirizwa ikizamini cy'umukandara ukurikiraho.",
    "Target belt": "Umukandara ugamijwe", "Examination date": "Itariki y'ikizamini",
    "Schedule examination": "Teganya ikizamini", "Marks / result": "Amanota / umusaruro",
    "Save result": "Bika umusaruro", "Print certificate": "Capa icyemezo",
    "Certificate of Promotion": "Icyemezo cyo kuzamurwa", "Certificate of Promotion Certificate": "Icyemezo cyo kuzamurwa",
    "This certificate is proudly presented to": "Iki cyemezo gihabwa",
    "for successfully completing the examination and achieving": "kubera gutsinda ikizamini no kugera ku rwego rwa",
    "Certificate No.": "Nimero y'icyemezo", "Belt Promotion Certificate": "Icyemezo cyo kuzamurwa mu mukandara",
    "Pass": "Yatsinze", "Fail": "Yatsinzwe", "Scheduled": "Giteganyijwe",
    "Passed": "Yatsinze", "Failed": "Yatsinzwe", "No examinations scheduled.": "Nta bizamini biteganyijwe.",
    "A student can only be scheduled for the next belt level.": "Umunyeshuri ateganyirizwa gusa umukandara ukurikiraho.",
    "Competitions and Tournaments": "Amarushanwa", "Create a competition": "Kora irushanwa",
    "Competition name": "Izina ry'irushanwa", "Event date": "Itariki y'irushanwa",
    "Select program": "Hitamo porogaramu",
    "Create competition": "Kora irushanwa", "Register a competitor": "Andikisha umwitabira",
    "Competition": "Irushanwa", "Select competition": "Hitamo irushanwa",
    "Enter a competition name, sport, date, and location.": "Andika izina ry'irushanwa, siporo, itariki n'ahantu.",
    "Choose a student enrolled in the competition's sport.": "Hitamo umunyeshuri wiyandikishije muri siporo y'irushanwa.",
    "Division / category": "Icyiciro", "Register competitor": "Andikisha umwitabira",
    "Competitor": "Uwitabira", "Division": "Icyiciro", "Result": "Umusaruro", "Medal": "Umudari",
    "No medal": "Nta mudari", "Gold": "Zahabu", "Silver": "Ifeza", "Bronze": "Umuringa",
    "No competitions scheduled yet.": "Nta marushanwa ateganyijwe.", "No competitors registered yet.": "Nta bitabiriye biyandikishije.",
    "Coach Management": "Ubuyobozi bw'abatoza", "Assign coaches to classes": "Shyira abatoza mu masomo",
    "Coach": "Umutoza", "Class schedule": "Gahunda y'isomo", "Select coach": "Hitamo umutoza",
    "Select class": "Hitamo isomo", "Assign coach": "Shyira umutoza mu isomo",
    "Record coach attendance": "Andika uko umutoza yitabiriye", "Assigned class": "Isomo yashyizwemo",
    "Select coach and class": "Hitamo umutoza n'isomo", "Date": "Itariki",
    "Save attendance": "Bika ukwitabira", "Record salary (manual record only)": "Andika umushahara (kwandika gusa)",
    "Pay period": "Igihe cy'umushahara", "Amount (RWF)": "Amafaranga (RWF)",
    "Record status": "Imimerere y'inyandiko", "Unpaid": "Ntiyishyuwe", "Paid": "Yishyuwe",
    "Save salary record": "Bika inyandiko y'umushahara",
    "Evaluate coach performance": "Suzuma imikorere y'umutoza", "Evaluation date": "Itariki y'isuzuma",
    "Performance score (1–5)": "Amanota y'imikorere (1–5)", "Evaluation notes": "Ibisobanuro by'isuzuma",
    "Save evaluation": "Bika isuzuma", "Class assignments": "Amasomo yashyizwemo",
    "Recent coach attendance": "Ukwitabira kw'abatoza guheruka", "Salary records": "Inyandiko z'imishahara",
    "Performance evaluations": "Isuzuma ry'imikorere", "No salary records.": "Nta nyandiko z'umushahara.",
    "No evaluations recorded.": "Nta suzuma ryanditswe.",
    "Equipment and Uniform Inventory": "Ibarura ry'ibikoresho n'imyambaro",
    "Add inventory item": "Ongeraho igikoresho mu bubiko", "Item name": "Izina ry'igikoresho",
    "Category": "Icyiciro", "Opening stock quantity": "Umubare utangirirwaho",
    "Unit price (RWF)": "Igiciro kimwe (RWF)", "Add item": "Ongeraho igikoresho",
    "Record stock movement": "Andika impinduka mu bubiko", "Equipment item": "Igikoresho",
    "Select item": "Hitamo igikoresho", "Movement": "Impinduka", "Restock": "Ongeramo ibikoresho",
    "Sale": "Kugurisha", "Distribution": "Gutanga", "Quantity": "Umubare",
    "Unit price for sale (RWF)": "Igiciro cyo kugurisha igikoresho kimwe (RWF)",
    "Uses item's price when blank": "Harakoreshwa igiciro gisanzwe iyo utagihisemo",
    "Student recipient (optional)": "Umunyeshuri uhabwa (si ngombwa)",
    "No student selected": "Nta munyeshuri watoranyijwe", "Other recipient (optional)": "Undi uhabwa (si ngombwa)",
    "Notes": "Ibisobanuro", "Record movement": "Andika impinduka",
    "This records stock and sale details only; it does not process a payment.": "Ibi byandika gusa ububiko n'ibicuruzwa; nta bwishyu butunganywa.",
    "Current stock": "Ibiri mu bubiko", "Unit price": "Igiciro kimwe",
    "Recent stock activity": "Ibikorwa biheruka mu bubiko", "No inventory items.": "Nta bikoresho biri mu bubiko.",
    "No stock movements recorded.": "Nta mpinduka z'ububiko zanditswe.",
})
TRANSLATIONS["fr"].update({
    "Competitions": "Compétitions", "Competitions and Tournaments": "Compétitions et tournois",
    "Student Attendance": "Présence des élèves", "Monthly Attendance Report": "Rapport mensuel de présence",
    "Attendance date": "Date de présence", "Show attendance": "Afficher les présences",
    "Record each student's status for the selected date. Saving again updates that day's record.": "Enregistrez le statut de chaque élève pour la date choisie. Un nouvel enregistrement met à jour celui du jour.",
    "Status and notes": "Statut et notes", "Present": "Présent", "Absent": "Absent", "Late": "En retard",
    "Optional notes": "Notes facultatives", "View monthly report": "Voir le rapport mensuel",
    "View monthly attendance report": "Voir le rapport mensuel de présence",
    "Report month": "Mois du rapport", "View report": "Voir le rapport",
    "Attendance details": "Détails des présences", "No attendance records for this month.": "Aucune présence enregistrée ce mois-ci.",
    "No students found for this account.": "Aucun élève trouvé pour ce compte.",
    "Belt Examinations": "Examens de ceinture", "Schedule an examination": "Planifier un examen",
    "Students may be scheduled for the next belt level after their current rank.": "Un élève peut passer l’examen du niveau suivant après son grade actuel.",
    "Target belt": "Ceinture visée", "Examination date": "Date de l’examen",
    "Schedule examination": "Planifier l’examen", "Marks / result": "Note / résultat",
    "Save result": "Enregistrer le résultat", "Print certificate": "Imprimer le certificat",
    "Certificate of Promotion": "Certificat de promotion",
    "This certificate is proudly presented to": "Ce certificat est remis à",
    "for successfully completing the examination and achieving": "pour avoir réussi l’examen et obtenu le grade",
    "Certificate No.": "N° du certificat", "Belt Promotion Certificate": "Certificat de promotion de ceinture",
    "Pass": "Réussite", "Fail": "Échec", "Scheduled": "Planifié",
    "Passed": "Réussi", "Failed": "Échoué", "No examinations scheduled.": "Aucun examen planifié.",
    "A student can only be scheduled for the next belt level.": "Un élève ne peut être inscrit qu’à l’examen du niveau suivant.",
    "Create a competition": "Créer une compétition", "Competition name": "Nom de la compétition",
    "Event date": "Date de l’événement", "Create competition": "Créer la compétition",
    "Select program": "Choisir un programme",
    "Register a competitor": "Inscrire un compétiteur", "Competition": "Compétition",
    "Select competition": "Choisir une compétition", "Division / category": "Division / catégorie",
    "Enter a competition name, sport, date, and location.": "Indiquez le nom de la compétition, le sport, la date et le lieu.",
    "Choose a student enrolled in the competition's sport.": "Choisissez un élève inscrit dans le sport de la compétition.",
    "Register competitor": "Inscrire le compétiteur", "Competitor": "Compétiteur",
    "Division": "Division", "Result": "Résultat", "Medal": "Médaille", "No medal": "Aucune médaille",
    "Gold": "Or", "Silver": "Argent", "Bronze": "Bronze",
    "No competitions scheduled yet.": "Aucune compétition planifiée.",
    "No competitors registered yet.": "Aucun compétiteur inscrit.",
    "Coach Management": "Gestion des entraîneurs", "Assign coaches to classes": "Affecter les entraîneurs aux cours",
    "Coach": "Entraîneur", "Class schedule": "Horaire du cours", "Select coach": "Choisir un entraîneur",
    "Select class": "Choisir un cours", "Assign coach": "Affecter l’entraîneur",
    "Record coach attendance": "Enregistrer la présence de l’entraîneur", "Assigned class": "Cours attribué",
    "Select coach and class": "Choisir l’entraîneur et le cours", "Date": "Date",
    "Save attendance": "Enregistrer la présence", "Record salary (manual record only)": "Enregistrer le salaire (saisie manuelle uniquement)",
    "Pay period": "Période de paie", "Record status": "Statut de l’enregistrement",
    "Unpaid": "Non payé", "Paid": "Payé", "Save salary record": "Enregistrer le salaire",
    "Evaluate coach performance": "Évaluer les performances de l’entraîneur",
    "Evaluation date": "Date de l’évaluation", "Performance score (1–5)": "Note de performance (1–5)",
    "Evaluation notes": "Notes d’évaluation", "Save evaluation": "Enregistrer l’évaluation",
    "Class assignments": "Cours attribués", "Recent coach attendance": "Présences récentes des entraîneurs",
    "Salary records": "Historique des salaires", "Performance evaluations": "Évaluations des performances",
    "No salary records.": "Aucun salaire enregistré.", "No evaluations recorded.": "Aucune évaluation enregistrée.",
    "Equipment and Uniform Inventory": "Inventaire des équipements et uniformes",
    "Add inventory item": "Ajouter un article", "Item name": "Nom de l’article",
    "Category": "Catégorie", "Opening stock quantity": "Stock initial", "Unit price (RWF)": "Prix unitaire (RWF)",
    "Add item": "Ajouter l’article", "Record stock movement": "Enregistrer un mouvement de stock",
    "Equipment item": "Article", "Select item": "Choisir un article", "Movement": "Mouvement",
    "Restock": "Réapprovisionnement", "Sale": "Vente", "Distribution": "Distribution",
    "Quantity": "Quantité", "Unit price for sale (RWF)": "Prix unitaire de vente (RWF)",
    "Uses item's price when blank": "Le prix de l’article est utilisé si ce champ est vide",
    "Student recipient (optional)": "Élève bénéficiaire (facultatif)", "No student selected": "Aucun élève choisi",
    "Other recipient (optional)": "Autre bénéficiaire (facultatif)", "Notes": "Notes",
    "Record movement": "Enregistrer le mouvement",
    "This records stock and sale details only; it does not process a payment.": "Seuls le stock et les ventes sont enregistrés ; aucun paiement n’est traité.",
    "Current stock": "Stock actuel", "Unit price": "Prix unitaire",
    "Recent stock activity": "Mouvements de stock récents", "No inventory items.": "Aucun article en stock.",
    "No stock movements recorded.": "Aucun mouvement de stock enregistré.",
})
TRANSLATIONS["sw"].update({
    "Competitions": "Mashindano", "Competitions and Tournaments": "Mashindano na mashindano ya vikombe",
    "Student Attendance": "Mahudhurio ya wanafunzi", "Monthly Attendance Report": "Ripoti ya mahudhurio ya mwezi",
    "Attendance date": "Tarehe ya mahudhurio", "Show attendance": "Onyesha mahudhurio",
    "Record each student's status for the selected date. Saving again updates that day's record.": "Rekodi hali ya kila mwanafunzi kwa tarehe uliyochagua. Kuhifadhi tena husasisha rekodi ya siku hiyo.",
    "Status and notes": "Hali na maelezo", "Present": "Yupo", "Absent": "Hayupo", "Late": "Amechelewa",
    "Optional notes": "Maelezo (si lazima)", "View monthly report": "Angalia ripoti ya mwezi",
    "View monthly attendance report": "Angalia ripoti ya mahudhurio ya mwezi",
    "Report month": "Mwezi wa ripoti", "View report": "Angalia ripoti",
    "Attendance details": "Maelezo ya mahudhurio", "No attendance records for this month.": "Hakuna rekodi za mahudhurio mwezi huu.",
    "No students found for this account.": "Hakuna wanafunzi waliopatikana kwenye akaunti hii.",
    "Belt Examinations": "Mitihani ya mikanda", "Schedule an examination": "Panga mtihani",
    "Students may be scheduled for the next belt level after their current rank.": "Mwanafunzi anaweza kupangiwa mtihani wa mkanda unaofuata baada ya kiwango chake cha sasa.",
    "Target belt": "Mkanda unaolengwa", "Examination date": "Tarehe ya mtihani",
    "Schedule examination": "Panga mtihani", "Marks / result": "Alama / matokeo",
    "Save result": "Hifadhi matokeo", "Print certificate": "Chapisha cheti",
    "Certificate of Promotion": "Cheti cha kupandishwa daraja",
    "This certificate is proudly presented to": "Cheti hiki kinatolewa kwa",
    "for successfully completing the examination and achieving": "kwa kufaulu mtihani na kufikia",
    "Certificate No.": "Nambari ya cheti", "Belt Promotion Certificate": "Cheti cha kupandishwa mkanda",
    "Pass": "Amefaulu", "Fail": "Amefeli", "Scheduled": "Umepangwa",
    "Passed": "Amefaulu", "Failed": "Amefeli", "No examinations scheduled.": "Hakuna mitihani iliyopangwa.",
    "A student can only be scheduled for the next belt level.": "Mwanafunzi anaweza kupangiwa kiwango cha mkanda kinachofuata pekee.",
    "Create a competition": "Unda mashindano", "Competition name": "Jina la mashindano",
    "Event date": "Tarehe ya tukio", "Create competition": "Unda mashindano",
    "Select program": "Chagua programu",
    "Register a competitor": "Sajili mshindani", "Competition": "Mashindano",
    "Select competition": "Chagua mashindano", "Division / category": "Kundi / daraja",
    "Enter a competition name, sport, date, and location.": "Weka jina la mashindano, mchezo, tarehe na eneo.",
    "Choose a student enrolled in the competition's sport.": "Chagua mwanafunzi aliyejiandikisha katika mchezo wa mashindano.",
    "Register competitor": "Sajili mshindani", "Competitor": "Mshindani",
    "Division": "Kundi", "Result": "Matokeo", "Medal": "Medali", "No medal": "Hakuna medali",
    "Gold": "Dhahabu", "Silver": "Fedha", "Bronze": "Shaba",
    "No competitions scheduled yet.": "Hakuna mashindano yaliyopangwa.",
    "No competitors registered yet.": "Hakuna washindani waliosajiliwa.",
    "Coach Management": "Usimamizi wa makocha", "Assign coaches to classes": "Pangia makocha madarasa",
    "Coach": "Kocha", "Class schedule": "Ratiba ya darasa", "Select coach": "Chagua kocha",
    "Select class": "Chagua darasa", "Assign coach": "Pangia kocha",
    "Record coach attendance": "Rekodi mahudhurio ya kocha", "Assigned class": "Darasa alilopangiwa",
    "Select coach and class": "Chagua kocha na darasa", "Date": "Tarehe",
    "Save attendance": "Hifadhi mahudhurio", "Record salary (manual record only)": "Rekodi mshahara (rekodi ya mkono pekee)",
    "Pay period": "Kipindi cha malipo", "Record status": "Hali ya rekodi",
    "Unpaid": "Haijalipwa", "Paid": "Imelipwa", "Save salary record": "Hifadhi rekodi ya mshahara",
    "Evaluate coach performance": "Tathmini utendaji wa kocha",
    "Evaluation date": "Tarehe ya tathmini", "Performance score (1–5)": "Alama ya utendaji (1–5)",
    "Evaluation notes": "Maelezo ya tathmini", "Save evaluation": "Hifadhi tathmini",
    "Class assignments": "Madarasa yaliyopangiwa", "Recent coach attendance": "Mahudhurio ya hivi karibuni ya makocha",
    "Salary records": "Rekodi za mishahara", "Performance evaluations": "Tathmini za utendaji",
    "No salary records.": "Hakuna rekodi za mishahara.", "No evaluations recorded.": "Hakuna tathmini zilizorekodiwa.",
    "Equipment and Uniform Inventory": "Orodha ya vifaa na sare",
    "Add inventory item": "Ongeza bidhaa kwenye orodha", "Item name": "Jina la bidhaa",
    "Category": "Kundi", "Opening stock quantity": "Kiasi cha mwanzo cha bidhaa",
    "Unit price (RWF)": "Bei ya kipande (RWF)", "Add item": "Ongeza bidhaa",
    "Record stock movement": "Rekodi mabadiliko ya bidhaa", "Equipment item": "Bidhaa",
    "Select item": "Chagua bidhaa", "Movement": "Mabadiliko",
    "Restock": "Ongeza bidhaa", "Sale": "Uuzaji", "Distribution": "Ugawaji",
    "Quantity": "Kiasi", "Unit price for sale (RWF)": "Bei ya kipande kinachouzwa (RWF)",
    "Uses item's price when blank": "Bei ya bidhaa itatumika sehemu hii ikiwa tupu",
    "Student recipient (optional)": "Mwanafunzi anayepokea (si lazima)",
    "No student selected": "Hakuna mwanafunzi aliyechaguliwa",
    "Other recipient (optional)": "Mpokeaji mwingine (si lazima)", "Notes": "Maelezo",
    "Record movement": "Rekodi mabadiliko",
    "This records stock and sale details only; it does not process a payment.": "Hii hurekodi bidhaa na mauzo pekee; haifanyi malipo.",
    "Current stock": "Bidhaa zilizopo", "Unit price": "Bei ya kipande",
    "Recent stock activity": "Mabadiliko ya hivi karibuni ya bidhaa", "No inventory items.": "Hakuna bidhaa kwenye orodha.",
    "No stock movements recorded.": "Hakuna mabadiliko ya bidhaa yaliyorekodiwa.",
})
TRANSLATIONS["rw"].update({
    "Uniform": "Umwambaro", "Belt": "Umukandara", "Protective Equipment": "Ibikoresho birinda",
    "Other": "Ibindi", "Records": "Inyandiko", "Marks (0–100)": "Amanota (0–100)",
    "Examination result": "Umusaruro w'ikizamini", "Placement or achievement": "Umwanya cyangwa ibyagezweho",
    "No coach assignments yet.": "Nta batoza bashyizwe mu masomo.",
    "No coach attendance records.": "Nta nyandiko z'ukwitabira kw'abatoza.",
    "Enter a valid unit price.": "Andika igiciro kimwe cyemewe.",
    "A certificate is available only for a passed examination.": "Icyemezo kiboneka gusa ku batsinze ikizamini.",
    "You are not allowed to view this certificate.": "Ntiwemerewe kureba iki cyemezo.",
    "Examination date:": "Itariki y'ikizamini:",
    "Only next belt level": "Umukandara ukurikiraho gusa",
})
TRANSLATIONS["fr"].update({
    "Uniform": "Uniforme", "Belt": "Ceinture", "Protective Equipment": "Équipement de protection",
    "Other": "Autre", "Records": "Enregistrements", "Marks (0–100)": "Note (0–100)",
    "Examination result": "Résultat de l’examen", "Placement or achievement": "Classement ou réalisation",
    "No coach assignments yet.": "Aucun entraîneur n’est encore affecté.",
    "No coach attendance records.": "Aucune présence d’entraîneur enregistrée.",
    "Enter a valid unit price.": "Saisissez un prix unitaire valide.",
    "A certificate is available only for a passed examination.": "Un certificat est disponible uniquement après la réussite de l’examen.",
    "You are not allowed to view this certificate.": "Vous n’êtes pas autorisé à consulter ce certificat.",
    "Examination date:": "Date de l’examen :",
})
TRANSLATIONS["sw"].update({
    "Uniform": "Sare", "Belt": "Mkanda", "Protective Equipment": "Vifaa vya kujikinga",
    "Other": "Nyingine", "Records": "Rekodi", "Marks (0–100)": "Alama (0–100)",
    "Examination result": "Matokeo ya mtihani", "Placement or achievement": "Nafasi au mafanikio",
    "No coach assignments yet.": "Hakuna makocha waliopangiwa madarasa bado.",
    "No coach attendance records.": "Hakuna rekodi za mahudhurio ya makocha.",
    "Enter a valid unit price.": "Weka bei sahihi ya kipande.",
    "A certificate is available only for a passed examination.": "Cheti kinapatikana tu baada ya kufaulu mtihani.",
    "You are not allowed to view this certificate.": "Huruhusiwi kuona cheti hiki.",
    "Examination date:": "Tarehe ya mtihani:",
})
TRANSLATIONS["rw"].update({
    "Learning Center": "Ikigo cy’amasomo",
    "Online Learning Center": "Ikigo cy’amasomo kuri interineti",
    "Events": "Ibirori",
    "Events Calendar": "Kalendari y’ibirori",
    "Events & Calendar": "Ibirori na kalendari",
    "Student Portal": "Urubuga rw’umunyeshuri",
    "My Student Portal": "Urubuga rwanjye rw’umunyeshuri",
    "Student Portal Accounts": "Konti z’abanyeshuri",
    "Student Registration": "Kwiyandikisha kw’umunyeshuri",
    "Student Sign In": "Kwinjira kw’umunyeshuri",
    "Parents": "Ababyeyi",
    "Reports & Analytics": "Raporo n’isesengura",
    "Classes & Training": "Amasomo n’imyitozo",
    "Belts & Examinations": "Imikandara n’ibizamini",
    "Payments & Accounting": "Ubwishyu n’ibaruramari",
    "Equipment & Inventory": "Ibikoresho n’ububiko",
    "Announcements & Messages": "Amatangazo n’ubutumwa",
    "Activities & Events": "Ibikorwa n’ibirori",
    "Settings & User Management": "Igenamiterere n’imicungire ya konti",
    "Graduation": "Ibirori byo gusoza",
    "Seminar": "Amahugurwa",
    "Meeting": "Inama",
    "Special Event": "Ikirori cyihariye",
})
TRANSLATIONS["fr"].update({
    "Learning Center": "Centre d’apprentissage",
    "Online Learning Center": "Centre d’apprentissage en ligne",
    "Events": "Événements",
    "Events Calendar": "Calendrier des événements",
    "Events & Calendar": "Événements et calendrier",
    "Student Portal": "Portail étudiant",
    "My Student Portal": "Mon portail étudiant",
    "Student Portal Accounts": "Comptes du portail étudiant",
    "Student Registration": "Inscription étudiante",
    "Student Sign In": "Connexion étudiant",
    "Parents": "Parents",
    "Reports & Analytics": "Rapports et analyses",
    "Classes & Training": "Cours et entraînement",
    "Belts & Examinations": "Ceintures et examens",
    "Payments & Accounting": "Paiements et comptabilité",
    "Equipment & Inventory": "Équipement et inventaire",
    "Announcements & Messages": "Annonces et messages",
    "Activities & Events": "Activités et événements",
    "Settings & User Management": "Paramètres et gestion des utilisateurs",
    "Graduation": "Remise des grades",
    "Seminar": "Séminaire",
    "Meeting": "Réunion",
    "Special Event": "Événement spécial",
})
TRANSLATIONS["sw"].update({
    "Learning Center": "Kituo cha kujifunza",
    "Online Learning Center": "Kituo cha kujifunza mtandaoni",
    "Events": "Matukio",
    "Events Calendar": "Kalenda ya matukio",
    "Events & Calendar": "Matukio na kalenda",
    "Student Portal": "Tovuti ya mwanafunzi",
    "My Student Portal": "Tovuti yangu ya mwanafunzi",
    "Student Portal Accounts": "Akaunti za tovuti ya wanafunzi",
    "Student Registration": "Usajili wa mwanafunzi",
    "Student Sign In": "Ingia kama mwanafunzi",
    "Parents": "Wazazi",
    "Reports & Analytics": "Ripoti na uchanganuzi",
    "Classes & Training": "Madarasa na mafunzo",
    "Belts & Examinations": "Mikanda na mitihani",
    "Payments & Accounting": "Malipo na uhasibu",
    "Equipment & Inventory": "Vifaa na hesabu ya ghala",
    "Announcements & Messages": "Matangazo na ujumbe",
    "Activities & Events": "Shughuli na matukio",
    "Settings & User Management": "Mipangilio na usimamizi wa watumiaji",
    "Graduation": "Sherehe ya kuhitimu",
    "Seminar": "Semina",
    "Meeting": "Mkutano",
    "Special Event": "Tukio maalum",
})
TRANSLATIONS["rw"].update({
    "Academy home": "Ahabanza h’ikigo",
    "Latest updates": "Amakuru mashya",
    "Training times": "Ibihe by’imyitozo",
    "Classes and programs": "Amasomo na porogaramu",
    "Photos and highlights": "Amafoto n’iby’ingenzi",
    "Videos and guides": "Videwo n’amabwiriza",
    "Dates and gatherings": "Amatariki n’ibirori",
    "Student progress": "Iterambere ry’umunyeshuri",
    "Meet the team": "Menya itsinda",
    "Ranks and grading": "Imikandara n’ibizamini",
    "Our story": "Amateka yacu",
    "Tournaments and results": "Amarushanwa n’ibisubizo",
    "Management overview": "Incamake y’ubuyobozi",
    "Inbox and contact": "Ubutumwa n’itumanaho",
    "Join the academy": "Injira mu kigo",
    "Account access": "Kwinjira muri konti",
    "Your progress": "Iterambere ryawe",
})
TRANSLATIONS["fr"].update({
    "Academy home": "Accueil de l’académie",
    "Latest updates": "Dernières actualités",
    "Training times": "Horaires d’entraînement",
    "Classes and programs": "Cours et programmes",
    "Photos and highlights": "Photos et temps forts",
    "Videos and guides": "Vidéos et guides",
    "Dates and gatherings": "Dates et événements",
    "Student progress": "Progrès de l’élève",
    "Meet the team": "Rencontrer l’équipe",
    "Ranks and grading": "Grades et examens",
    "Our story": "Notre histoire",
    "Tournaments and results": "Tournois et résultats",
    "Management overview": "Vue d’ensemble",
    "Inbox and contact": "Messages et contact",
    "Join the academy": "Rejoindre l’académie",
    "Account access": "Accès au compte",
    "Your progress": "Votre progression",
})
TRANSLATIONS["sw"].update({
    "Academy home": "Nyumbani kwa akademia",
    "Latest updates": "Habari za hivi karibuni",
    "Training times": "Ratiba ya mafunzo",
    "Classes and programs": "Madarasa na programu",
    "Photos and highlights": "Picha na matukio muhimu",
    "Videos and guides": "Video na miongozo",
    "Dates and gatherings": "Tarehe na mikusanyiko",
    "Student progress": "Maendeleo ya mwanafunzi",
    "Meet the team": "Kutana na timu",
    "Ranks and grading": "Viwango na mitihani",
    "Our story": "Historia yetu",
    "Tournaments and results": "Mashindano na matokeo",
    "Management overview": "Muhtasari wa usimamizi",
    "Inbox and contact": "Ujumbe na mawasiliano",
    "Join the academy": "Jiunge na akademia",
    "Account access": "Ufikiaji wa akaunti",
    "Your progress": "Maendeleo yako",
})
TRANSLATIONS["rw"].update({
    "Academy analytics": "Isesengura ry’ikigo",
    "Students by program": "Abanyeshuri hakurikijwe porogaramu",
    "Pie chart": "Imbonerahamwe y’uruziga",
    "students": "abanyeshuri",
    "Student distribution by program": "Ikwirakwizwa ry’abanyeshuri kuri porogaramu",
    "No student records yet.": "Nta makuru y’abanyeshuri arahari.",
    "Attendance status": "Imiterere y’itabira",
    "records": "inyandiko",
    "Attendance status chart": "Imbonerahamwe y’imiterere y’itabira",
    "Attendance histogram": "Imbonerahamwe y’itabira",
    "Last 7 days": "Iminsi 7 ishize",
    "Attendance records per day over the last seven days": "Uko abanyeshuri bitabiriye buri munsi mu minsi 7 ishize",
    "No attendance records in this period.": "Nta nyandiko z’itabira muri iki gihe.",
    "Paid revenue": "Amafaranga yishyuwe",
    "Last 6 months · RWF": "Amezi 6 ashize · RWF",
    "Paid revenue per month for the last six months": "Amafaranga yishyuwe buri kwezi mu mezi 6 ashize",
    "No paid revenue recorded yet.": "Nta mafaranga yishyuwe yanditswe.",
    "No paid revenue recorded in this period.": "Nta mafaranga yishyuwe yanditswe muri iki gihe.",
    "Students by belt": "Abanyeshuri hakurikijwe umukandara",
})
TRANSLATIONS["fr"].update({
    "Academy analytics": "Analyse de l’académie",
    "Students by program": "Élèves par programme",
    "Pie chart": "Diagramme circulaire",
    "students": "élèves",
    "Student distribution by program": "Répartition des élèves par programme",
    "No student records yet.": "Aucune donnée sur les élèves.",
    "Attendance status": "Statut de présence",
    "records": "enregistrements",
    "Attendance status chart": "Graphique du statut de présence",
    "Attendance histogram": "Histogramme de présence",
    "Last 7 days": "7 derniers jours",
    "Attendance records per day over the last seven days": "Présences par jour au cours des 7 derniers jours",
    "No attendance records in this period.": "Aucune présence enregistrée pour cette période.",
    "Paid revenue": "Revenus encaissés",
    "Last 6 months · RWF": "6 derniers mois · RWF",
    "Paid revenue per month for the last six months": "Revenus encaissés par mois au cours des six derniers mois",
    "No paid revenue recorded yet.": "Aucun revenu encaissé enregistré.",
    "No paid revenue recorded in this period.": "Aucun revenu encaissé pendant cette période.",
    "Students by belt": "Élèves par ceinture",
})
TRANSLATIONS["sw"].update({
    "Academy analytics": "Uchanganuzi wa akademia",
    "Students by program": "Wanafunzi kwa programu",
    "Pie chart": "Chati ya pai",
    "students": "wanafunzi",
    "Student distribution by program": "Mgawanyo wa wanafunzi kwa programu",
    "No student records yet.": "Hakuna rekodi za wanafunzi bado.",
    "Attendance status": "Hali ya mahudhurio",
    "records": "rekodi",
    "Attendance status chart": "Chati ya hali ya mahudhurio",
    "Attendance histogram": "Histogramu ya mahudhurio",
    "Last 7 days": "Siku 7 zilizopita",
    "Attendance records per day over the last seven days": "Mahudhurio kwa siku katika siku 7 zilizopita",
    "No attendance records in this period.": "Hakuna rekodi za mahudhurio katika kipindi hiki.",
    "Paid revenue": "Mapato yaliyolipwa",
    "Last 6 months · RWF": "Miezi 6 iliyopita · RWF",
    "Paid revenue per month for the last six months": "Mapato ya kila mwezi kwa miezi sita iliyopita",
    "No paid revenue recorded yet.": "Hakuna mapato yaliyolipwa yaliyorekodiwa.",
    "No paid revenue recorded in this period.": "Hakuna mapato yaliyolipwa katika kipindi hiki.",
    "Students by belt": "Wanafunzi kwa mkanda",
})


# -------------------- DATABASE MODELS --------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    telephone = db.Column(db.String(30))
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), default="parent")


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    parent_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    sport = db.Column(db.String(50), nullable=False)
    sex = db.Column(db.String(20))
    location = db.Column(db.String(150))
    academic_age = db.Column(db.String(50))
    belt = db.Column(db.String(50), default="White Belt")
    registration_status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    parent = db.relationship("User", foreign_keys=[parent_id])
    payments = db.relationship("Payment", back_populates="student", cascade="all, delete-orphan")


class StudentPortalAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True, index=True)
    password = db.Column(db.String(255), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), unique=True, index=True)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    student = db.relationship("Student")


class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(50))
    reference = db.Column(db.String(100))
    status = db.Column(db.String(30), default="Paid")
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)
    student = db.relationship("Student", back_populates="payments")


class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Schedule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sport = db.Column(db.String(100), nullable=False)
    day = db.Column(db.String(50), nullable=False)
    start_time = db.Column(db.String(30), nullable=False)
    end_time = db.Column(db.String(30), nullable=False)
    location = db.Column(db.String(150), nullable=False)


class Coach(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    experience = db.Column(db.String(100), nullable=False)
    biography = db.Column(db.Text, nullable=False)


class CoachPhoto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    coach_id = db.Column(db.Integer, db.ForeignKey("coach.id"), nullable=False, unique=True, index=True)
    filename = db.Column(db.String(80), nullable=False, unique=True)
    uploaded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    coach = db.relationship("Coach")


class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    activity_date = db.Column(db.String(50), nullable=False)


class AcademyEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    event_type = db.Column(db.String(40), nullable=False)
    event_date = db.Column(db.Date, nullable=False, index=True)
    start_time = db.Column(db.String(10))
    location = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    sender = db.relationship("User", foreign_keys=[sender_id])


class GalleryPhoto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sport = db.Column(db.String(50), nullable=False, index=True)
    filename = db.Column(db.String(80), nullable=False, unique=True)
    caption = db.Column(db.String(200))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class LearningResource(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    resource_type = db.Column(db.String(20), nullable=False)
    filename = db.Column(db.String(80), unique=True)
    original_filename = db.Column(db.String(255))
    external_url = db.Column(db.String(1000))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class StudentAttendance(db.Model):
    __table_args__ = (UniqueConstraint("student_id", "attendance_date", name="uq_student_attendance_day"),)
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False, index=True)
    attendance_date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    status = db.Column(db.String(20), nullable=False)
    notes = db.Column(db.String(250))
    recorded_by = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    student = db.relationship("Student")


class BeltExam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False, index=True)
    exam_date = db.Column(db.Date, nullable=False)
    target_belt = db.Column(db.String(50), nullable=False)
    marks = db.Column(db.Float)
    result = db.Column(db.String(20), nullable=False, default="Scheduled")
    certificate_number = db.Column(db.String(40), unique=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    student = db.relationship("Student")
    uploaded_certificate = db.relationship(
        "UploadedBeltCertificate", back_populates="exam", uselist=False, cascade="all, delete-orphan"
    )


class UploadedBeltCertificate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("belt_exam.id"), nullable=False, unique=True, index=True)
    filename = db.Column(db.String(80), nullable=False, unique=True)
    original_filename = db.Column(db.String(255), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    exam = db.relationship("BeltExam", back_populates="uploaded_certificate")


class Tournament(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    sport = db.Column(db.String(50))
    event_date = db.Column(db.Date, nullable=False)
    location = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class TournamentEntry(db.Model):
    __table_args__ = (UniqueConstraint("tournament_id", "student_id", name="uq_tournament_student"),)
    id = db.Column(db.Integer, primary_key=True)
    tournament_id = db.Column(db.Integer, db.ForeignKey("tournament.id"), nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False, index=True)
    division = db.Column(db.String(100), nullable=False)
    result = db.Column(db.String(200))
    medal = db.Column(db.String(20))
    tournament = db.relationship("Tournament")
    student = db.relationship("Student")


class CoachAssignment(db.Model):
    __table_args__ = (UniqueConstraint("coach_id", "schedule_id", name="uq_coach_schedule"),)
    id = db.Column(db.Integer, primary_key=True)
    coach_id = db.Column(db.Integer, db.ForeignKey("coach.id"), nullable=False, index=True)
    schedule_id = db.Column(db.Integer, db.ForeignKey("schedule.id"), nullable=False, index=True)
    coach = db.relationship("Coach")
    schedule = db.relationship("Schedule")


class CoachAttendance(db.Model):
    __table_args__ = (UniqueConstraint("coach_id", "schedule_id", "attendance_date",
                                       name="uq_coach_schedule_attendance_day"),)
    id = db.Column(db.Integer, primary_key=True)
    coach_id = db.Column(db.Integer, db.ForeignKey("coach.id"), nullable=False, index=True)
    schedule_id = db.Column(db.Integer, db.ForeignKey("schedule.id"), nullable=False, index=True)
    attendance_date = db.Column(db.Date, nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False)
    notes = db.Column(db.String(250))
    coach = db.relationship("Coach")
    schedule = db.relationship("Schedule")


class CoachSalary(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    coach_id = db.Column(db.Integer, db.ForeignKey("coach.id"), nullable=False, index=True)
    salary_period = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Unpaid")
    recorded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    coach = db.relationship("Coach")


class CoachEvaluation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    coach_id = db.Column(db.Integer, db.ForeignKey("coach.id"), nullable=False, index=True)
    evaluation_date = db.Column(db.Date, nullable=False)
    score = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=False)
    evaluated_by = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    coach = db.relationship("Coach")


class EquipmentItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    category = db.Column(db.String(60), nullable=False)
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)
    unit_price = db.Column(db.Float, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class EquipmentTransaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("equipment_item.id"), nullable=False, index=True)
    transaction_type = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False, default=0)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"))
    recipient = db.Column(db.String(150))
    notes = db.Column(db.String(250))
    recorded_by = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    item = db.relationship("EquipmentItem")
    student = db.relationship("Student")


# -------------------- AUTHENTICATION --------------------

def current_user():
    if "user_id" not in session:
        return None
    return db.session.get(User, session["user_id"])


def current_student_account():
    account_id = session.get("student_account_id")
    if not account_id:
        return None
    account = db.session.get(StudentPortalAccount, account_id)
    if not account or account.status != "Active" or not account.student_id:
        session.pop("student_account_id", None)
        return None
    return account


def student_portal_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not current_student_account():
            flash("Sign in with an active student portal account.", "error")
            return redirect(url_for("student_login"))
        return function(*args, **kwargs)
    return wrapper


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not current_user():
            flash("Please log in first.", "error")
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


def role_required(*roles):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            user = current_user()
            if not user:
                flash("Please log in first.", "error")
                return redirect(url_for("login"))
            if user.role not in roles:
                flash("You are not authorized to access this page.", "error")
                return redirect(url_for("dashboard"))
            return function(*args, **kwargs)
        return wrapper
    return decorator


# -------------------- SHARED WEBSITE DESIGN --------------------

BASE = """
<!DOCTYPE html>
<html lang="{{ language }}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ title }} | Unity Karate Academy</title>
<style>
:root{--accent:#087f6c;--accent-dark:#07594f;--ink:#172b4d;--muted:#58677c;--line:#e1e7ee;--page:#f4f7f8;--sidebar-width:280px}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{padding-left:var(--sidebar-width);font-family:Inter,"Segoe UI",Arial,sans-serif;background:var(--page);color:var(--ink);line-height:1.65}
a{color:inherit}
header{position:fixed;inset:0 auto 0 0;z-index:50;width:var(--sidebar-width);height:100vh;height:100dvh;overflow-y:auto;background:rgba(17,28,44,.99);border-right:1px solid rgba(8,127,108,.3);box-shadow:10px 0 30px rgba(0,0,0,.12);backdrop-filter:blur(14px)}
.header-inner{width:100%;height:100%;min-height:100vh;margin:0;padding:20px 14px;display:flex;flex-direction:column;justify-content:flex-start;align-items:stretch;gap:14px}
.language-picker{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:7px;flex:0 0 auto;padding-top:12px;border-top:1px solid rgba(255,255,255,.12)}
.language-picker select{width:100%;min-width:0;margin:0;padding:8px 26px 8px 9px;border:1px solid rgba(255,255,255,.25);background:#172b4d;color:white;font-size:13px}
.language-picker button{min-height:38px;padding:7px 11px;border:1px solid var(--accent);border-radius:8px;background:var(--accent);color:white;font-weight:850;cursor:pointer}
.visually-hidden{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.logo{display:flex;align-items:center;gap:12px;flex:0 0 auto;font-size:19px;font-weight:950;letter-spacing:.4px;color:white;text-decoration:none}
.logo-mark{width:56px;height:56px;border-radius:15px;display:grid;place-items:center;background:var(--accent);color:white;font-size:27px;box-shadow:0 6px 18px rgba(8,127,108,.2)}
.logo span:last-child{color:var(--accent)}
nav{display:flex;flex:1 1 auto;flex-direction:column;align-items:stretch;justify-content:flex-start;gap:4px;min-width:0;min-height:0;overflow-y:auto;overflow-x:hidden;padding:2px 3px}
nav a{position:relative;display:flex;flex:0 0 auto;align-items:center;justify-content:space-between;gap:8px;min-height:42px;color:#d4d4d8;text-decoration:none;font-size:14px;font-weight:750;white-space:normal;padding:8px 10px;border-radius:10px;animation:nav-item-enter .3s ease both;transition:background .18s ease,color .18s ease,transform .18s ease}
nav a:hover{color:white;background:rgba(255,255,255,.08);transform:translateX(3px)}
nav a.active{color:white;background:rgba(8,127,108,.24);box-shadow:inset 0 0 0 1px rgba(8,127,108,.22)}
.nav-label{min-width:0;line-height:1.25}
.nav-description{flex:0 0 auto;max-width:48%;color:rgba(226,232,240,.62);font-size:10px;font-weight:550;line-height:1.2;text-align:right;transition:color .18s ease,transform .18s ease}
nav a:hover .nav-description,nav a:focus-visible .nav-description,nav a.active .nav-description{color:#8de5d8;transform:translateX(-2px)}
@keyframes nav-item-enter{from{opacity:0}to{opacity:1}}
nav a:focus-visible,.logo:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.nav-login{background:var(--accent)!important;color:white!important}
.nav-login:hover{background:var(--accent-dark)!important}
.nav-logout{display:inline-flex;flex:0 0 auto;align-items:center;justify-content:center;width:100%;min-height:42px;margin:0;padding:9px 14px;border:1px solid rgba(255,255,255,.24);border-radius:10px;background:#a63d43;color:white;font-size:14px;font-weight:900;text-decoration:none;white-space:nowrap;transition:background .18s ease,transform .18s ease}
.nav-logout:hover{background:#852f35;transform:translateY(-1px)}
.nav-logout:focus-visible{outline:2px solid white;outline-offset:3px}
body.home-page{padding-left:0}
body.home-page header{position:sticky;inset:auto;top:0;width:100%;height:auto;overflow:visible;border-right:0;border-bottom:1px solid rgba(8,127,108,.3)}
body.home-page .header-inner{width:min(1760px,94%);height:auto;min-height:80px;margin:auto;padding:8px 0;flex-direction:row;justify-content:space-between;align-items:center;gap:14px}
body.home-page .logo{font-size:21px}
body.home-page nav{flex:1 1 420px;flex-direction:row;align-items:center;justify-content:center;flex-wrap:wrap;overflow:visible;min-height:0}
body.home-page nav a{min-height:40px;padding:8px 10px;white-space:nowrap}
body.home-page .nav-description{display:none}
body.home-page .nav-logout{width:auto}
body.home-page .language-picker{display:flex;width:auto;padding-top:0;border-top:0}
body.home-page .language-picker select{width:auto;min-width:118px}
.container{width:min(1600px,94%);margin:30px auto 70px;min-height:55vh}
.hero{position:relative;display:grid;grid-template-columns:minmax(0,1.06fr) minmax(0,.94fr);align-items:stretch;min-height:580px;border-radius:26px;overflow:hidden;background:#101b2c;color:white;box-shadow:0 28px 70px rgba(17,24,39,.2)}
.hero-content{position:relative;z-index:2;display:flex;flex-direction:column;justify-content:center;max-width:none;padding:clamp(38px,5.5vw,88px);background:linear-gradient(145deg,#101b2c 0%,#142944 100%)}
.hero-media{position:relative;min-height:580px;overflow:hidden;background:#dbe4e6}
.hero-photo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 35%}
.hero-media:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(16,27,44,.3),transparent 30%),linear-gradient(0deg,rgba(16,27,44,.12),transparent 35%)}
.eyebrow{display:inline-flex;align-items:center;gap:8px;color:var(--accent);font-size:13px;font-weight:900;text-transform:uppercase;letter-spacing:2px;margin-bottom:16px}
.eyebrow:before{content:"";width:34px;height:2px;background:var(--accent)}
.hero .eyebrow{color:#82e0d1;animation:hero-copy-enter .5s ease-out both}
.hero .eyebrow:before{background:#82e0d1}
.hero h1{max-width:720px;font-size:clamp(42px,5vw,72px);line-height:1.02;letter-spacing:-2.8px;margin-bottom:22px;text-wrap:balance}
.hero h1 .hero-brand{display:block;color:#5edacb}
.hero-word{display:inline-block;opacity:0;animation:hero-word-enter .62s cubic-bezier(.2,.7,.25,1) forwards}
.word-one{animation-delay:.08s}.word-two{animation-delay:.16s}.word-three{animation-delay:.24s}
.word-four{animation-delay:.34s}.word-five{animation-delay:.42s}.word-six{animation-delay:.5s}
.hero p{max-width:560px;font-size:18px;color:#edf0f5;margin:0 0 28px;animation:hero-copy-enter .6s .58s ease-out both}
.hero-actions{display:flex;gap:12px;flex-wrap:wrap;animation:hero-copy-enter .6s .72s ease-out both}
@keyframes hero-word-enter{from{opacity:0;transform:translateY(.42em);filter:blur(4px)}to{opacity:1;transform:translateY(0);filter:blur(0)}}
@keyframes hero-copy-enter{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:var(--accent);color:white;padding:12px 18px;border:1px solid var(--accent);border-radius:9px;text-decoration:none;font-weight:900;font-size:14px;cursor:pointer;transition:.2s ease}
.btn:hover{background:var(--accent-dark);border-color:var(--accent-dark);transform:translateY(-2px);box-shadow:0 10px 22px rgba(8,127,108,.24)}
.btn-secondary{background:transparent;color:white;border-color:rgba(255,255,255,.55)}
.btn-secondary:hover{background:white;color:var(--ink);border-color:white}
.card{background:white;padding:24px;border:1px solid var(--line);border-radius:16px;box-shadow:0 10px 30px rgba(16,24,40,.055);margin-bottom:20px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px}
.grid-2{grid-template-columns:repeat(2,minmax(0,1fr))}
.coach-card{overflow:hidden;padding:0}
.coach-card>img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;background:#edf2f5}
.coach-photo-placeholder{display:flex;width:100%;aspect-ratio:4/3;align-items:center;justify-content:center;flex-direction:column;gap:8px;background:#edf2f5;color:var(--muted)}
.coach-photo-placeholder span{font-size:38px}
.coach-card-body{padding:20px}
.coach-sport-tag{display:inline-block;margin-bottom:8px;padding:5px 10px;border-radius:20px;background:#e8f7f4;color:var(--accent-dark);font-size:12px;font-weight:800}
.program-card{position:relative;overflow:hidden;min-height:210px;display:flex;flex-direction:column;align-items:flex-start}
.program-card:before{content:"";position:absolute;left:0;top:0;width:5px;height:100%;background:var(--accent)}
.program-card h3{font-size:20px;margin:4px 0 8px}
.program-card p{color:var(--muted);margin-bottom:18px}
.program-card .btn{margin-top:auto}
.section-heading{display:flex;justify-content:space-between;align-items:end;gap:20px;margin:42px 0 18px}
.section-heading h2{font-size:31px;letter-spacing:-1px}
.section-heading p{color:var(--muted)}
h1,h2,h3{margin-bottom:14px}
h1{font-size:38px;letter-spacing:-1.2px}
.page-content h1,.page-content h2,.page-content h3,.page-content strong,.page-content label{font-weight:850}
.page-title{margin:10px 0 24px}
.page-title p{color:var(--muted)}
.page-content>h1:first-child{display:flex;align-items:center;min-height:150px;margin:0 0 28px;padding:28px 34px;border-left:5px solid var(--accent);border-radius:18px;background:linear-gradient(90deg,rgba(16,27,44,.96),rgba(16,27,44,.74)),url('{{ url_for("static", filename="hero-karate.png") }}') center 38%/cover;color:white;font-size:clamp(30px,4vw,48px);letter-spacing:-1.4px;box-shadow:0 18px 42px rgba(17,24,39,.14)}
.page-content>.card:first-child{overflow:hidden}
.page-content>.card:first-child>h1:first-child{margin:-24px -24px 22px;padding:25px 28px;border-left:5px solid var(--accent);border-radius:15px 15px 0 0;background:linear-gradient(90deg,rgba(16,27,44,.96),rgba(16,27,44,.74)),url('{{ url_for("static", filename="hero-karate.png") }}') center 38%/cover;color:white;font-size:clamp(28px,3.5vw,40px);letter-spacing:-1px}
.vision-card{border-top:4px solid var(--accent)}
.vision-card p,.mission-card p{color:var(--muted)}
input,select,textarea{width:100%;padding:12px 13px;margin:7px 0 15px;border:1px solid #d8dde6;border-radius:9px;font-size:15px;background:white;transition:.2s ease}
input:focus,select:focus,textarea:focus{outline:none;border-color:var(--accent-dark);box-shadow:0 0 0 4px rgba(8,127,108,.15)}
textarea{min-height:110px}
label{display:block;font-weight:800;font-size:13px;color:#344054}
table{width:100%;border-collapse:collapse;background:white}
th,td{padding:12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#17191d;color:white;font-size:12px;text-transform:uppercase;letter-spacing:.5px}
tr:last-child td{border-bottom:0}
.table-wrap{overflow-x:auto;padding:0}
.table-wrap h2{padding:20px 20px 0}
.notice{padding:13px 16px;margin:12px 0;background:#eef8f6;border:1px solid #c5e5de;border-radius:10px}
.success{background:#eaf6ef;border-color:#b9e2c7}
.error{background:#fff1f0;border-color:#f4c7c3}
footer{background:#111c2c;color:#dfe3ea;padding:38px 0;margin-top:55px;border-top:3px solid var(--accent)}
.footer-inner{width:min(1180px,92%);margin:auto;display:flex;justify-content:space-between;align-items:center;gap:20px}
.footer-brand{font-weight:900;font-size:18px}.footer-brand span{color:var(--accent)}
footer p{color:#9ea5af;font-size:13px;margin-top:4px}
.footer-meta{display:grid;justify-items:end;gap:5px;text-align:right}
.footer-meta p{margin:0}
.developer-credit{display:flex;align-items:center;gap:5px;color:#aab4c0;font-size:12px}
.developer-credit strong{color:#f3f6f9;font-weight:850}
.stat{font-size:34px;color:var(--accent-dark);font-weight:900}
.small{color:var(--muted);font-size:13px}
.value-list{padding-left:20px;color:var(--muted)}
.value-list li{margin:7px 0}
.logo-image{width:44px;height:44px;object-fit:contain;background:white;padding:3px;border-radius:10px}
.auth-shell{position:relative;isolation:isolate;overflow:hidden;display:grid;grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr);gap:14px;padding:14px;border:1px solid #203348;border-radius:24px;background:linear-gradient(120deg,rgba(10,22,36,.9),rgba(19,38,57,.7)),url('{{ url_for("static", filename="hero-karate.png") }}') center/cover;box-shadow:0 24px 65px rgba(0,0,0,.2)}
.auth-shell:before{content:"";position:absolute;inset:0;z-index:0;pointer-events:none;background:linear-gradient(135deg,rgba(8,127,108,.3),transparent 54%)}
.auth-promo,.auth-card{position:relative;z-index:1}
.auth-promo{display:flex;flex-direction:column;justify-content:center;padding:clamp(25px,4vw,58px);color:white}
.auth-promo-label{display:inline-flex;align-items:center;gap:10px;color:#82e0d1;font-size:12px;font-weight:900;letter-spacing:2px;text-transform:uppercase;text-shadow:0 0 16px rgba(8,127,108,.42)}
.auth-promo-label:before{content:"";width:28px;height:2px;background:var(--accent)}
.auth-promo h2{max-width:440px;margin:22px 0 14px;font-size:clamp(34px,4vw,52px);line-height:1.04;letter-spacing:-1.6px}
.auth-promo h2 span{color:#5edacb;text-shadow:0 0 28px rgba(8,127,108,.42)}
.auth-promo-copy{max-width:420px;color:#e3e3e5;font-size:15px}
.auth-benefits{display:grid;gap:13px;margin:30px 0 36px;list-style:none}
.auth-benefits li{display:flex;align-items:center;gap:12px;color:#f0f0f1;font-size:14px}
.auth-benefits li:before{content:"✓";display:grid;place-items:center;flex:0 0 24px;height:24px;border-radius:50%;background:rgba(8,127,108,.26);color:#82e0d1;font-weight:900}
.auth-motto{margin-top:auto;padding-top:22px;border-top:1px solid rgba(255,255,255,.18);color:#c7c7ca;font-size:11px;font-weight:800;letter-spacing:1.6px}
.auth-card{align-self:stretch;width:100%;padding:clamp(24px,3vw,42px);background:rgba(255,255,255,.91);border:1px solid rgba(255,255,255,.78);border-radius:18px;box-shadow:0 18px 50px rgba(0,0,0,.2);backdrop-filter:blur(22px);-webkit-backdrop-filter:blur(22px)}
.auth-card h1{margin:0 0 5px;font-size:clamp(28px,3vw,36px);letter-spacing:-1px}
.auth-intro{color:#626875;font-size:14px;margin-bottom:20px}
.auth-card form{margin-top:20px}
.auth-card .btn{position:relative;overflow:hidden;width:100%;min-height:48px;margin:4px 0 16px;font-size:15px;box-shadow:0 10px 24px rgba(8,127,108,.3)}
.auth-card .btn:before{content:"";position:absolute;top:-55%;left:-55%;width:36%;height:210%;background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent);transform:skewX(-20deg);transition:left .55s ease}
.auth-card .btn:hover:before{left:125%}
.auth-footnote{text-align:center;color:#515968;font-size:14px}
.auth-footnote a{font-weight:850;color:var(--accent-dark);text-decoration:none}
.auth-footnote a:hover{text-decoration:underline}
.auth-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 16px}
.auth-grid .full-row{grid-column:1/-1}
.auth-grid label{margin-bottom:2px}
.auth-grid input,.auth-grid select{margin-bottom:12px}
.auth-card input,.auth-card select{min-height:46px;background:rgba(255,255,255,.92)}
.auth-security{display:flex;align-items:center;gap:8px;margin:0 0 16px;color:#707784;font-size:12px}
.auth-security:before{content:"";width:7px;height:7px;border-radius:50%;background:#18895c}
.upload-card{border-left:4px solid var(--accent)}
.gallery-intro{max-width:680px;margin:-6px 0 24px;color:var(--muted)}
.gallery-upload{margin-bottom:34px;border-top:4px solid var(--accent)}
.gallery-upload-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 18px}
.gallery-upload-grid .wide{grid-column:1/-1}
.gallery-section{margin:34px 0}
.gallery-section h2{display:flex;align-items:center;gap:12px}
.gallery-section h2:before{content:"";width:5px;height:25px;border-radius:4px;background:var(--accent)}
.gallery-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:18px}
.gallery-photo{margin:0;overflow:hidden;border:1px solid var(--line);border-radius:15px;background:white;box-shadow:0 8px 26px rgba(16,24,40,.07)}
.gallery-photo img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;background:#eee;transition:transform .35s ease}
.gallery-photo:hover img{transform:scale(1.035)}
.gallery-photo figcaption{padding:14px 16px}
.gallery-caption{margin-top:5px;color:var(--muted);font-size:13px}
.gallery-date{display:block;margin-top:8px;color:#8a8f99;font-size:11px}
.feature-form{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));align-items:end;gap:12px}
.feature-form .btn{min-height:44px}
.inline-form{display:flex;align-items:center;gap:8px;min-width:500px}
.inline-form input,.inline-form select{min-width:120px;margin:0}
.attendance-date{display:flex;align-items:end;gap:12px;max-width:560px}
.attendance-date input{flex:1;margin:0}
.attendance-date .btn{flex:0 0 auto}
.attendance-row{display:grid;grid-template-columns:minmax(120px,.5fr) minmax(150px,1fr) auto;align-items:center;gap:8px;min-width:440px}
.attendance-row input,.attendance-row select{margin:0}
.gallery-empty{padding:32px;text-align:center;border:1px dashed #c9cbd0;border-radius:15px;background:#fff;color:var(--muted)}
.calendar-grid{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:7px}
.calendar-weekday{padding:8px;text-align:center;color:var(--muted);font-size:12px;font-weight:850}
.calendar-cell{min-height:110px;padding:8px;border:1px solid var(--line);border-radius:10px;background:white}
.calendar-cell.empty{background:#edf1f3}
.calendar-day-number{font-weight:900}
.calendar-event{display:block;margin-top:6px;padding:5px 7px;border-radius:7px;background:#e8f7f4;color:var(--accent-dark);font-size:12px;line-height:1.35}
.learning-video{display:block;width:100%;max-height:430px;margin:12px 0;border-radius:12px;background:#101b2c}
.learning-image{display:block;width:100%;max-height:430px;margin:12px 0;border-radius:12px;object-fit:contain;background:#edf2f5}
.learning-resource{height:100%;border-top:4px solid var(--accent)}
.learning-resource p{color:var(--muted)}
.admin-delete-form{margin-top:14px}
.calendar-month-nav{display:flex;align-items:center;justify-content:space-between;gap:14px}
.calendar-month-nav a{color:var(--accent-dark);font-weight:850;text-decoration:none}
.calendar-event-admin{display:flex;align-items:center;justify-content:space-between;gap:12px}
.calendar-event-admin form{margin:0}
.calendar-event-admin button{padding:7px 10px}
.event-edit{margin:12px 0}
.event-edit summary{color:var(--accent-dark);font-weight:850;cursor:pointer}
.analytics-title{margin:28px 0 12px}
.analytics-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:12px 0 22px}
.analytics-card{min-width:0;margin:0;padding:20px}
.chart-heading{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:14px}
.chart-heading h3{margin:0;font-size:17px}
.chart-heading span{color:var(--muted);font-size:11px;text-align:right}
.donut-layout{display:flex;align-items:center;justify-content:center;gap:16px;min-height:180px}
.donut-chart{position:relative;display:grid;place-items:center;width:156px;aspect-ratio:1;flex:0 0 auto;border-radius:50%;background:var(--chart-gradient);box-shadow:0 8px 18px rgba(23,43,77,.1)}
.donut-chart:before{content:"";position:absolute;inset:23%;border-radius:50%;background:#fff}
.donut-total{position:relative;display:grid;justify-items:center;align-content:center;line-height:1.2}
.donut-total strong{color:var(--ink);font-size:25px}
.donut-total span{color:var(--muted);font-size:11px}
.chart-legend{display:grid;gap:9px;width:min(100%,185px);min-width:0;list-style:none}
.chart-legend li{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12px}
.chart-legend li>span{display:flex;align-items:center;gap:7px;min-width:0}
.legend-dot{width:10px;height:10px;flex:0 0 auto;border-radius:50%;background:var(--chart-color)}
.bar-chart{display:grid;grid-template-columns:repeat(var(--bar-count,7),minmax(0,1fr));align-items:end;gap:8px;padding:12px 4px 0}
.bar-column{display:grid;grid-template-rows:16px 140px 18px;justify-items:center;align-items:end;gap:5px;min-width:0}
.bar-value{max-width:100%;overflow:hidden;color:var(--muted);font-size:10px;font-variant-numeric:tabular-nums;white-space:nowrap}
.bar-plot{display:flex;align-items:flex-end;justify-content:center;width:100%;height:100%;overflow:hidden;border-radius:7px 7px 0 0;background:repeating-linear-gradient(to top,#edf1f3 0,#edf1f3 1px,transparent 1px,transparent 25%)}
.bar-fill{display:block;width:min(70%,34px);min-height:0;border-radius:7px 7px 0 0;background:linear-gradient(180deg,#24aa91,#087f6c);transition:height .45s ease}
.revenue-fill{background:linear-gradient(180deg,#78a6f2,#4f83cc)}
.bar-label{color:var(--muted);font-size:10px;white-space:nowrap}
.chart-note{margin-top:8px;color:var(--muted);font-size:12px}
.belt-bar-row{margin-top:13px}
.belt-bar-row>div:first-child{display:flex;justify-content:space-between;gap:12px;margin-bottom:4px;font-size:12px}
.belt-track{height:8px;overflow:hidden;border-radius:999px;background:#edf1f3}
.belt-track span{display:block;height:100%;border-radius:inherit;background:linear-gradient(90deg,#087f6c,#46b99f)}
@media(max-width:900px){.analytics-grid{grid-template-columns:1fr}}
@media(max-width:520px){.donut-layout{gap:12px}.donut-chart{width:132px}.chart-legend{width:auto;flex:1}.analytics-card{padding:16px}.bar-chart{gap:4px}.bar-column{grid-template-rows:14px 120px 18px}.bar-value{font-size:9px}}
.admin-module-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:18px 0 30px}
.admin-module{margin:0;border-top:4px solid var(--accent)}
.admin-module h2{font-size:20px}
.admin-module p{min-height:44px;color:var(--muted);font-size:13px}
.admin-module-links{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.admin-module-links .btn{padding:9px 11px;font-size:12px}
.btn-danger{background:#a63d43;border-color:#a63d43}
.btn-danger:hover{background:#852f35;border-color:#852f35}
.whatsapp-float{position:fixed;right:26px;bottom:24px;z-index:80;display:inline-flex;align-items:center;gap:10px;padding:12px 18px;border:1px solid rgba(255,255,255,.32);border-radius:999px;background:#128c7e;color:white;text-decoration:none;font-size:14px;font-weight:800;box-shadow:0 12px 30px rgba(0,0,0,.24);transition:transform .2s ease,background .2s ease,box-shadow .2s ease}
.whatsapp-float:hover{transform:translateY(-3px);background:#07594f;box-shadow:0 16px 36px rgba(0,0,0,.3)}
.whatsapp-float:focus-visible{outline:3px solid white;outline-offset:3px}
.whatsapp-icon{display:grid;place-items:center;width:30px;height:30px;border-radius:50%;background:rgba(255,255,255,.16)}
.whatsapp-icon svg{width:19px;height:19px;fill:currentColor}
@media(max-width:1100px){:root{--sidebar-width:250px}.header-inner{gap:12px;padding:17px 12px}.logo{font-size:18px;gap:10px}.logo-image,.logo-mark{width:46px;height:46px}}
@media(max-width:850px){body{padding-left:0}header{position:relative;width:100%;height:auto;overflow:visible;border-right:0;border-bottom:1px solid rgba(8,127,108,.3)}.header-inner{width:94%;height:auto;min-height:0;margin:auto;align-items:stretch;gap:10px;padding:12px 0}.logo,.nav-logout{align-self:flex-start}.nav-logout{width:max-content}nav{width:100%;flex:0 0 auto;overflow:visible}.language-picker{align-self:flex-start;width:max-content;display:flex;padding-top:0;border-top:0}.language-picker select{width:auto;min-width:118px}body.home-page header{position:relative}body.home-page .header-inner{flex-direction:column;align-items:stretch}body.home-page nav{flex:0 0 auto;flex-direction:row;justify-content:flex-start;flex-wrap:wrap;overflow:visible}body.home-page nav a{min-height:40px}body.home-page .nav-logout{align-self:flex-start;width:max-content}}
@media(max-width:900px){.hero{grid-template-columns:1fr;min-height:0}.hero-content{padding:50px}.hero-media{min-height:390px;aspect-ratio:16/9}.auth-shell{grid-template-columns:minmax(0,.72fr) minmax(0,1.28fr)}.auth-promo{padding:28px}.auth-promo h2{font-size:36px}.auth-card{padding:28px}}
@media(max-width:760px){.auth-shell{grid-template-columns:1fr;padding:10px;gap:10px}.auth-promo{min-height:260px;padding:28px}.auth-promo h2{margin:14px 0 8px;font-size:34px}.auth-benefits{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:18px 0}.auth-motto{padding-top:14px}.auth-card{padding:25px 20px}}
@media(max-width:650px){.header-inner{width:94%;padding:11px 0}.logo{font-size:17px;gap:9px}.logo-image,.logo-mark{width:42px;height:42px;border-radius:11px}nav{gap:3px;padding:2px 0 5px}nav a{min-height:40px;font-size:13px;padding:8px 9px}.nav-description{font-size:10px}.nav-login{margin-left:0}.language-picker{margin-top:2px}.container{width:94%;margin-top:18px}.hero{grid-template-columns:1fr;border-radius:18px}.hero-content{padding:34px 26px}.hero h1{font-size:clamp(38px,10vw,52px);letter-spacing:-1.6px;margin-bottom:17px}.hero p{font-size:16px}.hero-media{min-height:300px;aspect-ratio:4/3}.section-heading{align-items:flex-start}.section-heading h2,h1{font-size:29px}.grid{grid-template-columns:1fr}.card{padding:19px}.page-content>h1:first-child{min-height:118px;margin-bottom:20px;padding:22px;border-radius:15px}.page-content>.card:first-child>h1:first-child{margin:-19px -19px 18px;padding:20px 21px}.footer-inner{display:block}.footer-inner p{text-align:left;margin-top:10px}.footer-meta{justify-items:start;text-align:left;margin-top:12px}.auth-shell{padding:8px;border-radius:17px}.auth-promo{min-height:0;padding:23px 18px}.auth-promo h2{font-size:31px}.auth-promo-copy{font-size:13px}.auth-benefits{grid-template-columns:1fr;margin:14px 0}.auth-benefits li{font-size:12px}.auth-motto{font-size:9px}.auth-card{padding:22px 17px}.auth-grid{grid-template-columns:1fr}.auth-grid .full-row{grid-column:auto}.calendar-cell{min-height:75px;padding:5px}.calendar-event{font-size:10px;padding:4px}}
@media(max-width:650px){.gallery-upload-grid{grid-template-columns:1fr}.gallery-upload-grid .wide{grid-column:auto}.gallery-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.gallery-photo figcaption{padding:10px}.attendance-date{align-items:stretch;flex-direction:column}.attendance-row{min-width:440px}.feature-form{grid-template-columns:1fr}.inline-form{min-width:500px}}
@media(max-width:650px){.whatsapp-float{right:18px;bottom:18px;width:56px;height:56px;justify-content:center;padding:0}.whatsapp-icon{width:36px;height:36px}.whatsapp-label{display:none}}
@media(prefers-reduced-motion:reduce){.hero-word,.hero .eyebrow,.hero p,.hero-actions,nav a{animation:none;opacity:1;filter:none}nav a:hover{transform:none}.nav-description{transition:none;transform:none}}
</style>
</head>
<body class="{{ 'home-page' if request.path == '/' else 'inner-page' }}">
<header>
<div class="header-inner">
<a class="logo" href="/">{% if logo_filename %}<img class="logo-image" src="{{ url_for('static', filename=logo_filename) }}" alt="Academy logo">{% else %}<span class="logo-mark">🥋</span>{% endif %}<span>UNITY <span>KARATE ACADEMY</span></span></a>
<nav>
<a href="/" class="{{ 'active' if request.path == '/' else '' }}"><span class="nav-label">Home</span><small class="nav-description">Academy home</small></a>
<a href="/announcements" class="{{ 'active' if request.path == '/announcements' else '' }}"><span class="nav-label">News</span><small class="nav-description">Latest updates</small></a>
<a href="/schedule" class="{{ 'active' if request.path == '/schedule' else '' }}"><span class="nav-label">Schedule</span><small class="nav-description">Training times</small></a>
<a href="/activities" class="{{ 'active' if request.path == '/activities' else '' }}"><span class="nav-label">Activities</span><small class="nav-description">Classes and programs</small></a>
<a href="/gallery" class="{{ 'active' if request.path == '/gallery' else '' }}"><span class="nav-label">Gallery</span><small class="nav-description">Photos and highlights</small></a>
<a href="/learning" class="{{ 'active' if request.path == '/learning' else '' }}"><span class="nav-label">Learning Center</span><small class="nav-description">Videos and guides</small></a>
<a href="/events" class="{{ 'active' if request.path == '/events' else '' }}"><span class="nav-label">Events</span><small class="nav-description">Dates and gatherings</small></a>
{% if not student_account %}<a href="{{ url_for('student_login') }}" class="{{ 'active' if request.path in ['/student/login','/student/register'] else '' }}"><span class="nav-label">Student Portal</span><small class="nav-description">Student progress</small></a>{% endif %}
<a href="/coaches" class="{{ 'active' if request.path == '/coaches' else '' }}"><span class="nav-label">Coaches</span><small class="nav-description">Meet the team</small></a>
<a href="/belts" class="{{ 'active' if request.path == '/belts' else '' }}"><span class="nav-label">Belts</span><small class="nav-description">Ranks and grading</small></a>
<a href="/history" class="{{ 'active' if request.path == '/history' else '' }}"><span class="nav-label">About</span><small class="nav-description">Our story</small></a>
<a href="/competitions" class="{{ 'active' if request.path == '/competitions' else '' }}"><span class="nav-label">Competitions</span><small class="nav-description">Tournaments and results</small></a>
{% if user %}<a href="/dashboard" class="{{ 'active' if request.path in ['/dashboard','/admin','/parent','/accountant'] else '' }}"><span class="nav-label">Dashboard</span><small class="nav-description">Management overview</small></a><a href="/messages" class="{{ 'active' if request.path == '/messages' else '' }}"><span class="nav-label">Messages</span><small class="nav-description">Inbox and contact</small></a>
{% elif student_account %}<a href="{{ url_for('student_portal') }}"><span class="nav-label">My Student Portal</span><small class="nav-description">Your progress</small></a>
{% else %}<a href="/register" class="{{ 'active' if request.path == '/register' else '' }}"><span class="nav-label">Register</span><small class="nav-description">Join the academy</small></a><a class="nav-login {{ 'active' if request.path == '/login' else '' }}" href="/login"><span class="nav-label">Login</span><small class="nav-description">Account access</small></a>{% endif %}
</nav>
{% if user %}<a class="nav-logout" href="{{ url_for('logout') }}">Logout</a>{% elif student_account %}<a class="nav-logout" href="{{ url_for('student_logout') }}">Logout</a>{% endif %}
<form class="language-picker" method="POST" action="{{ url_for('set_language') }}">
<label class="visually-hidden" for="site-language">Select language</label>
<select id="site-language" name="language" aria-label="Select language">
{% for code, language_name in languages.items() %}<option value="{{ code }}" {{ 'selected' if language == code else '' }}>{{ language_name }}</option>{% endfor %}
</select>
<input type="hidden" name="next" value="{{ request.path }}">
<button type="submit" aria-label="Apply language">OK</button>
</form>
</div>
</header>
<main class="container">
{% with messages = get_flashed_messages(with_categories=true) %}
{% for category,message in messages %}<div class="notice {{ 'success' if category == 'success' else 'error' if category == 'error' else '' }}">{{ message }}</div>{% endfor %}
{% endwith %}
<div class="page-content">
{{ content }}
</div>
</main>
<footer><div class="footer-inner"><div><div class="footer-brand">UNITY <span>KARATE ACADEMY</span></div><p>Discipline • Respect • Strength • Excellence</p></div><div class="footer-meta"><p>© 2026 Unity Karate Academy</p><p class="developer-credit"><span>Developed by</span><strong>Cyusa Rwema Kevin</strong></p></div></div></footer>
<a class="whatsapp-float" href="https://wa.me/{{ whatsapp_number }}" target="_blank" rel="noopener noreferrer" aria-label="Chat with Unity Karate Academy on WhatsApp">
<span class="whatsapp-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 2.25a9.68 9.68 0 0 0-8.31 14.65L2.4 21.75l5.02-1.31A9.7 9.7 0 1 0 12 2.25Zm0 17.62a7.9 7.9 0 0 1-4.02-1.1l-.29-.17-2.98.78.8-2.9-.19-.3A7.92 7.92 0 1 1 12 19.87Zm4.35-5.93c-.24-.12-1.42-.7-1.64-.78-.22-.08-.38-.12-.54.12-.16.24-.62.78-.76.94-.14.16-.28.18-.52.06-.24-.12-1.02-.38-1.94-1.2-.72-.64-1.2-1.42-1.34-1.66-.14-.24-.02-.37.1-.49.1-.1.24-.28.36-.42.12-.14.16-.24.24-.4.08-.16.04-.3-.02-.42-.06-.12-.54-1.3-.74-1.78-.2-.47-.4-.4-.54-.4h-.46c-.16 0-.42.06-.64.3-.22.24-.84.82-.84 2s.86 2.32.98 2.48c.12.16 1.69 2.58 4.1 3.62.57.25 1.02.4 1.37.5.58.18 1.1.15 1.51.09.46-.07 1.42-.58 1.62-1.14.2-.56.2-1.04.14-1.14-.06-.1-.22-.16-.46-.28Z"/></svg></span>
<span class="whatsapp-label">Chat on WhatsApp</span></a>
<script>
(function () {
  const dictionary = {{ translations|tojson }};
  if (!dictionary) return;
  const normalize = value => value.replace(/\\s+/g, " ").trim();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    const parent = node.parentElement;
    if (!parent || parent.closest("script,style,svg,input,textarea,[data-no-translate]")) continue;
    const raw = node.nodeValue;
    const leading = raw.match(/^\\s*/)[0];
    const trailing = raw.match(/\\s*$/)[0];
    const original = normalize(raw);
    if (parent.tagName === "OPTION" && !parent.hasAttribute("value")) {
      parent.value = original;
    }
    if (dictionary[original]) {
      node.nodeValue = leading + dictionary[original] + trailing;
    } else {
      const prefix = Object.keys(dictionary).find(key => key.endsWith(":") && original.startsWith(key));
      if (prefix) {
        node.nodeValue = leading + dictionary[prefix] + original.slice(prefix.length) + trailing;
      }
    }
  }
  document.querySelectorAll("[placeholder],[aria-label],[title],img[alt]").forEach(element => {
    ["placeholder", "aria-label", "title", "alt"].forEach(attribute => {
      const original = element.getAttribute(attribute);
      if (original && dictionary[normalize(original)]) {
        element.setAttribute(attribute, dictionary[normalize(original)]);
      }
    });
  });
  const titleSuffix = " | Unity Karate Academy";
  if (document.title.endsWith(titleSuffix)) {
    const pageTitle = document.title.slice(0, -titleSuffix.length);
    if (dictionary[pageTitle]) document.title = dictionary[pageTitle] + titleSuffix;
  } else if (dictionary[document.title]) {
    document.title = dictionary[document.title];
  }
})();
</script>
</body></html>
"""


def page(title, template, **context):
    language = session.get("language", "en")
    if language not in LANGUAGES:
        language = "en"
    context.setdefault("user", current_user())
    context.setdefault("student_account", current_student_account())
    content = render_template_string(template, **context)
    return render_template_string(BASE, title=title, content=Markup(content), user=current_user(),
                                  student_account=current_student_account(),
                                  language=language, languages=LANGUAGES,
                                  translations=TRANSLATIONS.get(language, {}),
                                  logo_filename=academy_logo_filename(),
                                  whatsapp_number=WHATSAPP_NUMBER)


@app.route("/language", methods=["POST"])
def set_language():
    selected_language = request.form.get("language", "")
    if selected_language not in LANGUAGES:
        flash("Please select a supported language.", "error")
    else:
        session["language"] = selected_language

    next_page = request.form.get("next", "/")
    if not next_page.startswith("/") or next_page.startswith("//"):
        next_page = "/"
    return redirect(next_page)


def academy_logo_filename():
    for extension in (".png", ".jpg", ".jpeg", ".webp"):
        filename = "academy-logo" + extension
        if os.path.isfile(os.path.join(app.static_folder, filename)):
            return filename
    return None


def valid_image_upload(extension, data):
    if extension == ".png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if extension in [".jpg", ".jpeg"]:
        return data.startswith(b"\xff\xd8\xff")
    if extension == ".webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    return False


def read_belt_certificate_upload(upload):
    if not upload or not upload.filename:
        raise ValueError("Choose a certificate file to upload.")

    extension = os.path.splitext(upload.filename.lower())[1]
    if extension not in CERTIFICATE_EXTENSIONS:
        raise ValueError("Certificates must be PDF, PNG or JPG files.")

    file_data = upload.stream.read(MAX_CERTIFICATE_SIZE + 1)
    if len(file_data) > MAX_CERTIFICATE_SIZE:
        raise ValueError("Certificate files must be 10 MB or smaller.")
    if extension == ".pdf":
        valid_file = file_data.startswith(b"%PDF-")
    else:
        valid_file = valid_image_upload(extension, file_data)
    if not valid_file:
        raise ValueError("The uploaded file does not match its certificate format.")

    original_filename = secure_filename(upload.filename)
    if not original_filename:
        original_filename = "belt-certificate" + extension
    elif len(original_filename) > 255:
        base, suffix = os.path.splitext(original_filename)
        original_filename = base[:255 - len(suffix)] + suffix
    return extension, original_filename, file_data


def save_belt_certificate(exam, extension, original_filename, file_data):
    upload_directory = os.path.join(app.instance_path, "uploads", "certificates")
    filename = uuid.uuid4().hex + extension
    file_path = os.path.join(upload_directory, filename)

    try:
        os.makedirs(upload_directory, exist_ok=True)
        with open(file_path, "wb") as certificate_file:
            certificate_file.write(file_data)
    except OSError:
        try:
            os.remove(file_path)
        except FileNotFoundError:
            pass
        except OSError:
            app.logger.exception("Could not remove incomplete certificate upload %s.", filename)
        app.logger.exception("Could not save uploaded certificate for exam %s.", exam.id)
        return False

    certificate = UploadedBeltCertificate.query.filter_by(exam_id=exam.id).first()
    previous_filename = certificate.filename if certificate else None
    if certificate:
        certificate.filename = filename
        certificate.original_filename = original_filename
        certificate.uploaded_at = datetime.now(timezone.utc)
    else:
        db.session.add(UploadedBeltCertificate(
            exam_id=exam.id,
            filename=filename,
            original_filename=original_filename,
        ))

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        try:
            os.remove(file_path)
        except OSError:
            app.logger.exception("Could not remove failed certificate upload %s.", filename)
        app.logger.exception("Could not update uploaded certificate for exam %s.", exam.id)
        return False

    if previous_filename and previous_filename != filename:
        if os.path.basename(previous_filename) == previous_filename:
            previous_path = os.path.join(upload_directory, previous_filename)
            try:
                os.remove(previous_path)
            except FileNotFoundError:
                pass
            except OSError:
                app.logger.exception("Could not remove replaced certificate %s.", previous_filename)
    return True


def read_coach_photo_upload(upload, required=False):
    if not upload or not upload.filename:
        if required:
            raise ValueError("Choose a coach photo to upload.")
        return None

    extension = os.path.splitext(upload.filename.lower())[1]
    if extension not in LOGO_EXTENSIONS:
        raise ValueError("Coach photos must be PNG, JPG or WebP images.")

    image_data = upload.stream.read(MAX_COACH_PHOTO_SIZE + 1)
    if len(image_data) > MAX_COACH_PHOTO_SIZE:
        raise ValueError("Coach photos must be 5 MB or smaller.")
    if not valid_image_upload(extension, image_data):
        raise ValueError("The selected file is not a valid PNG, JPG or WebP image.")

    return extension, image_data


def save_coach_photo(coach, extension, image_data):
    upload_directory = os.path.join(app.static_folder, "uploads", "coaches")
    filename = uuid.uuid4().hex + extension
    image_path = os.path.join(upload_directory, filename)

    try:
        os.makedirs(upload_directory, exist_ok=True)
        with open(image_path, "wb") as image_file:
            image_file.write(image_data)
    except OSError:
        try:
            os.remove(image_path)
        except FileNotFoundError:
            pass
        except OSError:
            app.logger.exception("Could not remove incomplete coach photo upload %s.", filename)
        app.logger.exception("Could not save uploaded photo for coach %s.", coach.id)
        return False

    photo = CoachPhoto.query.filter_by(coach_id=coach.id).first()
    previous_filename = photo.filename if photo else None
    if photo:
        photo.filename = filename
        photo.uploaded_at = datetime.now(timezone.utc)
    else:
        db.session.add(CoachPhoto(coach_id=coach.id, filename=filename))

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        try:
            os.remove(image_path)
        except OSError:
            app.logger.exception("Could not remove failed coach photo upload %s.", filename)
        app.logger.exception("Could not update photo record for coach %s.", coach.id)
        return False

    if previous_filename and previous_filename != filename:
        if os.path.basename(previous_filename) == previous_filename:
            previous_path = os.path.join(upload_directory, previous_filename)
            try:
                os.remove(previous_path)
            except FileNotFoundError:
                pass
            except OSError:
                app.logger.exception("Could not remove replaced coach photo %s.", previous_filename)
    return True


# -------------------- HOME --------------------

@app.route("/")
def home():
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()
    template = """
    <section class="hero">
      <div class="hero-content">
        <div class="eyebrow">Train • Grow • Achieve</div>
        <h1 aria-label="Build Confidence at Unity Karate Academy">
          <span class="hero-word word-one">Build</span>
          <span class="hero-word word-two">Confidence</span>
          <span class="hero-word word-three">at</span><br>
          <span class="hero-brand"><span class="hero-word word-four">Unity</span>
          <span class="hero-word word-five">Karate</span>
          <span class="hero-word word-six">Academy</span></span>
        </h1>
        <p>Professional martial arts and youth development programs built on discipline, respect and excellence.</p>
        <div class="hero-actions">
          <a href="/register" class="btn">Register your child</a>
          <a href="/belts" class="btn btn-secondary">Explore belt levels</a>
        </div>
      </div>
      <div class="hero-media">
        <img class="hero-photo" src="{{ url_for('static', filename='hero-karate.png') }}"
             alt="Unity Karate Academy students celebrating their karate achievements">
      </div>
    </section>

    <section>
      <div class="section-heading"><div><h2>Our purpose</h2><p>More than training - a foundation for life.</p></div></div>
      <div class="grid grid-2">
        <article class="card vision-card"><h2>Our Vision</h2>
        <p>To develop disciplined, confident and responsible young people through martial arts, sports and cultural activities.</p></article>
        <article class="card vision-card"><h2>Our Mission</h2>
        <p>To provide quality sports training that promotes respect, teamwork, physical fitness and personal development.</p></article>
      </div>
    </section>

    <section>
      <div class="section-heading"><div><h2>Our programs</h2><p>Find the right activity for every learner.</p></div></div>
      <div class="grid">
      {% for sport in sports %}<article class="card program-card"><h3>{{ sport }}</h3>
      <p>Develop strong technique, confidence and character with guided training.</p>
      <a href="/register" class="btn">Join program</a></article>{% endfor %}
      </div>
    </section>

    <section>
      <div class="section-heading"><div><h2>Latest announcements</h2><p>Stay informed about academy updates.</p></div></div>
      {% for a in announcements %}<article class="card"><h3>{{ a.title }}</h3><p>{{ a.content }}</p>
      <span class="small">{{ a.created_at.strftime('%d %B %Y') }}</span></article>
      {% else %}<div class="card">No announcements available.</div>{% endfor %}
    </section>
    """
    return page("Home", template, sports=SPORTS, announcements=announcements)


# -------------------- REGISTRATION --------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        parent_name = request.form.get("parent_name", "").strip()
        child_name = request.form.get("child_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        telephone = request.form.get("telephone", "").strip()
        password = request.form.get("password", "")
        sport = request.form.get("sport", "")
        sex = request.form.get("sex", "")
        location = request.form.get("location", "").strip()
        academic_age = request.form.get("academic_age", "").strip()

        if not all([parent_name, child_name, email, telephone, password, sport, sex, location, academic_age]):
            flash("Please complete all registration fields.", "error")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
        elif sport not in SPORTS or sex not in ["Male", "Female"]:
            flash("Please select valid options.", "error")
        elif User.query.filter_by(email=email).first():
            flash("This email address is already registered.", "error")
        else:
            parent = User(full_name=parent_name, email=email, telephone=telephone,
                          password=generate_password_hash(password), role="parent")
            db.session.add(parent)
            db.session.flush()
            student = Student(parent_id=parent.id, full_name=child_name, sport=sport,
                              sex=sex, location=location, academic_age=academic_age)
            db.session.add(student)
            db.session.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))

    template = """
    <section class="auth-shell auth-shell-register">
    <aside class="auth-promo" aria-labelledby="register-promo-title">
    <div class="auth-promo-label">Unity Karate Academy</div>
    <h2 id="register-promo-title">Strong skills.<br><span>Stronger character.</span></h2>
    <p class="auth-promo-copy">Give your child a positive place to learn, move and grow through sport.</p>
    <ul class="auth-benefits"><li>Training that builds focus and confidence</li>
    <li>Karate and cultural sports programs</li><li>Stay connected through your parent account</li></ul>
    <div class="auth-motto">DISCIPLINE &nbsp;•&nbsp; RESPECT &nbsp;•&nbsp; EXCELLENCE</div>
    </aside>
    <div class="auth-card">
    <div class="auth-promo-label">Parent registration</div><h1>Create your account</h1>
    <p class="auth-intro">Start with your details and add your child to an academy program.</p>
    <form method="POST"><div class="auth-grid">
    <div><label for="parent-name">Parent's full name</label><input id="parent-name" name="parent_name" autocomplete="name" required></div>
    <div><label for="child-name">Child's full name</label><input id="child-name" name="child_name" required></div>
    <div><label for="register-email">Email address</label><input id="register-email" type="email" name="email" autocomplete="email" required></div>
    <div><label for="register-telephone">Telephone number</label><input id="register-telephone" name="telephone" autocomplete="tel" required></div>
    <div><label for="register-password">Password (minimum 8 characters)</label><input id="register-password" type="password" name="password" minlength="8" autocomplete="new-password" required></div>
    <div><label for="register-sport">Select program</label><select id="register-sport" name="sport" required><option value="">Choose program</option>
    {% for s in sports %}<option value="{{ s }}">{{ s }}</option>{% endfor %}</select></div>
    <div><label for="child-sex">Sex</label><select id="child-sex" name="sex" required><option value="">Select sex</option><option>Male</option><option>Female</option></select></div>
    <div><label for="child-location">Location</label><input id="child-location" name="location" required></div>
    <div class="full-row"><label for="academic-age">Academic level / age</label><input id="academic-age" name="academic_age" placeholder="e.g. Primary 4 or 12 years" required></div>
    </div><button class="btn">Create account</button></form>
    <p class="auth-footnote">Already registered? <a href="/login">Log in</a></p>
    </div></section>
    """
    return page("Register", template, sports=SPORTS)


# -------------------- LOGIN / LOGOUT --------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            language = session.get("language", "en")
            session.clear()
            if language in LANGUAGES:
                session["language"] = language
            session["user_id"] = user.id
            flash("Welcome, " + user.full_name, "success")
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "error")

    template = """
    <section class="auth-shell auth-shell-login">
    <aside class="auth-promo" aria-labelledby="login-promo-title">
    <div class="auth-promo-label">Welcome to the academy</div>
    <h2 id="login-promo-title">Your journey.<br><span>Your progress.</span></h2>
    <p class="auth-promo-copy">Sign in to stay connected with your training, account information and the Unity Karate Academy community.</p>
    <ul class="auth-benefits"><li>Check your program and account details</li>
    <li>Keep up with schedules and announcements</li><li>Contact the academy team</li></ul>
    <div class="auth-motto">DISCIPLINE &nbsp;•&nbsp; RESPECT &nbsp;•&nbsp; EXCELLENCE</div>
    </aside>
    <div class="auth-card">
    <div class="auth-promo-label">Member access</div><h1>Welcome back</h1>
    <p class="auth-intro">Log in to access your academy account.</p>
    <form method="POST"><label for="login-email">Email address</label><input id="login-email" type="email" name="email" autocomplete="email" required>
    <label for="login-password">Password</label><input id="login-password" type="password" name="password" autocomplete="current-password" required>
    <div class="auth-security">Your account is protected by secure password authentication.</div>
    <button class="btn">Log in</button></form>
    <p class="auth-footnote">New to the academy? <a href="/register">Create an account</a></p>
    </div></section>
    """
    return page("Login", template)


@app.route("/logout")
def logout():
    language = session.get("language", "en")
    session.clear()
    if language in LANGUAGES:
        session["language"] = language
    flash("You have logged out.", "success")
    return redirect(url_for("home"))


@app.route("/student/register", methods=["GET", "POST"])
def student_register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if (not full_name or len(full_name) > 150 or "@" not in email or len(email) > 150
                or len(password) < 8):
            flash("Enter your name, a valid email address, and a password of at least 8 characters.", "error")
            return redirect(url_for("student_register"))
        if User.query.filter_by(email=email).first() or StudentPortalAccount.query.filter_by(email=email).first():
            flash("That email address is already registered. Use another address or sign in.", "error")
            return redirect(url_for("student_register"))

        db.session.add(StudentPortalAccount(
            full_name=full_name,
            email=email,
            password=generate_password_hash(password),
        ))
        db.session.commit()
        flash("Portal request submitted. An administrator must link your account to your student record before you can sign in.", "success")
        return redirect(url_for("student_login"))

    template = """
    <section class="auth-shell"><aside class="auth-promo">
      <div class="auth-promo-label">Student portal</div><h2>Your training.<br><span>Your progress.</span></h2>
      <p class="auth-promo-copy">Create a student login to follow your belt level, attendance, payments and achievements.</p>
      <div class="auth-motto">DISCIPLINE &nbsp;•&nbsp; RESPECT &nbsp;•&nbsp; EXCELLENCE</div>
    </aside><div class="auth-card"><div class="auth-promo-label">Student access</div>
      <h1>Create a student account</h1><p class="auth-intro">The academy will connect your account to your student record before access is enabled.</p>
      <form method="POST"><label for="student-full-name">Student full name</label>
      <input id="student-full-name" name="full_name" autocomplete="name" maxlength="150" required>
      <label for="student-register-email">Email address</label>
      <input id="student-register-email" type="email" name="email" autocomplete="email" maxlength="150" required>
      <label for="student-register-password">Password (minimum 8 characters)</label>
      <input id="student-register-password" type="password" name="password" minlength="8" autocomplete="new-password" required>
      <button class="btn">Request student access</button></form>
      <p class="auth-footnote">Already requested access? <a href="{{ url_for('student_login') }}">Student sign in</a></p>
    </div></section>
    """
    return page("Student Registration", template)


@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        account = StudentPortalAccount.query.filter_by(email=email).first()
        if account and check_password_hash(account.password, password):
            if account.status != "Active" or not account.student_id:
                flash("Your account is awaiting academy approval and student-record linking.", "error")
            else:
                language = session.get("language", "en")
                session.clear()
                if language in LANGUAGES:
                    session["language"] = language
                session["student_account_id"] = account.id
                flash("Welcome to your student portal.", "success")
                return redirect(url_for("student_portal"))
        else:
            flash("Incorrect student email or password.", "error")

    template = """
    <section class="auth-shell"><aside class="auth-promo">
      <div class="auth-promo-label">Student portal</div><h2>Train with focus.<br><span>Track your growth.</span></h2>
      <p class="auth-promo-copy">Sign in to view your belt, attendance, payment history and competition achievements.</p>
      <div class="auth-motto">DISCIPLINE &nbsp;•&nbsp; RESPECT &nbsp;•&nbsp; EXCELLENCE</div>
    </aside><div class="auth-card"><div class="auth-promo-label">Student access</div>
      <h1>Student sign in</h1><p class="auth-intro">Use the email and password you registered with.</p>
      <form method="POST"><label for="student-login-email">Email address</label>
      <input id="student-login-email" type="email" name="email" autocomplete="email" required>
      <label for="student-login-password">Password</label>
      <input id="student-login-password" type="password" name="password" autocomplete="current-password" required>
      <button class="btn">Sign in to student portal</button></form>
      <p class="auth-footnote">New student? <a href="{{ url_for('student_register') }}">Create an account</a></p>
      <p class="auth-footnote"><a href="{{ url_for('login') }}">Parent or staff sign in</a></p>
    </div></section>
    """
    return page("Student Sign In", template)


@app.route("/student/logout")
def student_logout():
    language = session.get("language", "en")
    session.clear()
    if language in LANGUAGES:
        session["language"] = language
    flash("You have logged out.", "success")
    return redirect(url_for("student_login"))


@app.route("/student/portal")
@student_portal_required
def student_portal():
    account = current_student_account()
    student = account.student
    attendance = StudentAttendance.query.filter_by(student_id=student.id).order_by(
        StudentAttendance.attendance_date.desc()
    ).limit(50).all()
    payments = Payment.query.filter_by(student_id=student.id).order_by(Payment.payment_date.desc()).all()
    achievements = TournamentEntry.query.filter_by(student_id=student.id).join(Tournament).order_by(
        Tournament.event_date.desc()
    ).all()
    certificates = BeltExam.query.filter_by(student_id=student.id, result="Pass").order_by(
        BeltExam.exam_date.desc()
    ).all()
    template = """
    <h1>My Student Portal</h1><div class="card"><h2>Welcome, {{ student.full_name }}</h2>
    <p>Program: {{ student.sport }} · Current belt: <strong>{{ student.belt }}</strong></p>
    <p>Portal account: {{ account.email }}</p></div>
    <div class="card table-wrap"><h2>Attendance</h2><table>
      <tr><th>Date</th><th>Status</th><th>Notes</th></tr>
      {% for record in attendance %}<tr><td>{{ record.attendance_date.strftime('%d-%m-%Y') }}</td>
      <td>{{ record.status }}</td><td>{{ record.notes or '—' }}</td></tr>
      {% else %}<tr><td colspan="3">No attendance records yet.</td></tr>{% endfor %}
    </table></div>
    <div class="card table-wrap"><h2>Payment history</h2><table>
      <tr><th>Date</th><th>Amount</th><th>Method</th><th>Status</th></tr>
      {% for payment in payments %}<tr><td>{{ payment.payment_date.strftime('%d-%m-%Y') }}</td>
      <td>{{ '%.2f'|format(payment.amount) }} RWF</td><td>{{ payment.method or '—' }}</td><td>{{ payment.status }}</td></tr>
      {% else %}<tr><td colspan="4">No payment records yet.</td></tr>{% endfor %}
    </table></div>
    <div class="card table-wrap"><h2>Competition achievements</h2><table>
      <tr><th>Competition</th><th>Date</th><th>Division</th><th>Result</th><th>Medal</th></tr>
      {% for entry in achievements %}<tr><td>{{ entry.tournament.name }}</td>
      <td>{{ entry.tournament.event_date.strftime('%d-%m-%Y') }}</td><td>{{ entry.division }}</td>
      <td>{{ entry.result or '—' }}</td><td>{{ entry.medal or '—' }}</td></tr>
      {% else %}<tr><td colspan="5">No competition achievements recorded yet.</td></tr>{% endfor %}
    </table></div>
    <div class="card"><h2>Belt certificates</h2>{% for exam in certificates %}
      <div class="notice"><strong>{{ exam.target_belt }}</strong> · {{ exam.exam_date.strftime('%d-%m-%Y') }}
      {% if exam.certificate_number %}<br><a href="{{ url_for('download_generated_certificate_pdf', exam_id=exam.id) }}">Download generated PDF</a>{% endif %}
      {% if exam.uploaded_certificate %}<br><a href="{{ url_for('download_belt_certificate', exam_id=exam.id) }}">Download uploaded certificate</a>{% endif %}
      </div>
    {% else %}<p>No certificates available yet.</p>{% endfor %}</div>
    """
    return page("My Student Portal", template, account=account, student=student,
                attendance=attendance, payments=payments, achievements=achievements,
                certificates=certificates)


@app.route("/admin/student-accounts", methods=["GET", "POST"])
@role_required("admin")
def student_accounts():
    if request.method == "POST":
        action = request.form.get("action")
        account = db.session.get(StudentPortalAccount, request.form.get("account_id", type=int))
        if not account:
            flash("Select a valid student portal account.", "error")
        elif action == "link":
            student = db.session.get(Student, request.form.get("student_id", type=int))
            if not student:
                flash("Select a valid student record.", "error")
            elif account.student_id:
                flash("This account is already linked. Unlink it before choosing another student.", "error")
            elif StudentPortalAccount.query.filter_by(student_id=student.id).first():
                flash("This student is already linked to a portal account.", "error")
            else:
                account.student_id = student.id
                account.status = "Active"
                db.session.commit()
                flash("Student portal account activated and linked.", "success")
        elif action == "unlink":
            account.student_id = None
            account.status = "Pending"
            db.session.commit()
            flash("Student portal account unlinked and access paused.", "success")
        else:
            flash("Choose a valid student account action.", "error")
        return redirect(url_for("student_accounts"))

    accounts = StudentPortalAccount.query.order_by(StudentPortalAccount.created_at.desc()).all()
    linked_ids = [account.student_id for account in accounts if account.student_id]
    students = Student.query.filter(~Student.id.in_(linked_ids)).order_by(
        Student.full_name.asc()
    ).all() if linked_ids else Student.query.order_by(Student.full_name.asc()).all()
    template = """
    <h1>Student Portal Accounts</h1>
    <p class="gallery-intro">Student sign-ups remain pending until an administrator matches them to the correct academy record.</p>
    <div class="card table-wrap"><table><tr><th>Student applicant</th><th>Email</th><th>Status / linked record</th><th>Action</th></tr>
      {% for account in accounts %}<tr><td>{{ account.full_name }}</td><td>{{ account.email }}</td>
      <td>{{ account.status }}{% if account.student %}<br>{{ account.student.full_name }} — {{ account.student.sport }}{% endif %}</td><td>
      {% if not account.student_id %}<form method="POST">
        <input type="hidden" name="action" value="link"><input type="hidden" name="account_id" value="{{ account.id }}">
        <select name="student_id" aria-label="Select matching student" required>
          <option value="">Select matching student</option>{% for student in students %}
          <option value="{{ student.id }}">{{ student.full_name }} — {{ student.sport }} ({{ student.parent.full_name }})</option>{% endfor %}
        </select><button class="btn">Approve and link</button>
      </form>{% else %}<form method="POST">
        <input type="hidden" name="action" value="unlink"><input type="hidden" name="account_id" value="{{ account.id }}">
        <button class="btn btn-danger">Unlink account</button></form>{% endif %}
      </td></tr>{% else %}<tr><td colspan="4">No student portal requests yet.</td></tr>{% endfor %}
    </table></div>
    """
    return page("Student Portal Accounts", template, accounts=accounts, students=students)


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    if user.role == "admin":
        return redirect(url_for("admin_dashboard"))
    if user.role == "accountant":
        return redirect(url_for("accountant_dashboard"))
    return redirect(url_for("parent_dashboard"))


# -------------------- ADMIN DASHBOARD --------------------

@app.route("/admin")
@role_required("admin")
def admin_dashboard():
    template = """
    <h1>Dashboard</h1><div class="grid">
    <div class="card"><h3>Accounts</h3><p class="stat">{{ users }}</p></div>
    <div class="card"><h3>Students</h3><p class="stat">{{ students }}</p></div>
    <div class="card"><h3>Payments</h3><p class="stat">{{ payments }}</p></div>
    <div class="card"><h3>Announcements</h3><p class="stat">{{ announcements }}</p></div></div>
    <h2>Management</h2><div class="admin-module-grid">
    <section class="card admin-module"><h2>Students</h2><p>Profiles, sport programs, and student portal access.</p>
      <div class="admin-module-links"><a class="btn" href="/admin/manage">Manage Students</a><a class="btn" href="{{ url_for('student_accounts') }}">Portal Accounts</a></div></section>
    <section class="card admin-module"><h2>Parents</h2><p>Parent accounts and their registered children.</p>
      <div class="admin-module-links"><a class="btn" href="{{ url_for('admin_parents') }}">Manage Parents</a></div></section>
    <section class="card admin-module"><h2>Coaches</h2><p>Coach profiles, assignments, attendance, and evaluations.</p>
      <div class="admin-module-links"><a class="btn" href="/coaches">Coach Profiles</a><a class="btn" href="/coach-management">Coach Management</a></div></section>
    <section class="card admin-module"><h2>Attendance</h2><p>Mark attendance and review monthly reports.</p>
      <div class="admin-module-links"><a class="btn" href="/attendance">Record Attendance</a><a class="btn" href="/attendance/report">Reports</a></div></section>
    <section class="card admin-module"><h2>Classes &amp; Training</h2><p>Training schedules and online lessons.</p>
      <div class="admin-module-links"><a class="btn" href="/schedule">Class Schedule</a><a class="btn" href="{{ url_for('learning_center') }}">Learning Center</a></div></section>
    <section class="card admin-module"><h2>Belts &amp; Examinations</h2><p>Schedule exams, record grades, and promote students.</p>
      <div class="admin-module-links"><a class="btn" href="/belt-exams">Manage Examinations</a></div></section>
    <section class="card admin-module"><h2>Competitions</h2><p>Competitor registration, results, and medals.</p>
      <div class="admin-module-links"><a class="btn" href="/competitions">Manage Competitions</a></div></section>
    <section class="card admin-module"><h2>Payments &amp; Accounting</h2><p>Record payments and review account activity.</p>
      <div class="admin-module-links"><a class="btn" href="/payments">Payment Records</a></div></section>
    <section class="card admin-module"><h2>Equipment &amp; Inventory</h2><p>Uniforms, belts, stock, sales, and distributions.</p>
      <div class="admin-module-links"><a class="btn" href="/equipment">Manage Inventory</a></div></section>
    <section class="card admin-module"><h2>Announcements &amp; Messages</h2><p>Share academy news and respond to members.</p>
      <div class="admin-module-links"><a class="btn" href="/announcements">Announcements</a><a class="btn" href="/messages">Messages</a></div></section>
    <section class="card admin-module"><h2>Activities &amp; Events</h2><p>Plan and publish academy events and activities.</p>
      <div class="admin-module-links"><a class="btn" href="/activities">Activities</a><a class="btn" href="{{ url_for('events_calendar') }}">Events Calendar</a></div></section>
    <section class="card admin-module"><h2>Certificates</h2><p>Generate, print, and upload belt certificates.</p>
      <div class="admin-module-links"><a class="btn" href="/belt-exams#certificate-section">Manage Certificates</a></div></section>
    <section class="card admin-module"><h2>Reports &amp; Analytics</h2><p>Academy enrollment, attendance, payments, and results.</p>
      <div class="admin-module-links"><a class="btn" href="{{ url_for('admin_reports') }}">View Reports</a></div></section>
    <section class="card admin-module"><h2>Settings &amp; User Management</h2><p>Staff accounts, portal approvals, and academy branding.</p>
      <div class="admin-module-links"><a class="btn" href="/admin#staff-accounts">Staff Accounts</a>
      <a class="btn" href="/admin#academy-branding">Academy Branding</a><a class="btn" href="{{ url_for('student_accounts') }}">Portal Approvals</a></div></section>
    </div>
    <div class="card upload-card" id="academy-branding"><h2>Academy logo</h2>
    {% if logo_filename %}<p class="small">Current logo: {{ logo_filename }}</p>{% else %}<p class="small">No custom logo uploaded yet.</p>{% endif %}
    <form method="POST" action="/admin/upload-logo" enctype="multipart/form-data">
    <label for="academy-logo">Upload a logo (PNG, JPG or WebP; maximum 2 MB)</label>
    <input id="academy-logo" type="file" name="logo" accept=".png,.jpg,.jpeg,.webp,image/png,image/jpeg,image/webp" required>
    <button class="btn">UPLOAD LOGO</button></form></div>
    <div class="card" id="staff-accounts"><h2>Create Staff Account</h2><form method="POST" action="/admin/create-staff">
    <label>Full Name</label><input name="name" required><label>Email</label><input type="email" name="email" required>
    <label>Telephone</label><input name="telephone"><label>Password (minimum 8 characters)</label>
    <input type="password" name="password" minlength="8" required><label>Account Type</label>
    <select name="role"><option value="accountant">Accountant</option><option value="admin">Administrator</option></select>
    <button class="btn">CREATE ACCOUNT</button></form></div>
    """
    return page("Dashboard", template, users=User.query.count(),
                students=Student.query.count(), payments=Payment.query.count(),
                announcements=Announcement.query.count(), logo_filename=academy_logo_filename())


@app.route("/admin/upload-logo", methods=["POST"])
@role_required("admin")
def upload_logo():
    if request.content_length and request.content_length > MAX_LOGO_SIZE + 64 * 1024:
        flash("Logo image must be 2 MB or smaller.", "error")
        return redirect(url_for("admin_dashboard"))

    upload = request.files.get("logo")
    if not upload or not upload.filename:
        flash("Choose an image file to upload.", "error")
        return redirect(url_for("admin_dashboard"))

    extension = os.path.splitext(upload.filename.lower())[1]
    if extension not in LOGO_EXTENSIONS:
        flash("Logo must be a PNG, JPG or WebP image.", "error")
        return redirect(url_for("admin_dashboard"))

    image_data = upload.stream.read(MAX_LOGO_SIZE + 1)
    if len(image_data) > MAX_LOGO_SIZE:
        flash("Logo image must be 2 MB or smaller.", "error")
        return redirect(url_for("admin_dashboard"))
    if not valid_image_upload(extension, image_data):
        flash("The uploaded file does not match its image format.", "error")
        return redirect(url_for("admin_dashboard"))

    filename = "academy-logo" + extension
    with open(os.path.join(app.static_folder, filename), "wb") as logo_file:
        logo_file.write(image_data)

    for old_extension in LOGO_EXTENSIONS:
        old_filename = "academy-logo" + old_extension
        old_path = os.path.join(app.static_folder, old_filename)
        if old_filename != filename and os.path.isfile(old_path):
            os.remove(old_path)

    flash("Academy logo uploaded successfully.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/create-staff", methods=["POST"])
@role_required("admin")
def create_staff():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    telephone = request.form.get("telephone", "").strip()
    password = request.form.get("password", "")
    role = request.form.get("role")
    if not name or not email or len(password) < 8 or role not in ["admin", "accountant"]:
        flash("Please provide valid staff account details.", "error")
    elif User.query.filter_by(email=email).first():
        flash("Email already exists.", "error")
    else:
        db.session.add(User(full_name=name, email=email, telephone=telephone,
                            password=generate_password_hash(password), role=role))
        db.session.commit()
        flash("Staff account created successfully.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/manage", methods=["GET", "POST"])
@role_required("admin")
def manage_students():
    if request.method == "POST":
        student = db.session.get(Student, request.form.get("student_id", type=int))
        status = request.form.get("status")
        belt = request.form.get("belt")
        if student:
            if status in ["Pending", "Approved", "Rejected"]:
                student.registration_status = status
            if belt in BELTS:
                student.belt = belt
            db.session.commit()
            flash("Student information updated.", "success")
        return redirect(url_for("manage_students"))

    template = """
    <h1>Manage Students and Belt Levels</h1><div class="card table-wrap"><table>
    <tr><th>Child</th><th>Parent</th><th>Sport</th><th>Update</th></tr>
    {% for s in students %}<tr><td>{{ s.full_name }}</td><td>{{ s.parent.full_name }}</td><td>{{ s.sport }}</td>
    <td><form method="POST"><input type="hidden" name="student_id" value="{{ s.id }}">
    <select name="status">{% for st in ['Pending','Approved','Rejected'] %}<option {% if s.registration_status == st %}selected{% endif %}>{{ st }}</option>{% endfor %}</select>
    <select name="belt">{% for b in belts %}<option {% if s.belt == b %}selected{% endif %}>{{ b }}</option>{% endfor %}</select>
    <button class="btn">Save</button></form></td></tr>{% else %}<tr><td colspan="4">No students registered.</td></tr>{% endfor %}
    </table></div>
    """
    return page("Manage Students", template, students=Student.query.all(), belts=BELTS)


@app.route("/admin/parents")
@role_required("admin")
def admin_parents():
    parents = User.query.filter_by(role="parent").order_by(User.full_name.asc()).all()
    parent_ids = [parent.id for parent in parents]
    children = {parent.id: [] for parent in parents}
    if parent_ids:
        for student in Student.query.filter(Student.parent_id.in_(parent_ids)).order_by(
            Student.full_name.asc()
        ).all():
            children[student.parent_id].append(student)

    template = """
    <h1>Parents</h1><p class="gallery-intro">Parent accounts and the students registered with each family.</p>
    <div class="card table-wrap"><table><tr><th>Parent</th><th>Email</th><th>Telephone</th><th>Students</th></tr>
    {% for parent in parents %}<tr><td>{{ parent.full_name }}</td><td>{{ parent.email }}</td>
    <td>{{ parent.telephone or '—' }}</td><td>{% for student in children[parent.id] %}
    <div><strong>{{ student.full_name }}</strong> · {{ student.sport }} · {{ student.registration_status }}</div>
    {% else %}No students linked{% endfor %}</td></tr>
    {% else %}<tr><td colspan="4">No parent accounts registered.</td></tr>{% endfor %}</table></div>
    """
    return page("Parents", template, parents=parents, children=children)


@app.route("/reports")
@role_required("admin")
def admin_reports():
    today = date.today()
    month_start = today.replace(day=1)
    if month_start.month == 12:
        month_end = date(month_start.year + 1, 1, 1)
    else:
        month_end = date(month_start.year, month_start.month + 1, 1)

    attendance_records = StudentAttendance.query.filter(
        StudentAttendance.attendance_date >= month_start,
        StudentAttendance.attendance_date < month_end,
    ).all()
    attendance_summary = {status: 0 for status in ATTENDANCE_STATUSES}
    for record in attendance_records:
        attendance_summary[record.status] += 1

    paid_total = db.session.query(db.func.sum(Payment.amount)).filter(
        Payment.status == "Paid"
    ).scalar() or 0
    upcoming_events = AcademyEvent.query.filter(AcademyEvent.event_date >= today).count()
    student_count = Student.query.count()
    parent_count = User.query.filter_by(role="parent").count()
    coach_count = Coach.query.count()
    medal_count = TournamentEntry.query.filter(TournamentEntry.medal.isnot(None)).count()
    pending_accounts = StudentPortalAccount.query.filter_by(status="Pending").count()
    chart_colors = ["#087f6c", "#e7a83e", "#4f83cc", "#c45b64", "#8b63bd", "#3197a8"]

    def pie_gradient(items):
        total = sum(item["count"] for item in items)
        if not total:
            return "conic-gradient(#e1e7ee 0deg 360deg)"
        stops = []
        current_angle = 0.0
        for item in items:
            if not item["count"]:
                continue
            next_angle = current_angle + item["count"] / total * 360
            stops.append(
                f"{item['color']} {current_angle:.1f}deg {next_angle:.1f}deg"
            )
            current_angle = next_angle
        return "conic-gradient(" + ", ".join(stops) + ")"

    sport_rows = db.session.query(
        Student.sport, db.func.count(Student.id)
    ).group_by(Student.sport).order_by(Student.sport).all()
    students_by_sport = [
        {
            "label": sport or "Unassigned",
            "count": count,
            "color": chart_colors[index % len(chart_colors)],
        }
        for index, (sport, count) in enumerate(sport_rows)
    ]
    student_pie_gradient = pie_gradient(students_by_sport)

    attendance_pie = [
        {
            "label": status,
            "count": attendance_summary[status],
            "color": chart_colors[index],
        }
        for index, status in enumerate(ATTENDANCE_STATUSES)
    ]
    attendance_pie_gradient = pie_gradient(attendance_pie)

    week_start = today - timedelta(days=6)
    attendance_by_day = {week_start + timedelta(days=index): 0 for index in range(7)}
    for record in StudentAttendance.query.filter(
        StudentAttendance.attendance_date >= week_start,
        StudentAttendance.attendance_date <= today,
    ).all():
        attendance_by_day[record.attendance_date] += 1
    attendance_day_max = max(attendance_by_day.values(), default=0)
    attendance_trend = [
        {
            "label": attendance_day.strftime("%a"),
            "full_label": attendance_day.strftime("%d %b"),
            "count": count,
            "height": round(count / attendance_day_max * 100) if attendance_day_max else 0,
        }
        for attendance_day, count in attendance_by_day.items()
    ]

    month_keys = []
    for offset in range(5, -1, -1):
        month_index = today.year * 12 + today.month - 1 - offset
        month_year, month_zero_indexed = divmod(month_index, 12)
        month_number = month_zero_indexed + 1
        month_keys.append((month_year, month_number))
    first_month = date(month_keys[0][0], month_keys[0][1], 1)
    next_month = date(today.year + 1, 1, 1) if today.month == 12 else date(today.year, today.month + 1, 1)
    monthly_payments = Payment.query.filter(
        Payment.status == "Paid",
        Payment.payment_date >= datetime.combine(first_month, datetime.min.time()),
        Payment.payment_date < datetime.combine(next_month, datetime.min.time()),
    ).all()
    revenue_by_month = {key: 0.0 for key in month_keys}
    for payment in monthly_payments:
        revenue_key = (payment.payment_date.year, payment.payment_date.month)
        if revenue_key in revenue_by_month:
            revenue_by_month[revenue_key] += payment.amount
    revenue_max = max(revenue_by_month.values(), default=0)
    revenue_trend = [
        {
            "label": date(year, month_number, 1).strftime("%b"),
            "full_label": date(year, month_number, 1).strftime("%b %Y"),
            "amount": amount,
            "height": round(amount / revenue_max * 100) if revenue_max else 0,
        }
        for (year, month_number), amount in revenue_by_month.items()
    ]
    recent_revenue_total = sum(revenue_by_month.values())

    belt_rows = db.session.query(
        Student.belt, db.func.count(Student.id)
    ).group_by(Student.belt).order_by(Student.belt).all()
    belt_max = max((count for _, count in belt_rows), default=0)
    belt_distribution = [
        {
            "label": belt or "Unassigned",
            "count": count,
            "width": round(count / belt_max * 100) if belt_max else 0,
        }
        for belt, count in belt_rows
    ]

    template = """
    <h1>Reports &amp; Analytics</h1><p class="gallery-intro">Current academy activity and operational totals.</p>
    <div class="grid">
      <div class="card"><h3>Students</h3><p class="stat">{{ student_count }}</p></div>
      <div class="card"><h3>Parents</h3><p class="stat">{{ parent_count }}</p></div>
      <div class="card"><h3>Coaches</h3><p class="stat">{{ coach_count }}</p></div>
      <div class="card"><h3>Paid total</h3><p class="stat">{{ '%.2f'|format(paid_total) }} RWF</p></div>
      <div class="card"><h3>Medals recorded</h3><p class="stat">{{ medal_count }}</p></div>
      <div class="card"><h3>Upcoming events</h3><p class="stat">{{ upcoming_events }}</p></div>
      <div class="card"><h3>Portal requests</h3><p class="stat">{{ pending_accounts }}</p></div>
    </div>
    <h2 class="analytics-title">Academy analytics</h2>
    <div class="analytics-grid">
      <section class="card analytics-card">
        <div class="chart-heading"><h3>Students by program</h3><span>Pie chart</span></div>
        {% if students_by_sport %}
        <div class="donut-layout">
          <div class="donut-chart" style="--chart-gradient: {{ student_pie_gradient }};" role="img" aria-label="Student distribution by program">
            <div class="donut-total"><strong>{{ student_count }}</strong><span>students</span></div>
          </div>
          <ul class="chart-legend">{% for item in students_by_sport %}
            <li><span><i class="legend-dot" style="--chart-color: {{ item.color }};"></i>{{ item.label }}</span><strong>{{ item.count }}</strong></li>
          {% endfor %}</ul>
        </div>
        {% else %}<p>No student records yet.</p>{% endif %}
      </section>
      <section class="card analytics-card">
        <div class="chart-heading"><h3>Attendance status</h3><span>{{ month_label }}</span></div>
        <div class="donut-layout">
          <div class="donut-chart" style="--chart-gradient: {{ attendance_pie_gradient }};" role="img" aria-label="Attendance status chart">
            <div class="donut-total"><strong>{{ attendance_total }}</strong><span>records</span></div>
          </div>
          <ul class="chart-legend">{% for item in attendance_pie %}
            <li><span><i class="legend-dot" style="--chart-color: {{ item.color }};"></i>{{ item.label }}</span><strong>{{ item.count }}</strong></li>
          {% endfor %}</ul>
        </div>
      </section>
      <section class="card analytics-card">
        <div class="chart-heading"><h3>Attendance histogram</h3><span>Last 7 days</span></div>
        <div class="bar-chart" style="--bar-count: 7;" role="img" aria-label="Attendance records per day over the last seven days">
          {% for item in attendance_trend %}<div class="bar-column">
            <span class="bar-value">{{ item.count }}</span>
            <div class="bar-plot"><span class="bar-fill" style="height: {{ item.height }}%;"></span></div>
            <span class="bar-label" title="{{ item.full_label }}">{{ item.label }}</span>
          </div>{% endfor %}
        </div>
        {% if not attendance_week_total %}<p class="chart-note">No attendance records in this period.</p>{% endif %}
      </section>
      <section class="card analytics-card">
        <div class="chart-heading"><h3>Paid revenue</h3><span>Last 6 months · RWF</span></div>
        <div class="bar-chart" style="--bar-count: 6;" role="img" aria-label="Paid revenue per month for the last six months">
          {% for item in revenue_trend %}<div class="bar-column">
            <span class="bar-value">{{ '%.0f'|format(item.amount) }}</span>
            <div class="bar-plot"><span class="bar-fill revenue-fill" style="height: {{ item.height }}%;"></span></div>
            <span class="bar-label" title="{{ item.full_label }}">{{ item.label }}</span>
          </div>{% endfor %}
        </div>
        {% if not recent_revenue_total %}<p class="chart-note">No paid revenue recorded in this period.</p>{% endif %}
      </section>
      <section class="card analytics-card belt-chart-card">
        <div class="chart-heading"><h3>Students by belt</h3><span>{{ student_count }} students</span></div>
        {% if belt_distribution %}{% for item in belt_distribution %}
          <div class="belt-bar-row"><div><span>{{ item.label }}</span><strong>{{ item.count }}</strong></div>
            <div class="belt-track"><span style="width: {{ item.width }}%;"></span></div></div>
        {% endfor %}{% else %}<p>No student records yet.</p>{% endif %}
      </section>
    </div>
    <div class="card table-wrap"><h2>Attendance · {{ month_label }}</h2><table>
      <tr><th>Present</th><th>Absent</th><th>Late</th><th>Total records</th></tr>
      <tr><td>{{ attendance_summary['Present'] }}</td><td>{{ attendance_summary['Absent'] }}</td>
      <td>{{ attendance_summary['Late'] }}</td><td>{{ attendance_total }}</td></tr>
    </table><p><a class="btn" href="{{ url_for('attendance_report', month=month_value) }}">Open monthly attendance report</a></p></div>
    """
    return page(
        "Reports & Analytics", template,
        student_count=student_count,
        parent_count=parent_count,
        coach_count=coach_count,
        paid_total=paid_total,
        medal_count=medal_count,
        upcoming_events=upcoming_events,
        pending_accounts=pending_accounts,
        attendance_summary=attendance_summary,
        attendance_total=len(attendance_records),
        month_label=month_start.strftime("%B %Y"),
        month_value=month_start.strftime("%Y-%m"),
        students_by_sport=students_by_sport,
        student_pie_gradient=student_pie_gradient,
        attendance_pie=attendance_pie,
        attendance_pie_gradient=attendance_pie_gradient,
        attendance_trend=attendance_trend,
        attendance_week_total=sum(attendance_by_day.values()),
        revenue_trend=revenue_trend,
        recent_revenue_total=recent_revenue_total,
        belt_distribution=belt_distribution,
    )


# -------------------- STUDENT ATTENDANCE --------------------

@app.route("/attendance", methods=["GET", "POST"])
@role_required("admin")
def attendance():
    if request.method == "POST":
        student = db.session.get(Student, request.form.get("student_id", type=int))
        status = request.form.get("status")
        notes = request.form.get("notes", "").strip()
        try:
            attendance_date = datetime.strptime(request.form.get("attendance_date", ""), "%Y-%m-%d").date()
        except (TypeError, ValueError):
            attendance_date = None

        if not student or not attendance_date or status not in ATTENDANCE_STATUSES:
            flash("Enter a valid student, date, and attendance status.", "error")
        else:
            record = StudentAttendance.query.filter_by(
                student_id=student.id, attendance_date=attendance_date
            ).first()
            if record:
                record.status = status
                record.notes = notes or None
                record.recorded_by = current_user().id
            else:
                db.session.add(StudentAttendance(
                    student_id=student.id,
                    attendance_date=attendance_date,
                    status=status,
                    notes=notes or None,
                    recorded_by=current_user().id,
                ))
            db.session.commit()
            flash("Student attendance saved.", "success")
        return redirect(url_for("attendance"))

    date_value = request.args.get("date", date.today().isoformat())
    try:
        selected_date = datetime.strptime(date_value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        selected_date = date.today()
        flash("Invalid date; showing today's attendance.", "error")

    students = Student.query.order_by(Student.full_name.asc()).all()
    records = {
        record.student_id: record
        for record in StudentAttendance.query.filter_by(attendance_date=selected_date).all()
    }
    template = """
    <h1>Student Attendance</h1>
    <p class="small">Record each student's status for the selected date. Saving again updates that day's record.</p>
    <form method="GET" class="card attendance-date"><label for="attendance-date">Attendance date</label>
    <input id="attendance-date" type="date" name="date" value="{{ selected_date.isoformat() }}">
    <button class="btn">Show attendance</button></form>
    <div class="card table-wrap"><table><tr><th>Student</th><th>Sport</th><th>Status and notes</th></tr>
    {% for student in students %}{% set record = records.get(student.id) %}
    <tr><td>{{ student.full_name }}</td><td>{{ student.sport }}</td><td>
    <form method="POST" class="attendance-row">
      <input type="hidden" name="student_id" value="{{ student.id }}">
      <input type="hidden" name="attendance_date" value="{{ selected_date.isoformat() }}">
      <select name="status" aria-label="Attendance status for {{ student.full_name }}" required>
        {% for status in statuses %}<option value="{{ status }}" {% if record and record.status == status %}selected{% endif %}>{{ status }}</option>{% endfor %}
      </select>
      <input name="notes" maxlength="250" placeholder="Optional notes" value="{{ record.notes if record and record.notes else '' }}">
      <button class="btn">Save</button>
    </form></td></tr>
    {% else %}<tr><td colspan="3">No students registered.</td></tr>{% endfor %}
    </table></div>
    <a class="btn btn-secondary" href="{{ url_for('attendance_report') }}">View monthly report</a>
    """
    return page("Student Attendance", template, students=students, records=records,
                selected_date=selected_date, statuses=ATTENDANCE_STATUSES)


@app.route("/attendance/report")
@role_required("admin", "parent")
def attendance_report():
    month_value = request.args.get("month", datetime.now(timezone.utc).strftime("%Y-%m"))
    try:
        month_start = datetime.strptime(month_value, "%Y-%m").date().replace(day=1)
        if month_start.strftime("%Y-%m") != month_value:
            raise ValueError("Invalid month")
    except (TypeError, ValueError):
        flash("Choose a valid report month.", "error")
        return redirect(url_for("attendance_report"))

    month_end = date(month_start.year + 1, 1, 1) if month_start.month == 12 else date(
        month_start.year, month_start.month + 1, 1
    )
    user = current_user()
    if user.role == "parent":
        students = Student.query.filter_by(parent_id=user.id).order_by(Student.full_name.asc()).all()
    else:
        students = Student.query.order_by(Student.full_name.asc()).all()

    student_ids = [student.id for student in students]
    records = StudentAttendance.query.filter(
        StudentAttendance.student_id.in_(student_ids),
        StudentAttendance.attendance_date >= month_start,
        StudentAttendance.attendance_date < month_end,
    ).order_by(StudentAttendance.attendance_date.desc()).all() if student_ids else []
    summary = {}
    for student in students:
        summary[student.id] = {status: 0 for status in ATTENDANCE_STATUSES}
    for record in records:
        summary[record.student_id][record.status] += 1

    template = """
    <h1>Monthly Attendance Report</h1>
    <form method="GET" class="card attendance-date"><label for="report-month">Report month</label>
    <input id="report-month" type="month" name="month" value="{{ month_value }}">
    <button class="btn">View report</button></form>
    <div class="card table-wrap"><table><tr><th>Student</th><th>Present</th><th>Absent</th><th>Late</th><th>Records</th></tr>
    {% for student in students %}{% set totals = summary[student.id] %}
    <tr><td>{{ student.full_name }}</td><td>{{ totals['Present'] }}</td><td>{{ totals['Absent'] }}</td>
    <td>{{ totals['Late'] }}</td><td>{{ totals['Present'] + totals['Absent'] + totals['Late'] }}</td></tr>
    {% else %}<tr><td colspan="5">No students found for this account.</td></tr>{% endfor %}
    </table></div>
    <div class="card table-wrap"><h2>Attendance details</h2><table>
    <tr><th>Date</th><th>Student</th><th>Status</th><th>Notes</th></tr>
    {% for record in records %}<tr><td>{{ record.attendance_date.strftime('%d %B %Y') }}</td>
    <td>{{ record.student.full_name }}</td><td>{{ record.status }}</td><td>{{ record.notes or '-' }}</td></tr>
    {% else %}<tr><td colspan="4">No attendance records for this month.</td></tr>{% endfor %}
    </table></div>
    """
    return page("Monthly Attendance Report", template, students=students,
                records=records, summary=summary, month_value=month_value)


# -------------------- BELT EXAMINATIONS --------------------

@app.route("/belt-exams", methods=["GET", "POST"])
@role_required("admin")
def belt_exams():
    if request.method == "POST":
        if request.content_length and request.content_length > MAX_CERTIFICATE_SIZE + 65536:
            flash("Certificate files must be 10 MB or smaller.", "error")
            return redirect(url_for("belt_exams"))

        action = request.form.get("action")
        if action == "upload_certificate":
            exam = db.session.get(BeltExam, request.form.get("exam_id", type=int))
            if not exam or exam.result != "Pass":
                flash("Certificates can only be uploaded for passed examinations.", "error")
                return redirect(url_for("belt_exams"))
            try:
                certificate_upload = read_belt_certificate_upload(request.files.get("certificate"))
            except ValueError as error:
                flash(str(error), "error")
                return redirect(url_for("belt_exams"))

            if save_belt_certificate(exam, *certificate_upload):
                flash("Certificate uploaded successfully.", "success")
            else:
                flash("The certificate could not be saved. Please try again.", "error")
        elif action == "schedule":
            student = db.session.get(Student, request.form.get("student_id", type=int))
            target_belt = request.form.get("target_belt", "")
            try:
                exam_date = datetime.strptime(request.form.get("exam_date", ""), "%Y-%m-%d").date()
            except (TypeError, ValueError):
                exam_date = None

            next_belt_index = BELTS.index(student.belt) + 1 if student and student.belt in BELTS else -1
            if not student or not exam_date or next_belt_index < 0 or next_belt_index >= len(BELTS):
                flash("Select a valid student and examination date.", "error")
            elif target_belt != BELTS[next_belt_index]:
                flash("A student can only be scheduled for the next belt level.", "error")
            elif BeltExam.query.filter_by(student_id=student.id, result="Scheduled").first():
                flash("This student already has an examination scheduled.", "error")
            else:
                db.session.add(BeltExam(student_id=student.id, exam_date=exam_date, target_belt=target_belt))
                db.session.commit()
                flash("Belt examination scheduled.", "success")
        elif action == "grade":
            exam = db.session.get(BeltExam, request.form.get("exam_id", type=int))
            marks = request.form.get("marks", type=float)
            result = request.form.get("result")
            if not exam or exam.result != "Scheduled" or marks is None or not 0 <= marks <= 100:
                flash("Enter valid marks for a scheduled examination.", "error")
            elif result not in ["Pass", "Fail"]:
                flash("Choose Pass or Fail for the examination result.", "error")
            else:
                exam.marks = marks
                exam.result = result
                if result == "Pass":
                    exam.student.belt = exam.target_belt
                    exam.certificate_number = "UKA-" + uuid.uuid4().hex[:12].upper()
                db.session.commit()
                flash("Examination result saved.", "success")
        else:
            flash("Choose a valid examination action.", "error")
        return redirect(url_for("belt_exams"))

    exams = BeltExam.query.order_by(BeltExam.exam_date.desc(), BeltExam.id.desc()).all()
    students = Student.query.order_by(Student.full_name.asc()).all()
    template = """
    <h1>Belt Examinations</h1>
    <section class="card"><h2>Schedule an examination</h2>
    <p class="small">Students may be scheduled for the next belt level after their current rank.</p>
    <form method="POST" class="feature-form">
      <input type="hidden" name="action" value="schedule">
      <div><label for="exam-student">Student</label><select id="exam-student" name="student_id" required>
        <option value="">Select student</option>{% for student in students %}<option value="{{ student.id }}">{{ student.full_name }} — {{ student.belt }}</option>{% endfor %}
      </select></div>
      <div><label for="exam-target">Target belt</label><select id="exam-target" name="target_belt" required>
        {% for belt in belts %}<option value="{{ belt }}">{{ belt }}</option>{% endfor %}
      </select></div>
      <div><label for="exam-date">Examination date</label><input id="exam-date" type="date" name="exam_date" required></div>
      <button class="btn">Schedule examination</button>
    </form></section>
    <div class="card table-wrap" id="certificate-section"><table><tr><th>Student</th><th>Date</th><th>Target belt</th><th>Marks / result</th><th>Certificate</th></tr>
    {% for exam in exams %}<tr><td>{{ exam.student.full_name }}</td><td>{{ exam.exam_date.strftime('%d-%m-%Y') }}</td>
    <td>{{ exam.target_belt }}</td><td>
    {% if exam.result == 'Scheduled' %}<form method="POST" class="inline-form">
      <input type="hidden" name="action" value="grade"><input type="hidden" name="exam_id" value="{{ exam.id }}">
      <input type="number" name="marks" min="0" max="100" step="0.5" placeholder="Marks (0–100)" required>
      <select name="result" aria-label="Examination result"><option value="Pass">Pass</option><option value="Fail">Fail</option></select>
      <button class="btn">Save result</button>
    </form>{% else %}{{ exam.marks }} / 100 — {{ exam.result }}{% endif %}</td>
    <td>{% if exam.result == 'Pass' %}
      {% if exam.certificate_number %}<a href="{{ url_for('belt_certificate', exam_id=exam.id) }}">Print generated certificate</a><br>
      <a href="{{ url_for('download_generated_certificate_pdf', exam_id=exam.id) }}">Download generated PDF</a><br>{% endif %}
      {% if exam.uploaded_certificate %}<a href="{{ url_for('download_belt_certificate', exam_id=exam.id) }}">Download {{ exam.uploaded_certificate.original_filename }}</a><br>{% endif %}
      <form method="POST" enctype="multipart/form-data">
        <input type="hidden" name="action" value="upload_certificate"><input type="hidden" name="exam_id" value="{{ exam.id }}">
        <label for="certificate-file-{{ exam.id }}">Upload or replace certificate (PDF, PNG or JPG)</label>
        <input id="certificate-file-{{ exam.id }}" type="file" name="certificate" accept=".pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg" required>
        <button class="btn">Upload certificate</button>
      </form>
    {% else %}—{% endif %}</td></tr>
    {% else %}<tr><td colspan="5">No examinations scheduled.</td></tr>{% endfor %}</table></div>
    """
    return page("Belt Examinations", template, exams=exams, students=students, belts=BELTS)


def certificate_redirect_url(user, student_account):
    if student_account:
        return url_for("student_portal")
    if user and user.role == "admin":
        return url_for("belt_exams")
    if user and user.role == "parent":
        return url_for("parent_dashboard")
    return url_for("dashboard")


def can_access_student_certificate(user, student_account, exam):
    if user and user.role == "admin":
        return True
    if user and user.role == "parent":
        return exam.student.parent_id == user.id
    return bool(student_account and student_account.student_id == exam.student_id)


@app.route("/belt-exams/<int:exam_id>/certificate")
def belt_certificate(exam_id):
    user = current_user()
    student_account = current_student_account()
    if not user and not student_account:
        flash("Please sign in to view this certificate.", "error")
        return redirect(url_for("login"))
    exam = db.session.get(BeltExam, exam_id)
    if not exam or exam.result != "Pass" or not exam.certificate_number:
        flash("A certificate is available only for a passed examination.", "error")
        return redirect(certificate_redirect_url(user, student_account))
    if not can_access_student_certificate(user, student_account, exam):
        flash("You are not allowed to view this certificate.", "error")
        return redirect(certificate_redirect_url(user, student_account))
    language = session.get("language", "en")
    if language not in LANGUAGES:
        language = "en"
    certificate_translations = TRANSLATIONS.get(language, {})
    return render_template_string("""
    <!doctype html><html lang="{{ language }}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ certificate_translations.get('Belt Promotion Certificate', 'Belt Promotion Certificate') }} | Unity Karate Academy</title>
    <style>
    *{box-sizing:border-box}body{margin:0;padding:24px;background:#eef2f4;color:#172b4d;font-family:Georgia,"Times New Roman",serif}
    .certificate{position:relative;max-width:1000px;min-height:680px;margin:20px auto;padding:72px 64px;border:12px double #087f6c;background:#fff;text-align:center;box-shadow:0 20px 60px rgba(17,24,39,.15)}
    .academy{font:900 15px Arial,sans-serif;letter-spacing:4px;color:#087f6c}.seal{width:72px;height:72px;margin:32px auto 18px;border:2px solid #087f6c;border-radius:50%;display:grid;place-items:center;color:#087f6c;font:800 28px Arial,sans-serif}
    h1{margin:20px 0;font-size:42px;color:#172b4d}p{font-size:19px;line-height:1.7}.student{margin:28px 0;font-size:36px;font-weight:bold;color:#087f6c}
    .belt{font-weight:bold;font-size:24px}.certificate-no{position:absolute;left:0;right:0;bottom:40px;font:12px Arial,sans-serif;color:#667085}
    .certificate-actions{display:flex;justify-content:center;gap:12px;margin:0 auto 24px}.print-button,.download-button{display:inline-flex;align-items:center;justify-content:center;padding:12px 20px;border:0;border-radius:8px;background:#087f6c;color:white;font:700 14px Arial,sans-serif;text-decoration:none;cursor:pointer}
    .download-button{background:#172b4d}
    @media print{body{padding:0;background:#fff}.certificate{margin:0;max-width:none;min-height:100vh;box-shadow:none}.certificate-actions{display:none}}
    @media(max-width:600px){body{padding:10px}.certificate{min-height:620px;padding:45px 20px;border-width:8px}h1{font-size:32px}.student{font-size:28px}p{font-size:16px}.certificate-actions{flex-direction:column;align-items:center}}
    </style></head><body>
    <div class="certificate-actions"><button class="print-button" onclick="window.print()">{{ certificate_translations.get('Print certificate', 'Print certificate') }}</button>
    <a class="download-button" href="{{ url_for('download_generated_certificate_pdf', exam_id=exam.id) }}">Download PDF</a></div>
    <main class="certificate"><div class="academy">UNITY KARATE ACADEMY</div><div class="seal">道</div>
    <h1>{{ certificate_translations.get('Certificate of Promotion', 'Certificate of Promotion') }}</h1>
    <p>{{ certificate_translations.get('This certificate is proudly presented to', 'This certificate is proudly presented to') }}</p>
    <div class="student">{{ exam.student.full_name }}</div>
    <p>{{ certificate_translations.get('for successfully completing the examination and achieving', 'for successfully completing the examination and achieving') }}</p>
    <div class="belt">{{ certificate_translations.get(exam.target_belt, exam.target_belt) }}</div>
    <p>{{ certificate_translations.get('Examination date:', 'Examination date:') }} {{ exam.exam_date.strftime('%d-%m-%Y') }}</p>
    <div class="certificate-no">{{ certificate_translations.get('Certificate No.', 'Certificate No.') }} {{ exam.certificate_number }} · {{ certificate_translations.get('Developed by', 'Developed by') }} Cyusa Rwema Kevin</div>
    </main></body></html>
    """, exam=exam, language=language, certificate_translations=certificate_translations)


def build_certificate_pdf(exam, translations=None):
    translations = translations or {}

    def pdf_literal(text):
        output = bytearray(b"(")
        for value in text.encode("cp1252", errors="replace"):
            if value in (40, 41, 92):
                output.extend(b"\\" + bytes([value]))
            elif value < 32 or value > 126:
                output.extend(("\\%03o" % value).encode("ascii"))
            else:
                output.append(value)
        output.append(41)
        return bytes(output)

    commands = [
        b"1 1 1 rg 0 0 842 595 re f",
        b"0.03 0.50 0.42 RG 8 w 28 28 786 539 re S",
        b"0.84 0.66 0.27 RG 2 w 43 43 756 509 re S",
        b"0.03 0.50 0.42 RG 1.5 w 280 319 m 562 319 l S",
    ]

    def centered_text(text, size, y, font, color):
        encoded = text.encode("cp1252", errors="replace")
        x = max(45, (842 - len(encoded) * size * 0.52) / 2)
        command = "BT /{} {} Tf {} rg 1 0 0 1 {:.2f} {} Tm ".format(font, size, color, x, y)
        commands.append(command.encode("ascii") + pdf_literal(text) + b" Tj ET")

    centered_text("UNITY KARATE ACADEMY", 18, 515, "F2", "0.03 0.50 0.42")
    centered_text(translations.get("Certificate of Promotion", "Certificate of Promotion").upper(),
                  30, 455, "F2", "0.09 0.17 0.30")
    centered_text(translations.get("This certificate is proudly presented to",
                                   "This certificate is proudly presented to"),
                  16, 405, "F1", "0.20 0.24 0.30")
    centered_text(exam.student.full_name, 27, 350, "F2", "0.03 0.50 0.42")
    centered_text(translations.get("for successfully completing the examination and achieving",
                                   "for successfully completing the examination and achieving"),
                  15, 285, "F1", "0.20 0.24 0.30")
    centered_text(translations.get(exam.target_belt, exam.target_belt), 23, 240, "F2", "0.09 0.17 0.30")
    centered_text("{} {}".format(translations.get("Examination date:", "Examination date:"),
                                 exam.exam_date.strftime("%d-%m-%Y")),
                  13, 190, "F1", "0.20 0.24 0.30")
    centered_text("{} {}".format(translations.get("Certificate No.", "Certificate No."),
                                 exam.certificate_number),
                  11, 105, "F1", "0.35 0.39 0.45")
    centered_text("{} Cyusa Rwema Kevin".format(translations.get("Developed by", "Developed by")),
                  10, 78, "F1", "0.35 0.39 0.45")
    content = b"\n".join(commands) + b"\n"

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] "
        b"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        b"<< /Length " + str(len(content)).encode("ascii") + b" >>\nstream\n" + content + b"endstream",
    ]
    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend("{} 0 obj\n".format(index).encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_offset = len(pdf)
    pdf.extend("xref\n0 {}\n".format(len(objects) + 1).encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend("{:010d} 00000 n \n".format(offset).encode("ascii"))
    pdf.extend(
        "trailer\n<< /Size {} /Root 1 0 R >>\nstartxref\n{}\n%%EOF\n".format(
            len(objects) + 1, xref_offset
        ).encode("ascii")
    )
    return bytes(pdf)


@app.route("/belt-exams/<int:exam_id>/certificate.pdf")
def download_generated_certificate_pdf(exam_id):
    user = current_user()
    student_account = current_student_account()
    if not user and not student_account:
        flash("Please sign in to download this certificate.", "error")
        return redirect(url_for("login"))
    exam = db.session.get(BeltExam, exam_id)
    if not exam or exam.result != "Pass" or not exam.certificate_number:
        flash("A certificate is available only for a passed examination.", "error")
        return redirect(certificate_redirect_url(user, student_account))
    if not can_access_student_certificate(user, student_account, exam):
        flash("You are not allowed to view this certificate.", "error")
        return redirect(certificate_redirect_url(user, student_account))

    filename = "Unity-Karate-{}.pdf".format(exam.certificate_number)
    language = session.get("language", "en")
    certificate_translations = TRANSLATIONS.get(language, {})
    response = send_file(
        io.BytesIO(build_certificate_pdf(exam, certificate_translations)),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
        max_age=0,
    )
    response.headers["Cache-Control"] = "private, no-store"
    return response


@app.route("/belt-exams/<int:exam_id>/certificate/download")
def download_belt_certificate(exam_id):
    user = current_user()
    student_account = current_student_account()
    if not user and not student_account:
        flash("Please sign in to download this certificate.", "error")
        return redirect(url_for("login"))
    exam = db.session.get(BeltExam, exam_id)
    if not exam or exam.result != "Pass":
        flash("A certificate is available only for a passed examination.", "error")
        return redirect(certificate_redirect_url(user, student_account))
    if not can_access_student_certificate(user, student_account, exam):
        flash("You are not allowed to view this certificate.", "error")
        return redirect(certificate_redirect_url(user, student_account))

    certificate = exam.uploaded_certificate
    if not certificate:
        flash("No uploaded certificate is available for this examination.", "error")
        return redirect(certificate_redirect_url(user, student_account))

    if os.path.basename(certificate.filename) != certificate.filename:
        app.logger.error("Invalid stored certificate path for exam %s.", exam.id)
        flash("The certificate file is unavailable. Please contact the academy.", "error")
        return redirect(certificate_redirect_url(user, student_account))

    certificate_path = os.path.join(app.instance_path, "uploads", "certificates", certificate.filename)
    if not os.path.isfile(certificate_path):
        app.logger.error("Uploaded certificate file is missing for exam %s.", exam.id)
        flash("The certificate file is unavailable. Please contact the academy.", "error")
        return redirect(certificate_redirect_url(user, student_account))

    download_name = secure_filename(certificate.original_filename) or "belt-certificate"
    extension = os.path.splitext(certificate.filename)[1].lower()
    response = send_file(
        certificate_path,
        mimetype=CERTIFICATE_MIME_TYPES.get(extension, "application/octet-stream"),
        as_attachment=True,
        download_name=download_name,
        max_age=0,
    )
    response.headers["Cache-Control"] = "private, no-store"
    return response


# -------------------- COMPETITIONS AND TOURNAMENTS --------------------

@app.route("/competitions", methods=["GET", "POST"])
def competitions():
    user = current_user()
    if request.method == "POST":
        if not user or user.role != "admin":
            flash("Administrator access required.", "error")
            return redirect(url_for("login"))

        action = request.form.get("action")
        if action == "create":
            name = request.form.get("name", "").strip()
            sport = request.form.get("sport", "").strip()
            location = request.form.get("location", "").strip()
            description = request.form.get("description", "").strip()
            try:
                event_date = datetime.strptime(request.form.get("event_date", ""), "%Y-%m-%d").date()
            except (TypeError, ValueError):
                event_date = None
            if name and sport in SPORTS and location and event_date:
                db.session.add(Tournament(name=name, sport=sport, location=location,
                                          description=description or None, event_date=event_date))
                db.session.commit()
                flash("Competition created.", "success")
            else:
                flash("Enter a competition name, sport, date, and location.", "error")
        elif action == "register":
            tournament = db.session.get(Tournament, request.form.get("tournament_id", type=int))
            student = db.session.get(Student, request.form.get("student_id", type=int))
            division = request.form.get("division", "").strip()
            if not tournament or not student or not division:
                flash("Select a competition and student and enter a division.", "error")
            elif tournament.sport and student.sport != tournament.sport:
                flash("Choose a student enrolled in the competition's sport.", "error")
            elif TournamentEntry.query.filter_by(
                tournament_id=tournament.id, student_id=student.id
            ).first():
                flash("This student is already registered for the competition.", "error")
            else:
                db.session.add(TournamentEntry(tournament_id=tournament.id,
                                               student_id=student.id, division=division))
                db.session.commit()
                flash("Competitor registered.", "success")
        elif action == "result":
            entry = db.session.get(TournamentEntry, request.form.get("entry_id", type=int))
            result = request.form.get("result", "").strip()
            medal = request.form.get("medal", "")
            if not entry or medal not in [""] + MEDALS:
                flash("Choose a valid competitor result and medal.", "error")
            else:
                entry.result = result or None
                entry.medal = medal or None
                db.session.commit()
                flash("Competition result saved.", "success")
        else:
            flash("Choose a valid competition action.", "error")
        return redirect(url_for("competitions"))

    tournaments = Tournament.query.order_by(Tournament.event_date.desc()).all()
    students = Student.query.order_by(Student.full_name.asc()).all()
    entries = TournamentEntry.query.join(Tournament).order_by(
        Tournament.event_date.desc(), TournamentEntry.id.asc()
    ).all()
    template = """
    <h1>Competitions and Tournaments</h1>
    {% if user and user.role == 'admin' %}
    <div class="grid grid-2">
      <section class="card"><h2>Create a competition</h2><form method="POST">
        <input type="hidden" name="action" value="create">
        <label for="competition-name">Competition name</label><input id="competition-name" name="name" maxlength="150" required>
        <label for="competition-sport">Sport</label><select id="competition-sport" name="sport" required>
          <option value="">Select program</option>{% for sport in sports %}<option value="{{ sport }}">{{ sport }}</option>{% endfor %}
        </select>
        <label for="competition-date">Event date</label><input id="competition-date" type="date" name="event_date" required>
        <label for="competition-location">Location</label><input id="competition-location" name="location" maxlength="150" required>
        <label for="competition-description">Description</label><textarea id="competition-description" name="description"></textarea>
        <button class="btn">Create competition</button>
      </form></section>
      <section class="card"><h2>Register a competitor</h2><form method="POST">
        <input type="hidden" name="action" value="register">
        <label for="entry-tournament">Competition</label><select id="entry-tournament" name="tournament_id" required>
          <option value="">Select competition</option>{% for tournament in tournaments %}<option value="{{ tournament.id }}">{{ tournament.name }}{% if tournament.sport %} — {{ tournament.sport }}{% endif %} — {{ tournament.event_date.strftime('%d-%m-%Y') }}</option>{% endfor %}
        </select>
        <label for="entry-student">Student</label><select id="entry-student" name="student_id" required>
          <option value="">Select student</option>{% for student in students %}<option value="{{ student.id }}">{{ student.full_name }} — {{ student.sport }}</option>{% endfor %}
        </select>
        <p class="small">Choose a student enrolled in the selected competition's sport.</p>
        <label for="entry-division">Division / category</label><input id="entry-division" name="division" maxlength="100" required>
        <button class="btn">Register competitor</button>
      </form></section>
    </div>{% endif %}
    {% for tournament in tournaments %}<section class="card">
      <h2>{{ tournament.name }}{% if tournament.sport %} — {{ tournament.sport }}{% endif %}</h2><p>{{ tournament.event_date.strftime('%d %B %Y') }} · {{ tournament.location }}</p>
      {% if tournament.description %}<p>{{ tournament.description }}</p>{% endif %}
      <div class="table-wrap"><table><tr><th>Competitor</th><th>Division</th><th>Result</th><th>Medal</th></tr>
      {% for entry in entries if entry.tournament_id == tournament.id %}<tr>
        <td>{{ entry.student.full_name }}</td><td>{{ entry.division }}</td>
        {% if user and user.role == 'admin' %}<td colspan="2"><form method="POST" class="inline-form">
          <input type="hidden" name="action" value="result"><input type="hidden" name="entry_id" value="{{ entry.id }}">
          <input name="result" maxlength="200" placeholder="Placement or achievement" value="{{ entry.result or '' }}">
          <select name="medal" aria-label="Medal"><option value="">No medal</option>
            {% for medal in medals %}<option value="{{ medal }}" {% if entry.medal == medal %}selected{% endif %}>{{ medal }}</option>{% endfor %}
          </select><button class="btn">Save result</button></form></td>
        {% else %}<td>{{ entry.result or '—' }}</td><td>{{ entry.medal or '—' }}</td>{% endif %}
      </tr>{% else %}<tr><td colspan="4">No competitors registered yet.</td></tr>{% endfor %}
      </table></div>
    </section>{% else %}<div class="card">No competitions scheduled yet.</div>{% endfor %}
    """
    return page("Competitions", template, tournaments=tournaments, students=students,
                entries=entries, medals=MEDALS, sports=SPORTS)


# -------------------- COACH OPERATIONS --------------------

@app.route("/coach-management", methods=["GET", "POST"])
@role_required("admin")
def coach_management():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "assign":
            coach = db.session.get(Coach, request.form.get("coach_id", type=int))
            schedule = db.session.get(Schedule, request.form.get("schedule_id", type=int))
            if not coach or not schedule:
                flash("Select a valid coach and class schedule.", "error")
            elif CoachAssignment.query.filter_by(coach_id=coach.id, schedule_id=schedule.id).first():
                flash("This coach is already assigned to that class.", "error")
            else:
                db.session.add(CoachAssignment(coach_id=coach.id, schedule_id=schedule.id))
                db.session.commit()
                flash("Coach assigned to class.", "success")
        elif action == "attendance":
            assignment = db.session.get(CoachAssignment, request.form.get("assignment_id", type=int))
            status = request.form.get("status")
            notes = request.form.get("notes", "").strip()
            try:
                attendance_date = datetime.strptime(request.form.get("attendance_date", ""), "%Y-%m-%d").date()
            except (TypeError, ValueError):
                attendance_date = None
            if not assignment or not attendance_date or status not in ATTENDANCE_STATUSES:
                flash("Enter valid coach attendance details.", "error")
            else:
                record = CoachAttendance.query.filter_by(
                    coach_id=assignment.coach_id,
                    schedule_id=assignment.schedule_id,
                    attendance_date=attendance_date,
                ).first()
                if record:
                    record.status = status
                    record.notes = notes or None
                else:
                    db.session.add(CoachAttendance(
                        coach_id=assignment.coach_id, schedule_id=assignment.schedule_id,
                        attendance_date=attendance_date, status=status, notes=notes or None,
                    ))
                db.session.commit()
                flash("Coach attendance saved.", "success")
        elif action == "salary":
            coach = db.session.get(Coach, request.form.get("coach_id", type=int))
            period = request.form.get("salary_period", "").strip()
            amount = request.form.get("amount", type=float)
            status = request.form.get("status")
            if (not coach or not period or len(period) > 50 or amount is None
                    or not math.isfinite(amount) or amount <= 0 or status not in ["Paid", "Unpaid"]):
                flash("Enter valid manual salary details.", "error")
            else:
                db.session.add(CoachSalary(coach_id=coach.id, salary_period=period,
                                           amount=amount, status=status))
                db.session.commit()
                flash("Salary record saved. No payment was made.", "success")
        elif action == "evaluation":
            coach = db.session.get(Coach, request.form.get("coach_id", type=int))
            score = request.form.get("score", type=int)
            notes = request.form.get("notes", "").strip()
            try:
                evaluation_date = datetime.strptime(request.form.get("evaluation_date", ""), "%Y-%m-%d").date()
            except (TypeError, ValueError):
                evaluation_date = None
            if not coach or not evaluation_date or score not in [1, 2, 3, 4, 5] or not notes:
                flash("Enter a date, a 1–5 score, and evaluation notes.", "error")
            else:
                db.session.add(CoachEvaluation(coach_id=coach.id, evaluation_date=evaluation_date,
                                               score=score, notes=notes, evaluated_by=current_user().id))
                db.session.commit()
                flash("Coach evaluation saved.", "success")
        else:
            flash("Choose a valid coach management action.", "error")
        return redirect(url_for("coach_management"))

    coaches_list = Coach.query.order_by(Coach.full_name.asc()).all()
    schedules = Schedule.query.order_by(Schedule.day.asc(), Schedule.start_time.asc()).all()
    assignments = CoachAssignment.query.order_by(CoachAssignment.id.desc()).all()
    attendance_records = CoachAttendance.query.order_by(CoachAttendance.attendance_date.desc()).limit(50).all()
    salaries = CoachSalary.query.order_by(CoachSalary.recorded_at.desc()).limit(50).all()
    evaluations = CoachEvaluation.query.order_by(CoachEvaluation.evaluation_date.desc()).limit(50).all()
    template = """
    <h1>Coach Management</h1>
    <div class="grid grid-2">
      <section class="card"><h2>Assign coaches to classes</h2><form method="POST">
        <input type="hidden" name="action" value="assign">
        <label for="assign-coach">Coach</label><select id="assign-coach" name="coach_id" required>
          <option value="">Select coach</option>{% for coach in coaches %}<option value="{{ coach.id }}">{{ coach.full_name }}</option>{% endfor %}
        </select>
        <label for="assign-schedule">Class schedule</label><select id="assign-schedule" name="schedule_id" required>
          <option value="">Select class</option>{% for schedule in schedules %}<option value="{{ schedule.id }}">{{ schedule.sport }} — {{ schedule.day }} {{ schedule.start_time }} at {{ schedule.location }}</option>{% endfor %}
        </select><button class="btn">Assign coach</button>
      </form></section>
      <section class="card"><h2>Record coach attendance</h2><form method="POST">
        <input type="hidden" name="action" value="attendance">
        <label for="coach-assignment">Assigned class</label><select id="coach-assignment" name="assignment_id" required>
          <option value="">Select coach and class</option>{% for assignment in assignments %}
          <option value="{{ assignment.id }}">{{ assignment.coach.full_name }} — {{ assignment.schedule.sport }} / {{ assignment.schedule.day }}</option>{% endfor %}
        </select>
        <label for="coach-attendance-date">Date</label><input id="coach-attendance-date" type="date" name="attendance_date" required>
        <label for="coach-attendance-status">Status</label><select id="coach-attendance-status" name="status">{% for status in statuses %}<option>{{ status }}</option>{% endfor %}</select>
        <label for="coach-attendance-notes">Notes</label><input id="coach-attendance-notes" name="notes" maxlength="250">
        <button class="btn">Save attendance</button>
      </form></section>
      <section class="card"><h2>Record salary (manual record only)</h2><form method="POST">
        <input type="hidden" name="action" value="salary">
        <label for="salary-coach">Coach</label><select id="salary-coach" name="coach_id" required>
          <option value="">Select coach</option>{% for coach in coaches %}<option value="{{ coach.id }}">{{ coach.full_name }}</option>{% endfor %}
        </select>
        <label for="salary-period">Pay period</label><input id="salary-period" name="salary_period" placeholder="e.g. December 2026" maxlength="50" required>
        <label for="salary-amount">Amount (RWF)</label><input id="salary-amount" type="number" name="amount" min="1" step="1" required>
        <label for="salary-status">Record status</label><select id="salary-status" name="status"><option>Unpaid</option><option>Paid</option></select>
        <button class="btn">Save salary record</button>
      </form></section>
      <section class="card"><h2>Evaluate coach performance</h2><form method="POST">
        <input type="hidden" name="action" value="evaluation">
        <label for="evaluation-coach">Coach</label><select id="evaluation-coach" name="coach_id" required>
          <option value="">Select coach</option>{% for coach in coaches %}<option value="{{ coach.id }}">{{ coach.full_name }}</option>{% endfor %}
        </select>
        <label for="evaluation-date">Evaluation date</label><input id="evaluation-date" type="date" name="evaluation_date" required>
        <label for="evaluation-score">Performance score (1–5)</label><select id="evaluation-score" name="score">{% for score in range(1,6) %}<option value="{{ score }}">{{ score }}</option>{% endfor %}</select>
        <label for="evaluation-notes">Evaluation notes</label><textarea id="evaluation-notes" name="notes" required></textarea>
        <button class="btn">Save evaluation</button>
      </form></section>
    </div>
    <div class="card table-wrap"><h2>Class assignments</h2><table><tr><th>Coach</th><th>Class</th><th>Day</th><th>Time</th><th>Location</th></tr>
    {% for assignment in assignments %}<tr><td>{{ assignment.coach.full_name }}</td><td>{{ assignment.schedule.sport }}</td>
    <td>{{ assignment.schedule.day }}</td><td>{{ assignment.schedule.start_time }}–{{ assignment.schedule.end_time }}</td><td>{{ assignment.schedule.location }}</td></tr>
    {% else %}<tr><td colspan="5">No coach assignments yet.</td></tr>{% endfor %}</table></div>
    <div class="card table-wrap"><h2>Recent coach attendance</h2><table><tr><th>Coach</th><th>Class</th><th>Date</th><th>Status</th><th>Notes</th></tr>
    {% for record in attendance_records %}<tr><td>{{ record.coach.full_name }}</td><td>{{ record.schedule.sport }}</td>
    <td>{{ record.attendance_date.strftime('%d-%m-%Y') }}</td><td>{{ record.status }}</td><td>{{ record.notes or '-' }}</td></tr>
    {% else %}<tr><td colspan="5">No coach attendance records.</td></tr>{% endfor %}</table></div>
    <div class="card table-wrap"><h2>Salary records</h2><table><tr><th>Coach</th><th>Period</th><th>Amount</th><th>Status</th></tr>
    {% for salary in salaries %}<tr><td>{{ salary.coach.full_name }}</td><td>{{ salary.salary_period }}</td><td>{{ '%.2f'|format(salary.amount) }} RWF</td><td>{{ salary.status }}</td></tr>
    {% else %}<tr><td colspan="4">No salary records.</td></tr>{% endfor %}</table></div>
    <div class="card table-wrap"><h2>Performance evaluations</h2><table><tr><th>Coach</th><th>Date</th><th>Score</th><th>Notes</th></tr>
    {% for evaluation in evaluations %}<tr><td>{{ evaluation.coach.full_name }}</td><td>{{ evaluation.evaluation_date.strftime('%d-%m-%Y') }}</td><td>{{ evaluation.score }}/5</td><td>{{ evaluation.notes }}</td></tr>
    {% else %}<tr><td colspan="4">No evaluations recorded.</td></tr>{% endfor %}</table></div>
    """
    return page("Coach Management", template, coaches=coaches_list, schedules=schedules,
                assignments=assignments, attendance_records=attendance_records,
                salaries=salaries, evaluations=evaluations, statuses=ATTENDANCE_STATUSES)


# -------------------- EQUIPMENT INVENTORY --------------------

@app.route("/equipment", methods=["GET", "POST"])
@role_required("admin")
def equipment():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "create_item":
            name = request.form.get("name", "").strip()
            category = request.form.get("category", "")
            quantity = request.form.get("quantity", type=int)
            unit_price = request.form.get("unit_price", type=float)
            if (not name or len(name) > 120 or category not in EQUIPMENT_CATEGORIES
                    or quantity is None or quantity < 0 or unit_price is None
                    or not math.isfinite(unit_price) or unit_price < 0):
                flash("Enter valid equipment details and opening stock.", "error")
            elif EquipmentItem.query.filter_by(name=name).first():
                flash("An equipment item with that name already exists.", "error")
            else:
                item = EquipmentItem(name=name, category=category, stock_quantity=quantity,
                                      unit_price=unit_price)
                db.session.add(item)
                db.session.flush()
                if quantity > 0:
                    db.session.add(EquipmentTransaction(
                        item_id=item.id, transaction_type="Restock", quantity=quantity,
                        unit_price=unit_price, notes="Opening stock", recorded_by=current_user().id,
                    ))
                db.session.commit()
                flash("Equipment item added.", "success")
        elif action == "movement":
            item = db.session.get(EquipmentItem, request.form.get("item_id", type=int))
            movement = request.form.get("transaction_type")
            quantity = request.form.get("quantity", type=int)
            unit_price_raw = request.form.get("unit_price", "").strip()
            try:
                unit_price = float(unit_price_raw) if unit_price_raw else None
            except ValueError:
                flash("Enter a valid unit price.", "error")
                return redirect(url_for("equipment"))
            student_id = request.form.get("student_id", type=int)
            student = db.session.get(Student, student_id) if student_id else None
            recipient = request.form.get("recipient", "").strip()
            notes = request.form.get("notes", "").strip()
            if not item or movement not in ["Restock", "Sale", "Distribution"] or quantity is None or quantity <= 0:
                flash("Enter a valid stock movement and quantity.", "error")
            elif movement in ["Sale", "Distribution"] and quantity > item.stock_quantity:
                flash("The requested quantity exceeds the available stock.", "error")
            elif student_id and not student:
                flash("Select a valid student recipient.", "error")
            else:
                price = item.unit_price if unit_price is None else unit_price
                if not math.isfinite(price) or price < 0 or (movement == "Sale" and price <= 0):
                    flash("Enter a valid unit price for the sale.", "error")
                else:
                    item.stock_quantity += quantity if movement == "Restock" else -quantity
                    db.session.add(EquipmentTransaction(
                        item_id=item.id, transaction_type=movement, quantity=quantity,
                        unit_price=price, student_id=student.id if student else None,
                        recipient=recipient or None, notes=notes or None,
                        recorded_by=current_user().id,
                    ))
                    db.session.commit()
                    flash("Equipment stock movement recorded.", "success")
        else:
            flash("Choose a valid equipment action.", "error")
        return redirect(url_for("equipment"))

    items = EquipmentItem.query.order_by(EquipmentItem.category.asc(), EquipmentItem.name.asc()).all()
    students = Student.query.order_by(Student.full_name.asc()).all()
    transactions = EquipmentTransaction.query.order_by(
        EquipmentTransaction.created_at.desc()
    ).limit(100).all()
    template = """
    <h1>Equipment and Uniform Inventory</h1>
    <div class="grid grid-2">
      <section class="card"><h2>Add inventory item</h2><form method="POST">
        <input type="hidden" name="action" value="create_item">
        <label for="equipment-name">Item name</label><input id="equipment-name" name="name" maxlength="120" required>
        <label for="equipment-category">Category</label><select id="equipment-category" name="category">{% for category in categories %}<option>{{ category }}</option>{% endfor %}</select>
        <label for="equipment-quantity">Opening stock quantity</label><input id="equipment-quantity" type="number" name="quantity" min="0" step="1" value="0" required>
        <label for="equipment-unit-price">Unit price (RWF)</label><input id="equipment-unit-price" type="number" name="unit_price" min="0" step="1" value="0" required>
        <button class="btn">Add item</button>
      </form></section>
      <section class="card"><h2>Record stock movement</h2><form method="POST">
        <input type="hidden" name="action" value="movement">
        <label for="movement-item">Equipment item</label><select id="movement-item" name="item_id" required>
          <option value="">Select item</option>{% for item in items %}<option value="{{ item.id }}">{{ item.name }} — {{ item.stock_quantity }} in stock</option>{% endfor %}
        </select>
        <label for="movement-type">Movement</label><select id="movement-type" name="transaction_type"><option>Restock</option><option>Sale</option><option>Distribution</option></select>
        <label for="movement-quantity">Quantity</label><input id="movement-quantity" type="number" name="quantity" min="1" step="1" required>
        <label for="movement-price">Unit price for sale (RWF)</label><input id="movement-price" type="number" name="unit_price" min="0" step="1" placeholder="Uses item's price when blank">
        <label for="movement-student">Student recipient (optional)</label><select id="movement-student" name="student_id">
          <option value="">No student selected</option>{% for student in students %}<option value="{{ student.id }}">{{ student.full_name }}</option>{% endfor %}
        </select>
        <label for="movement-recipient">Other recipient (optional)</label><input id="movement-recipient" name="recipient" maxlength="150">
        <label for="movement-notes">Notes</label><input id="movement-notes" name="notes" maxlength="250">
        <button class="btn">Record movement</button>
      </form><p class="small">This records stock and sale details only; it does not process a payment.</p></section>
    </div>
    <div class="card table-wrap"><h2>Current stock</h2><table><tr><th>Item</th><th>Category</th><th>Quantity</th><th>Unit price</th></tr>
    {% for item in items %}<tr><td>{{ item.name }}</td><td>{{ item.category }}</td><td>{{ item.stock_quantity }}</td><td>{{ '%.2f'|format(item.unit_price) }} RWF</td></tr>
    {% else %}<tr><td colspan="4">No inventory items.</td></tr>{% endfor %}</table></div>
    <div class="card table-wrap"><h2>Recent stock activity</h2><table><tr><th>Date</th><th>Item</th><th>Movement</th><th>Quantity</th><th>Recipient</th><th>Notes</th></tr>
    {% for transaction in transactions %}<tr><td>{{ transaction.created_at.strftime('%d-%m-%Y') }}</td><td>{{ transaction.item.name }}</td>
    <td>{{ transaction.transaction_type }}</td><td>{{ transaction.quantity }}</td>
    <td>{{ transaction.student.full_name if transaction.student else transaction.recipient or '—' }}</td>
    <td>{{ transaction.notes or '—' }}</td></tr>{% else %}<tr><td colspan="6">No stock movements recorded.</td></tr>{% endfor %}</table></div>
    """
    return page("Equipment Inventory", template, items=items, students=students,
                transactions=transactions, categories=EQUIPMENT_CATEGORIES)


# -------------------- PARENT DASHBOARD --------------------

@app.route("/parent")
@role_required("parent")
def parent_dashboard():
    user = current_user()
    students = Student.query.filter_by(parent_id=user.id).all()
    student_ids = [student.id for student in students]
    exams = BeltExam.query.filter(BeltExam.student_id.in_(student_ids)).order_by(
        BeltExam.exam_date.desc()
    ).all() if student_ids else []
    template = """
    <h1>Parent Dashboard</h1><div class="card"><h2>Welcome, {{ user.full_name }}</h2>
    <p>Email: {{ user.email }}</p><p>Telephone: {{ user.telephone }}</p></div>
    <div class="card"><h2>Attendance</h2><p>Review your children's monthly attendance record.</p>
    <a class="btn" href="{{ url_for('attendance_report') }}">View monthly attendance report</a></div>
    <h2>Your Children</h2>{% for s in students %}<div class="card"><h3>{{ s.full_name }}</h3>
    <p>Sport: {{ s.sport }}</p><p>Sex: {{ s.sex }}</p><p>Location: {{ s.location }}</p>
    <p>Academic Level / Age: {{ s.academic_age }}</p><p>Belt: <b>{{ s.belt }}</b></p>
    <p>Registration: {{ s.registration_status }}</p><a class="btn" href="/payments">View Payments</a></div>
    {% else %}<p>No children registered.</p>{% endfor %}
    <div class="card table-wrap"><h2>Belt examinations</h2><table>
    <tr><th>Student</th><th>Date</th><th>Target belt</th><th>Result</th><th>Certificate</th></tr>
    {% for exam in exams %}<tr><td>{{ exam.student.full_name }}</td><td>{{ exam.exam_date.strftime('%d-%m-%Y') }}</td>
    <td>{{ exam.target_belt }}</td><td>{{ exam.result }}{% if exam.marks is not none %} ({{ exam.marks }}/100){% endif %}</td>
    <td>{% if exam.certificate_number %}<a href="{{ url_for('belt_certificate', exam_id=exam.id) }}">Print certificate</a><br>
    <a href="{{ url_for('download_generated_certificate_pdf', exam_id=exam.id) }}">Download generated PDF</a>{% endif %}
    {% if exam.uploaded_certificate %}<br><a href="{{ url_for('download_belt_certificate', exam_id=exam.id) }}">Download uploaded certificate</a>{% endif %}
    {% if not exam.certificate_number and not exam.uploaded_certificate %}—{% endif %}</td></tr>
    {% else %}<tr><td colspan="5">No belt examinations scheduled.</td></tr>{% endfor %}
    </table></div>
    """
    return page("Parent Dashboard", template, user=user, students=students, exams=exams)


# -------------------- ACCOUNTANT DASHBOARD --------------------

@app.route("/accountant")
@role_required("accountant")
def accountant_dashboard():
    payments = Payment.query.order_by(Payment.payment_date.desc()).all()
    total = sum(p.amount for p in payments if p.status == "Paid")
    template = """
    <h1>Accountant Dashboard</h1><div class="card"><h2>Total Recorded Payments</h2>
    <p class="stat">{{ "%.2f"|format(total) }} RWF</p></div><a class="btn" href="/payments">Manage Payments</a>
    <div class="card table-wrap"><h2>Recent Payments</h2><table>
    <tr><th>Student</th><th>Amount</th><th>Method</th><th>Status</th></tr>
    {% for p in payments %}<tr><td>{{ p.student.full_name }}</td><td>{{ p.amount }} RWF</td>
    <td>{{ p.method }}</td><td>{{ p.status }}</td></tr>{% else %}<tr><td colspan="4">No payments yet.</td></tr>{% endfor %}
    </table></div>
    """
    return page("Accountant Dashboard", template, payments=payments, total=total)


# -------------------- ANNOUNCEMENTS --------------------

@app.route("/announcements", methods=["GET", "POST"])
def announcements():
    if request.method == "POST":
        user = current_user()
        if not user or user.role != "admin":
            flash("Only administrators can publish announcements.", "error")
            return redirect(url_for("login"))
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        if title and content:
            db.session.add(Announcement(title=title, content=content))
            db.session.commit()
            flash("Announcement published.", "success")
        return redirect(url_for("announcements"))

    items = Announcement.query.order_by(Announcement.created_at.desc()).all()
    template = """
    <h1>Club Announcements</h1>{% if user and user.role == 'admin' %}
    <div class="card"><h2>Publish Announcement</h2><form method="POST">
    <label>Title</label><input name="title" required><label>Announcement</label>
    <textarea name="content" required></textarea><button class="btn">PUBLISH</button></form></div>{% endif %}
    {% for a in items %}<div class="card"><h2>{{ a.title }}</h2><p>{{ a.content }}</p>
    <p class="small">{{ a.created_at.strftime('%d-%m-%Y') }}</p></div>{% else %}<p>No announcements published.</p>{% endfor %}
    """
    return page("Announcements", template, items=items)


# -------------------- DAILY SCHEDULE --------------------

@app.route("/schedule", methods=["GET", "POST"])
def schedule():
    if request.method == "POST":
        user = current_user()
        if not user or user.role != "admin":
            flash("Administrator access required.", "error")
            return redirect(url_for("login"))
        item = Schedule(sport=request.form.get("sport"), day=request.form.get("day"),
                        start_time=request.form.get("start_time"), end_time=request.form.get("end_time"),
                        location=request.form.get("location", "").strip())
        if all([item.sport, item.day, item.start_time, item.end_time, item.location]):
            db.session.add(item)
            db.session.commit()
            flash("Training schedule added.", "success")
        return redirect(url_for("schedule"))

    items = Schedule.query.all()
    template = """
    <h1>Training Day Schedule</h1>{% if user and user.role == 'admin' %}
    <div class="card"><h2>Add Schedule</h2><form method="POST"><label>Sport</label>
    <select name="sport">{% for s in sports %}<option>{{ s }}</option>{% endfor %}</select>
    <label>Day</label><select name="day">{% for d in days %}<option>{{ d }}</option>{% endfor %}</select>
    <label>Starting Time</label><input type="time" name="start_time" required>
    <label>Ending Time</label><input type="time" name="end_time" required>
    <label>Location</label><input name="location" required><button class="btn">ADD SCHEDULE</button></form></div>{% endif %}
    <div class="card table-wrap"><table><tr><th>Sport</th><th>Day</th><th>Start</th><th>End</th><th>Location</th></tr>
    {% for s in items %}<tr><td>{{ s.sport }}</td><td>{{ s.day }}</td><td>{{ s.start_time }}</td>
    <td>{{ s.end_time }}</td><td>{{ s.location }}</td></tr>{% else %}<tr><td colspan="5">No schedules yet.</td></tr>{% endfor %}
    </table></div>
    """
    return page("Schedule", template, items=items, sports=SPORTS,
                days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])


# -------------------- PAYMENTS --------------------

@app.route("/payments", methods=["GET", "POST"])
@login_required
def payments():
    user = current_user()
    if request.method == "POST":
        if user.role not in ["admin", "accountant"]:
            flash("Only the accountant or administrator can record payments.", "error")
            return redirect(url_for("payments"))
        student_id = request.form.get("student_id", type=int)
        amount = request.form.get("amount", type=float)
        method = request.form.get("method")
        reference = request.form.get("reference", "").strip()
        student = db.session.get(Student, student_id) if student_id else None
        if student and amount and amount > 0 and method in ["Cash", "Mobile Money", "Bank Transfer"]:
            db.session.add(Payment(student_id=student.id, amount=amount, method=method,
                                   reference=reference, status="Paid"))
            db.session.commit()
            flash("Payment successfully recorded.", "success")
        else:
            flash("Please enter valid payment information.", "error")
        return redirect(url_for("payments"))

    if user.role == "parent":
        child_ids = [s.id for s in Student.query.filter_by(parent_id=user.id).all()]
        records = Payment.query.filter(Payment.student_id.in_(child_ids)).all() if child_ids else []
        students = []
    else:
        records = Payment.query.order_by(Payment.payment_date.desc()).all()
        students = Student.query.all()

    template = """
    <h1>Payment Management</h1>{% if user.role in ['admin','accountant'] %}
    <div class="card"><h2>Record Student Payment</h2><form method="POST"><label>Select Student</label>
    <select name="student_id" required><option value="">Select student</option>
    {% for s in students %}<option value="{{ s.id }}">{{ s.full_name }} - {{ s.sport }}</option>{% endfor %}</select>
    <label>Amount (RWF)</label><input type="number" name="amount" min="1" step="1" required>
    <label>Payment Method</label><select name="method"><option>Cash</option><option>Mobile Money</option><option>Bank Transfer</option></select>
    <label>Payment Reference</label><input name="reference"><button class="btn">RECORD PAYMENT</button></form></div>{% endif %}
    <div class="card table-wrap"><h2>Payment History</h2><table>
    <tr><th>Student</th><th>Amount</th><th>Method</th><th>Reference</th><th>Status</th><th>Date</th></tr>
    {% for p in records %}<tr><td>{{ p.student.full_name }}</td><td>{{ p.amount }} RWF</td><td>{{ p.method }}</td>
    <td>{{ p.reference or '-' }}</td><td>{{ p.status }}</td><td>{{ p.payment_date.strftime('%d-%m-%Y') }}</td></tr>
    {% else %}<tr><td colspan="6">No payments recorded.</td></tr>{% endfor %}</table></div>
    """
    return page("Payments", template, user=user, records=records, students=students)


# -------------------- ENTERTAINMENT / ACTIVITIES --------------------

@app.route("/activities", methods=["GET", "POST"])
def activities():
    if request.method == "POST":
        user = current_user()
        if not user or user.role != "admin":
            flash("Administrator access required.", "error")
            return redirect(url_for("login"))
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        date = request.form.get("date", "").strip()
        if title and description and date:
            db.session.add(Activity(title=title, description=description, activity_date=date))
            db.session.commit()
            flash("Activity added successfully.", "success")
        return redirect(url_for("activities"))

    items = Activity.query.order_by(Activity.id.desc()).all()
    template = """
    <h1>Club Entertainment and Activities</h1>{% if user and user.role == 'admin' %}
    <div class="card"><h2>Add Activity</h2><form method="POST"><label>Activity Title</label><input name="title" required>
    <label>Description</label><textarea name="description" required></textarea><label>Activity Date</label>
    <input type="date" name="date" required><button class="btn">ADD ACTIVITY</button></form></div>{% endif %}
    {% for a in items %}<div class="card"><h2>{{ a.title }}</h2><p>{{ a.description }}</p><p>Date: {{ a.activity_date }}</p></div>
    {% else %}<p>No activities available.</p>{% endfor %}
    """
    return page("Activities", template, items=items)


def read_learning_upload(upload):
    if not upload or not upload.filename:
        raise ValueError("Choose a learning file to upload.")

    extension = os.path.splitext(upload.filename.lower())[1]
    if extension not in LEARNING_RESOURCE_EXTENSIONS:
        raise ValueError("Use MP4, WebM, MOV, PDF, PNG, JPG or WebP learning files.")

    file_data = upload.stream.read(MAX_LEARNING_UPLOAD_SIZE + 1)
    if len(file_data) > MAX_LEARNING_UPLOAD_SIZE:
        raise ValueError("Learning uploads must be 50 MB or smaller.")

    if extension in {".png", ".jpg", ".jpeg", ".webp"}:
        valid_file = valid_image_upload(extension, file_data)
    elif extension == ".pdf":
        valid_file = file_data.startswith(b"%PDF-")
    elif extension == ".webm":
        valid_file = file_data.startswith(b"\x1a\x45\xdf\xa3")
    else:
        valid_file = len(file_data) >= 12 and file_data[4:8] == b"ftyp"
    if not valid_file:
        raise ValueError("The uploaded file does not match its file type.")

    original_filename = secure_filename(upload.filename) or "learning-resource" + extension
    if len(original_filename) > 255:
        base, suffix = os.path.splitext(original_filename)
        original_filename = base[:255 - len(suffix)] + suffix
    return extension, original_filename, file_data


@app.route("/learning", methods=["GET", "POST"])
def learning_center():
    if request.method == "POST":
        user = current_user()
        if not user or user.role != "admin":
            flash("Only administrators can manage learning resources.", "error")
            return redirect(url_for("login"))
        if request.content_length and request.content_length > MAX_LEARNING_UPLOAD_SIZE + 65536:
            flash("Learning uploads must be 50 MB or smaller.", "error")
            return redirect(url_for("learning_center"))

        action = request.form.get("action", "publish")
        if action == "delete":
            resource = db.session.get(LearningResource, request.form.get("resource_id", type=int))
            if not resource:
                flash("Select a valid learning resource.", "error")
            else:
                filename = resource.filename
                db.session.delete(resource)
                db.session.commit()
                if filename and os.path.basename(filename) == filename:
                    resource_path = os.path.join(app.static_folder, "uploads", "learning", filename)
                    try:
                        os.remove(resource_path)
                    except FileNotFoundError:
                        pass
                    except OSError:
                        app.logger.exception("Could not remove deleted learning resource %s.", filename)
                        flash("The resource was removed, but its stored file could not be deleted.", "error")
                        return redirect(url_for("learning_center"))
                flash("Learning resource removed.", "success")
            return redirect(url_for("learning_center"))

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        external_url = request.form.get("external_url", "").strip()
        upload = request.files.get("file")
        if not title or len(title) > 150 or len(description) > 2000:
            flash("Enter a title of 150 characters or fewer and a description of 2,000 characters or fewer.", "error")
            return redirect(url_for("learning_center"))
        if upload and upload.filename and external_url:
            flash("Add a file or a link, not both in the same resource.", "error")
            return redirect(url_for("learning_center"))

        if upload and upload.filename:
            try:
                extension, original_filename, file_data = read_learning_upload(upload)
            except ValueError as error:
                flash(str(error), "error")
                return redirect(url_for("learning_center"))

            upload_directory = os.path.join(app.static_folder, "uploads", "learning")
            filename = uuid.uuid4().hex + extension
            file_path = os.path.join(upload_directory, filename)
            try:
                os.makedirs(upload_directory, exist_ok=True)
                with open(file_path, "wb") as resource_file:
                    resource_file.write(file_data)
            except OSError:
                try:
                    os.remove(file_path)
                except FileNotFoundError:
                    pass
                except OSError:
                    app.logger.exception("Could not remove incomplete learning upload %s.", filename)
                app.logger.exception("Could not store learning resource %s.", title)
                flash("The learning file could not be saved. Please try again.", "error")
                return redirect(url_for("learning_center"))

            resource_type = "Video" if extension in {".mp4", ".webm", ".mov"} else "Material"
            db.session.add(LearningResource(
                title=title,
                description=description or None,
                resource_type=resource_type,
                filename=filename,
                original_filename=original_filename,
            ))
            try:
                db.session.commit()
            except SQLAlchemyError:
                db.session.rollback()
                try:
                    os.remove(file_path)
                except OSError:
                    app.logger.exception("Could not remove failed learning upload %s.", filename)
                app.logger.exception("Could not create learning resource %s.", title)
                flash("The learning resource could not be published. Please try again.", "error")
                return redirect(url_for("learning_center"))
        else:
            try:
                parsed_url = urlsplit(external_url)
                valid_url = parsed_url.scheme in {"http", "https"} and bool(parsed_url.hostname)
            except ValueError:
                valid_url = False
            resource_type = request.form.get("resource_type")
            if not external_url or len(external_url) > 1000 or not valid_url or resource_type not in {"Video", "Material"}:
                flash("Enter a valid HTTP or HTTPS resource link and choose its type.", "error")
                return redirect(url_for("learning_center"))
            db.session.add(LearningResource(
                title=title,
                description=description or None,
                resource_type=resource_type,
                external_url=external_url,
            ))
            db.session.commit()

        flash("Learning resource published.", "success")
        return redirect(url_for("learning_center"))

    resources = LearningResource.query.order_by(LearningResource.created_at.desc()).all()
    template = """
    <h1>Online Learning Center</h1>
    <p class="gallery-intro">Explore training videos, techniques, and learning materials from Unity Karate Academy.</p>
    {% if user and user.role == 'admin' %}<section class="card gallery-upload">
      <h2>Publish a learning resource</h2>
      <p class="small">Uploads are public and limited to 50 MB per file. Add either a file or a direct HTTP/HTTPS link.</p>
      <form method="POST" enctype="multipart/form-data">
        <input type="hidden" name="action" value="publish">
        <label for="learning-title">Title</label><input id="learning-title" name="title" maxlength="150" required>
        <label for="learning-description">Description or technique notes</label>
        <textarea id="learning-description" name="description" maxlength="2000"></textarea>
        <label for="learning-file">Upload video or material (MP4, WebM, MOV, PDF, image)</label>
        <input id="learning-file" type="file" name="file" accept=".mp4,.webm,.mov,.pdf,.png,.jpg,.jpeg,.webp,video/mp4,video/webm,application/pdf,image/png,image/jpeg,image/webp">
        <label for="learning-url">Or add a resource link</label><input id="learning-url" type="url" name="external_url" maxlength="1000" placeholder="https://...">
        <label for="learning-resource-type">Link type</label><select id="learning-resource-type" name="resource_type">
          <option value="Video">Training video</option><option value="Material">Learning material</option>
        </select>
        <button class="btn">Publish resource</button>
      </form>
    </section>{% endif %}
    <div class="grid">{% for resource in resources %}<article class="card learning-resource">
      <span class="coach-sport-tag">{{ resource.resource_type }}</span><h2>{{ resource.title }}</h2>
      {% if resource.description %}<p>{{ resource.description }}</p>{% endif %}
      {% if resource.filename %}
        {% set file_url = url_for('static', filename='uploads/learning/' ~ resource.filename) %}
        {% if resource.resource_type == 'Video' %}
          <video class="learning-video" controls preload="metadata"><source src="{{ file_url }}">Your browser does not support video playback.</video>
        {% elif resource.filename.rsplit('.', 1)[-1].lower() in ['png', 'jpg', 'jpeg', 'webp'] %}
          <a href="{{ file_url }}" target="_blank" rel="noopener"><img class="learning-image" src="{{ file_url }}" alt="{{ resource.title }}" loading="lazy"></a>
        {% else %}
          <a class="btn" href="{{ file_url }}" target="_blank" rel="noopener" download>{{ resource.original_filename or 'Open learning material' }}</a>
        {% endif %}
      {% elif resource.external_url %}
        <a class="btn" href="{{ resource.external_url }}" target="_blank" rel="noopener noreferrer">
          {% if resource.resource_type == 'Video' %}Watch training video{% else %}Open learning material{% endif %}
        </a>
      {% endif %}
      {% if user and user.role == 'admin' %}<form method="POST" class="admin-delete-form">
        <input type="hidden" name="action" value="delete"><input type="hidden" name="resource_id" value="{{ resource.id }}">
        <button class="btn btn-danger">Remove resource</button>
      </form>{% endif %}
    </article>{% else %}<p class="card">No learning resources published yet.</p>{% endfor %}</div>
    """
    return page("Learning Center", template, resources=resources)


@app.route("/events", methods=["GET", "POST"])
def events_calendar():
    if request.method == "POST":
        user = current_user()
        if not user or user.role != "admin":
            flash("Only administrators can manage academy events.", "error")
            return redirect(url_for("login"))

        action = request.form.get("action")
        if action == "delete":
            event = db.session.get(AcademyEvent, request.form.get("event_id", type=int))
            if event:
                db.session.delete(event)
                db.session.commit()
                flash("Event removed from the calendar.", "success")
            else:
                flash("Select a valid academy event.", "error")
            return redirect(url_for("events_calendar", month=request.form.get("return_month", "")))

        if action not in {"create", "update"}:
            flash("Choose a valid event action.", "error")
            return redirect(url_for("events_calendar"))
        event = db.session.get(AcademyEvent, request.form.get("event_id", type=int)) if action == "update" else None
        if action == "update" and not event:
            flash("Select a valid academy event to update.", "error")
            return redirect(url_for("events_calendar"))

        title = request.form.get("title", "").strip()
        event_type = request.form.get("event_type", "")
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        start_time = request.form.get("start_time", "").strip()
        try:
            event_date = datetime.strptime(request.form.get("event_date", ""), "%Y-%m-%d").date()
        except (TypeError, ValueError):
            event_date = None
        if start_time:
            try:
                start_time = datetime.strptime(start_time, "%H:%M").strftime("%H:%M")
            except ValueError:
                start_time = None

        if (not title or len(title) > 150 or event_type not in EVENT_TYPES or not location
                or len(location) > 150 or not description or len(description) > 2000
                or not event_date or (request.form.get("start_time", "").strip() and not start_time)):
            flash("Enter a valid title, event type, date, location, and description.", "error")
            return redirect(url_for("events_calendar"))

        if event:
            event.title = title
            event.event_type = event_type
            event.event_date = event_date
            event.start_time = start_time or None
            event.location = location
            event.description = description
        else:
            db.session.add(AcademyEvent(
                title=title,
                event_type=event_type,
                event_date=event_date,
                start_time=start_time or None,
                location=location,
                description=description,
            ))
        db.session.commit()
        flash("Event updated in the calendar." if event else "Event added to the calendar.", "success")
        return redirect(url_for("events_calendar", month=event_date.strftime("%Y-%m")))

    month_value = request.args.get("month", "")
    try:
        month_start = datetime.strptime(month_value, "%Y-%m").date().replace(day=1)
    except ValueError:
        month_start = date.today().replace(day=1)
        month_value = month_start.strftime("%Y-%m")
    if month_start.month == 12:
        month_end = date(month_start.year + 1, 1, 1)
    else:
        month_end = date(month_start.year, month_start.month + 1, 1)

    events = AcademyEvent.query.filter(
        AcademyEvent.event_date >= month_start,
        AcademyEvent.event_date < month_end,
    ).order_by(AcademyEvent.event_date.asc(), AcademyEvent.start_time.asc(), AcademyEvent.title.asc()).all()
    events_by_day = {}
    for event in events:
        events_by_day.setdefault(event.event_date.day, []).append(event)
    previous_month = (month_start - timedelta(days=1)).strftime("%Y-%m")
    next_start = month_end
    next_month = next_start.strftime("%Y-%m")
    weeks = calendar.monthcalendar(month_start.year, month_start.month)

    template = """
    <h1>Events &amp; Calendar</h1>
    {% if user and user.role == 'admin' %}<section class="card">
      <h2>Add an academy event</h2><form method="POST" class="feature-form">
        <input type="hidden" name="action" value="create">
        <div><label for="event-title">Event title</label><input id="event-title" name="title" maxlength="150" required></div>
        <div><label for="event-type">Event type</label><select id="event-type" name="event_type" required>
          {% for event_type in event_types %}<option value="{{ event_type }}">{{ event_type }}</option>{% endfor %}
        </select></div>
        <div><label for="event-date">Date</label><input id="event-date" type="date" name="event_date" required></div>
        <div><label for="event-time">Start time (optional)</label><input id="event-time" type="time" name="start_time"></div>
        <div><label for="event-location">Location</label><input id="event-location" name="location" maxlength="150" required></div>
        <div class="full-row"><label for="event-description">Description</label><textarea id="event-description" name="description" maxlength="2000" required></textarea></div>
        <button class="btn">Add event</button>
      </form>
    </section>{% endif %}
    <section class="card">
      <div class="calendar-month-nav"><a href="{{ url_for('events_calendar', month=previous_month) }}">← Previous</a>
        <h2>{{ month_label }}</h2><a href="{{ url_for('events_calendar', month=next_month) }}">Next →</a></div>
      <form method="GET" class="attendance-date"><label for="calendar-month">Jump to month</label>
        <input id="calendar-month" type="month" name="month" value="{{ month_value }}"><button class="btn">Go</button>
      </form>
      <div class="calendar-grid" role="grid" aria-label="Events calendar for {{ month_label }}">
        {% for weekday in weekdays %}<div class="calendar-weekday" role="columnheader">{{ weekday }}</div>{% endfor %}
        {% for week in weeks %}{% for day in week %}
          {% if day %}<div class="calendar-cell" role="gridcell"><span class="calendar-day-number">{{ day }}</span>
            {% for event in events_by_day.get(day, []) %}<a class="calendar-event" href="#event-{{ event.id }}">{{ event.title }}</a>{% endfor %}
          </div>{% else %}<div class="calendar-cell empty" role="gridcell"></div>{% endif %}
        {% endfor %}{% endfor %}
      </div>
    </section>
    <h2>Events this month</h2>
    <div class="grid">{% for event in events %}<article class="card" id="event-{{ event.id }}">
      <span class="coach-sport-tag">{{ event.event_type }}</span><h3>{{ event.title }}</h3>
      <p><strong>{{ event.event_date.strftime('%A, %d %B %Y') }}</strong>{% if event.start_time %} · {{ event.start_time }}{% endif %}</p>
      <p>{{ event.location }}</p><p>{{ event.description }}</p>
      {% if user and user.role == 'admin' %}<details class="event-edit"><summary>Edit event</summary>
        <form method="POST" class="feature-form">
          <input type="hidden" name="action" value="update"><input type="hidden" name="event_id" value="{{ event.id }}">
          <div><label for="edit-title-{{ event.id }}">Event title</label><input id="edit-title-{{ event.id }}" name="title" value="{{ event.title }}" maxlength="150" required></div>
          <div><label for="edit-type-{{ event.id }}">Event type</label><select id="edit-type-{{ event.id }}" name="event_type" required>
            {% for event_type in event_types %}<option value="{{ event_type }}" {% if event.event_type == event_type %}selected{% endif %}>{{ event_type }}</option>{% endfor %}
          </select></div>
          <div><label for="edit-date-{{ event.id }}">Date</label><input id="edit-date-{{ event.id }}" type="date" name="event_date" value="{{ event.event_date.isoformat() }}" required></div>
          <div><label for="edit-time-{{ event.id }}">Start time</label><input id="edit-time-{{ event.id }}" type="time" name="start_time" value="{{ event.start_time or '' }}"></div>
          <div><label for="edit-location-{{ event.id }}">Location</label><input id="edit-location-{{ event.id }}" name="location" value="{{ event.location }}" maxlength="150" required></div>
          <div class="full-row"><label for="edit-description-{{ event.id }}">Description</label><textarea id="edit-description-{{ event.id }}" name="description" maxlength="2000" required>{{ event.description }}</textarea></div>
          <button class="btn">Save event</button>
        </form>
      </details><form method="POST" class="admin-delete-form">
        <input type="hidden" name="action" value="delete"><input type="hidden" name="event_id" value="{{ event.id }}">
        <input type="hidden" name="return_month" value="{{ month_value }}"><button class="btn btn-danger">Remove event</button>
      </form>{% endif %}
    </article>{% else %}<p class="card">No events scheduled for this month.</p>{% endfor %}</div>
    """
    return page(
        "Events Calendar", template,
        events=events,
        events_by_day=events_by_day,
        weeks=weeks,
        weekdays=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        event_types=EVENT_TYPES,
        month_start=month_start,
        month_label=month_start.strftime("%B %Y"),
        month_value=month_value,
        previous_month=previous_month,
        next_month=next_month,
    )


# -------------------- COACHES / COACH HISTORY --------------------

@app.route("/coaches", methods=["GET", "POST"])
def coaches():
    if request.method == "POST":
        user = current_user()
        if not user or user.role != "admin":
            flash("Administrator access required.", "error")
            return redirect(url_for("login"))

        if request.content_length and request.content_length > MAX_COACH_PHOTO_SIZE + 65536:
            flash("Coach photo uploads must be 5 MB or smaller.", "error")
            return redirect(url_for("coaches"))

        action = request.form.get("action", "add_coach")
        if action == "upload_photo":
            coach_id = request.form.get("coach_id", type=int)
            coach = Coach.query.filter_by(id=coach_id).first() if coach_id else None
            if not coach:
                flash("Choose a valid coach before uploading a photo.", "error")
                return redirect(url_for("coaches"))
            try:
                photo_upload = read_coach_photo_upload(request.files.get("photo"), required=True)
            except ValueError as error:
                flash(str(error), "error")
                return redirect(url_for("coaches"))
            if save_coach_photo(coach, *photo_upload):
                flash("Coach photo uploaded successfully.", "success")
            else:
                flash("The coach photo could not be saved. Please try again.", "error")
            return redirect(url_for("coaches"))

        name = request.form.get("name", "").strip()
        specialization = request.form.get("specialization", "").strip()
        experience = request.form.get("experience", "").strip()
        biography = request.form.get("biography", "").strip()
        try:
            photo_upload = read_coach_photo_upload(request.files.get("photo"))
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("coaches"))

        if name and specialization and experience and biography:
            coach = Coach(full_name=name, specialization=specialization,
                          experience=experience, biography=biography)
            db.session.add(coach)
            db.session.commit()
            if photo_upload:
                if save_coach_photo(coach, *photo_upload):
                    flash("Coach profile and photo added.", "success")
                else:
                    flash("Coach profile added, but its photo could not be saved.", "error")
            else:
                flash("Coach profile added.", "success")
        return redirect(url_for("coaches"))

    items = Coach.query.order_by(Coach.specialization.asc(), Coach.full_name.asc()).all()
    photos = {photo.coach_id: photo for photo in CoachPhoto.query.all()}
    template = """
    <h1>Our Coaches and Their History</h1>{% if user and user.role == 'admin' %}
    <div class="card"><h2>Add Coach</h2><form method="POST" enctype="multipart/form-data">
    <input type="hidden" name="action" value="add_coach">
    <label>Coach Full Name</label><input name="name" required>
    <label>Specialization</label><input name="specialization" required><label>Experience</label>
    <input name="experience" placeholder="e.g. 10 years" required><label>Biography and History</label>
    <textarea name="biography" required></textarea>
    <label for="new-coach-photo">Coach photo (optional)</label>
    <input id="new-coach-photo" type="file" name="photo" accept=".png,.jpg,.jpeg,.webp,image/png,image/jpeg,image/webp">
    <button class="btn">ADD COACH</button></form></div>
    <div class="card"><h2>Upload or Update a Coach Photo</h2>
    {% if items %}<form method="POST" enctype="multipart/form-data">
    <input type="hidden" name="action" value="upload_photo">
    <label for="coach-photo-select">Coach</label><select id="coach-photo-select" name="coach_id" required>
    <option value="">Choose a coach</option>{% for c in items %}
    <option value="{{ c.id }}">{{ c.full_name }} — {{ c.specialization }}</option>{% endfor %}</select>
    <label for="coach-photo-upload">Photo (PNG, JPG or WebP; up to 5 MB)</label>
    <input id="coach-photo-upload" type="file" name="photo" accept=".png,.jpg,.jpeg,.webp,image/png,image/jpeg,image/webp" required>
    <button class="btn">UPLOAD COACH PHOTO</button></form>
    {% else %}<p>Add a coach profile first, then you can upload their photo.</p>{% endif %}</div>{% endif %}
    {% for group in items|groupby('specialization') %}
    <section class="coach-sport-section"><div class="section-heading"><h2>{{ group.grouper }}</h2></div>
    <div class="grid">{% for c in group.list %}<article class="card coach-card">
    {% set coach_photo = photos.get(c.id) %}
    {% if coach_photo %}<img src="{{ url_for('static', filename='uploads/coaches/' ~ coach_photo.filename) }}"
    alt="Photo of {{ c.full_name }}" loading="lazy">
    {% else %}<div class="coach-photo-placeholder" role="img" aria-label="No coach photo uploaded">
    <span>🥋</span><strong>Photo coming soon</strong></div>{% endif %}
    <div class="coach-card-body"><span class="coach-sport-tag">{{ c.specialization }}</span>
    <h3>{{ c.full_name }}</h3><p><strong>Experience:</strong> {{ c.experience }}</p><p>{{ c.biography }}</p></div></article>
    {% endfor %}</div></section>
    {% else %}<p>No coaches registered.</p>{% endfor %}
    """
    return page("Coaches", template, items=items, photos=photos)


# -------------------- MESSAGES --------------------

@app.route("/messages", methods=["GET", "POST"])
@login_required
def messages():
    user = current_user()
    if request.method == "POST":
        content = request.form.get("content", "").strip()
        if content:
            db.session.add(Message(sender_id=user.id, content=content))
            db.session.commit()
            flash("Message sent.", "success")
        return redirect(url_for("messages"))

    if user.role == "admin":
        records = Message.query.order_by(Message.created_at.desc()).all()
    else:
        records = Message.query.filter_by(sender_id=user.id).order_by(Message.created_at.desc()).all()

    template = """
    <h1>Messages</h1><div class="card"><h2>Send a Message</h2><form method="POST">
    <textarea name="content" placeholder="Write your message..." required></textarea>
    <button class="btn">SEND MESSAGE</button></form></div>
    <div class="card"><h2>Message History</h2>{% for m in records %}
    <div class="notice"><p>{{ m.content }}</p><p class="small">Sender: {{ m.sender.full_name }} |
    {{ m.created_at.strftime('%d-%m-%Y %H:%M') }}</p></div>{% else %}<p>No messages available.</p>{% endfor %}</div>
    """
    return page("Messages", template, records=records)


# -------------------- HELP, HISTORY, BELTS AND LINKS --------------------

@app.route("/help")
def help_page():
    template = """
    <div class="card"><h1>Help and Support</h1>
    <h3>How can I register my child?</h3><p>Open the registration page and complete the parent and child information.</p>
    <h3>How can I view payments?</h3><p>Log in using your parent account and open the payment section.</p>
    <h3>How can I contact the club?</h3><p>Log in and use the messaging system to contact the administrator.</p>
    <h3>How can I know my child's belt level?</h3><p>Open your parent dashboard to see your child's current belt level.</p></div>
    """
    return page("Help", template)


@app.route("/history")
def history():
    template = """
    <div class="card"><h1>Our Club History</h1>
    <p>Our club is committed to developing talented athletes, promoting martial arts and preserving traditional culture.</p>
    <h2>Our Values</h2><ul><li>Discipline</li><li>Respect</li><li>Teamwork</li><li>Hard work</li><li>Excellence</li></ul>
    <p>The administrator can update this page with the club's official history and achievements.</p></div>
    """
    return page("History", template)


@app.route("/belts")
def belts():
    template = """
    <h1>Karate Levels and Belts</h1><div class="grid">
    {% for belt in belts %}<div class="card"><h2>{{ belt }}</h2>
    <p>Students progress through training and examinations according to their skills and instructor evaluation.</p></div>
    {% endfor %}</div>
    """
    return page("Belts", template, belts=BELTS)


@app.route("/gallery", methods=["GET", "POST"])
def gallery():
    if request.method == "POST":
        user = current_user()
        if not user or user.role != "admin":
            flash("Only administrators can upload gallery photos.", "error")
            return redirect(url_for("login"))
        if request.content_length and request.content_length > MAX_GALLERY_UPLOAD_SIZE + 128 * 1024:
            flash("The selected photos exceed the 20 MB upload limit.", "error")
            return redirect(url_for("gallery"))

        sport = request.form.get("sport", "")
        caption = request.form.get("caption", "").strip()
        if sport not in SPORTS:
            flash("Choose a valid sport for these photos.", "error")
            return redirect(url_for("gallery"))
        if len(caption) > 200:
            flash("Photo captions must be 200 characters or fewer.", "error")
            return redirect(url_for("gallery"))

        uploads = [photo for photo in request.files.getlist("photos") if photo and photo.filename]
        if not uploads:
            flash("Select at least one photo to upload.", "error")
            return redirect(url_for("gallery"))
        if len(uploads) > MAX_GALLERY_PHOTOS:
            flash("Upload no more than 10 photos at a time.", "error")
            return redirect(url_for("gallery"))

        validated_uploads = []
        total_size = 0
        for upload in uploads:
            extension = os.path.splitext(upload.filename.lower())[1]
            if extension not in LOGO_EXTENSIONS:
                flash("Photos must be PNG, JPG or WebP images.", "error")
                return redirect(url_for("gallery"))

            image_data = upload.stream.read(MAX_GALLERY_PHOTO_SIZE + 1)
            if len(image_data) > MAX_GALLERY_PHOTO_SIZE:
                flash("Each photo must be 5 MB or smaller.", "error")
                return redirect(url_for("gallery"))
            total_size += len(image_data)
            if total_size > MAX_GALLERY_UPLOAD_SIZE:
                flash("The selected photos exceed the 20 MB upload limit.", "error")
                return redirect(url_for("gallery"))
            if not valid_image_upload(extension, image_data):
                flash("An uploaded file does not match its image format.", "error")
                return redirect(url_for("gallery"))
            validated_uploads.append((extension, image_data))

        upload_directory = os.path.join(app.static_folder, "uploads", "sports")
        os.makedirs(upload_directory, exist_ok=True)
        for extension, image_data in validated_uploads:
            filename = uuid.uuid4().hex + extension
            with open(os.path.join(upload_directory, filename), "wb") as photo_file:
                photo_file.write(image_data)
            db.session.add(GalleryPhoto(sport=sport, filename=filename, caption=caption or None))
        db.session.commit()
        flash("{} photo(s) uploaded for {}.".format(len(validated_uploads), sport), "success")
        return redirect(url_for("gallery"))

    photos = GalleryPhoto.query.order_by(
        GalleryPhoto.sport.asc(), GalleryPhoto.uploaded_at.desc()
    ).all()
    template = """
    <h1 class="page-title">Sports photo gallery</h1>
    <p class="gallery-intro">Explore moments from training, competitions and academy activities, organized by sport.</p>
    {% if user and user.role == 'admin' %}
    <section class="card gallery-upload">
      <h2>Upload sports photos</h2>
      <p class="small">Choose a sport for this group of images. Upload up to 10 PNG, JPG or WebP photos, 5 MB each (20 MB total).</p>
      <form method="POST" enctype="multipart/form-data">
        <div class="gallery-upload-grid">
          <div><label for="gallery-sport">Sport</label><select id="gallery-sport" name="sport" required>
            <option value="">Choose a sport</option>{% for sport in sports %}<option value="{{ sport }}">{{ sport }}</option>{% endfor %}
          </select></div>
          <div><label for="gallery-caption">Caption (optional)</label><input id="gallery-caption" name="caption" maxlength="200" placeholder="Add a note about these photos"></div>
          <div class="wide"><label for="gallery-photos">Select photos</label><input id="gallery-photos" type="file" name="photos" accept=".png,.jpg,.jpeg,.webp,image/png,image/jpeg,image/webp" multiple required></div>
        </div>
        <button class="btn">Upload photos</button>
      </form>
    </section>
    {% endif %}
    {% for sport, sport_photos in photos|groupby('sport') %}
    <section class="gallery-section" aria-label="{{ sport }} photos">
      <h2>{{ sport }}</h2>
      <div class="gallery-grid">
      {% for photo in sport_photos %}
        <figure class="gallery-photo">
          <img src="{{ url_for('static', filename='uploads/sports/' ~ photo.filename) }}"
               alt="{{ photo.caption or sport ~ ' training photo' }}" loading="lazy">
          <figcaption><strong>{{ sport }}</strong>
            {% if photo.caption %}<p class="gallery-caption">{{ photo.caption }}</p>{% endif %}
            <time class="gallery-date" datetime="{{ photo.uploaded_at.isoformat() }}">{{ photo.uploaded_at.strftime('%d %B %Y') }}</time>
          </figcaption>
        </figure>
      {% endfor %}
      </div>
    </section>
    {% else %}
      <div class="gallery-empty"><h2>No sports photos yet</h2><p>Academy photos will appear here after they are uploaded.</p></div>
    {% endfor %}
    """
    return page("Sports Gallery", template, sports=SPORTS, photos=photos)


@app.route("/links")
def links():
    template = """
    <div class="card"><h1>Connect With Our Club</h1>
    <p>Replace these general links with your club's official social media pages.</p>
    <p><a href="https://www.facebook.com/" target="_blank" rel="noopener">Facebook</a></p>
    <p><a href="https://www.instagram.com/" target="_blank" rel="noopener">Instagram</a></p>
    <p><a href="https://www.youtube.com/" target="_blank" rel="noopener">YouTube</a></p></div>
    """
    return page("Links", template)


# -------------------- DATABASE INITIALIZATION --------------------

with app.app_context():
    db.create_all()
    tournament_columns = {column["name"] for column in inspect(db.engine).get_columns("tournament")}
    if "sport" not in tournament_columns:
        with db.engine.begin() as connection:
            connection.execute(text("ALTER TABLE tournament ADD COLUMN sport VARCHAR(50)"))
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@karateclub.com")
    admin_password = os.environ.get("ADMIN_PASSWORD", "ChangeMe123!")
    if not User.query.filter_by(email=admin_email).first():
        admin = User(
            full_name="System Administrator",
            email=admin_email,
            telephone="",
            password=generate_password_hash(admin_password),
            role="admin"
        )
        db.session.add(admin)
        db.session.commit()


# -------------------- RUN THE WEBSITE --------------------

if __name__ == "__main__":
    app.run(debug=True)
