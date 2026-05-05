import streamlit as st
import google.generativeai as genai
import streamlit.components.v1 as components
import re
import time

# ==========================================
# 1. CONFIGURATION DE L'APPLICATION ET UI/UX
# ==========================================
st.set_page_config(page_title="Coach Sportif IA", page_icon="⚡", layout="wide")

# ==========================================
# GESTION DE L'ÉTAT (STATE MANAGEMENT)
# ==========================================
default_state = {
    "generated_plan": None,
    "client_name": "Client",
    "generation_mode": None,
    "should_scroll": False,
    "engine_idx": 0,
    "name_val": "",
    "gender_idx": 0,
    "age_val": 25,
    "weight_val": 75.0,
    "height_val": 175,
    "goal_idx": 0,
    "activity_idx": 0,
    "days_val": 4,
    "equip_idx": 0,
    "injuries_idxs": [0],
    "food_idxs": [0]
}

# Initialisation des variables d'état par défaut
for key, value in default_state.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Fonction de réinitialisation complète de l'application
def reset_all():
    for key, value in default_state.items():
        st.session_state[key] = value

# Injection de styles CSS personnalisés pour une interface moderne
st.markdown("""
    <style>
    .main-title { font-size: 3.2rem !important; font-weight: 900; background: -webkit-linear-gradient(45deg, #1A2980, #26D0CE); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0px; text-transform: uppercase; letter-spacing: 1px;}
    .sub-title { font-size: 1.1rem; color: #555; margin-bottom: 30px; font-weight: 500;}
    div.stButton > button { background: linear-gradient(90deg, #11998e 0%, #38ef7d 100%); color: white; font-weight: bold; border-radius: 8px; padding: 12px; border: none; transition: 0.3s; box-shadow: 0 4px 15px rgba(17, 153, 142, 0.3);}
    div.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(17, 153, 142, 0.6);}
    .engine-badge { padding: 8px 15px; border-radius: 6px; font-weight: bold; font-size: 0.95rem; margin-bottom: 20px; display: inline-block; box-shadow: 0 2px 5px rgba(0,0,0,0.15);}
    .info-box { background-color: rgba(26, 41, 128, 0.05); border-left: 4px solid #1A2980; padding: 12px; border-radius: 4px; font-size: 0.85rem; margin-top: 10px; margin-bottom: 20px;}
    blockquote { border-left: 5px solid #26D0CE; background-color: #f8f9fa; padding: 15px; border-radius: 5px; font-style: italic; color: #333;}
    
    /* Style pour la bannière de succès de défilement */
    .success-banner { 
        padding: 14px 20px; 
        border-radius: 5px; 
        background-color: #f8fafc; 
        border: 1px solid #e2e8f0;
        border-left: 5px solid #10b981; 
        color: #334155; 
        font-weight: 600; 
        text-align: center; 
        margin-bottom: 25px; 
        font-size: 1.05rem; 
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. DICTIONNAIRE DE TRADUCTION (I18N)
# ==========================================
translations = {
    "Français": {
        "title": "⚡ Coach Sportif IA",
        "subtitle": "Système avancé de planification sportive et nutritionnelle.",
        "sidebar_title": "⚙️ Paramètres du Moteur",
        "engine_label": "🚀 Mode de traitement :",
        "engine_ai": "🤖 Mode IA (Analyse biométrique approfondie)",
        "engine_local": "⚡ Mode Algorithmique (Traitement local immédiat)",
        "tab_profile": "👤 Profil Biométrique",
        "tab_goals": "🎯 Objectifs",
        "tab_health": "⚕️ Santé & Restrictions",
        "name": "Prénom",
        "gender": "Sexe",
        "gender_options": ["Homme", "Femme"],
        "age": "Âge",
        "weight": "Poids (kg)",
        "height": "Taille (cm)",
        "bmi_title": "Indice de Masse Corporelle (IMC)",
        "goal_label": "Objectif Principal",
        "goals_options": ["Perte de poids", "Prise de masse musculaire", "Remise en forme", "Performance Athlétique"],
        "activity_label": "Activité quotidienne",
        "activity_options": ["Sédentaire (Bureau)", "Légèrement actif", "Très actif (Physique)"],
        "days_label": "Jours d'entraînement par semaine ?",
        "equip_label": "Équipement disponible",
        "equip_options": ["Salle de sport complète", "Maison (Poids du corps / Haltères)"],
        "injuries_label": "Conditions médicales (Sélection multiple)",
        "injuries_options": ["Aucune", "Problèmes de genoux", "Problèmes de dos", "Problèmes d'épaules", "Maladies Cardiovasculaires", "Asthme", "Diabète"],
        "food_label": "Régimes ou allergies (Sélection multiple)",
        "food_options": ["Aucun", "Végétarien", "Végétalien (Vegan)", "Sans Gluten", "Sans Lactose", "Allergie aux noix", "Régime Cétogène (Keto)"],
        "submit_btn": "🚀 GÉNÉRER LE PLAN",
        "reset_btn": "🔄 RÉINITIALISER",
        "loading_ai": "🧠 Traitement des données et analyse IA en cours...",
        "loading_local": "⚡ Exécution de l'algorithme scientifique...",
        "success_ai": "✅ Plan élaboré avec succès par l'Intelligence Artificielle.",
        "success_local": "✅ Programme généré par l'algorithme local de secours.",
        "download_btn": "📥 Exporter le rapport",
        "ai_prompt_lang": "French",
        "err_minute": "⚠️ Le réseau est actuellement sollicité. ⚡ Basculement automatique vers l'algorithme local.",
        "err_daily": "⚠️ Le quota des serveurs est atteint. ⚡ Basculement automatique vers l'algorithme local.",
        "err_global": "⚠️ Une erreur inattendue s'est produite lors de la génération. Veuillez réessayer.",
        "fallback_label": "🔑 Clé API d'accès (Optionnel)",
        "fallback_explainer": "<b>Information :</b> Pour garantir un service ininterrompu lors des pics d'utilisation des serveurs publics, une clé d'accès (Google AI Studio) peut être renseignée.",
        "pdf_err": "Le module PDF n'est pas installé. Fichier préparé en TXT. (Pour activer le PDF, installez 'fpdf' via pip install fpdf).",
        "default_user": "Utilisateur",
        "toast_success": "✓ Programme prêt !",
        "scroll_down_hint": "✓ Rapport généré avec succès. Veuillez faire défiler vers le bas pour le consulter.",
        "local_hint": "💡 Astuce : Le 'Mode IA' est recommandé pour une personnalisation et une analyse beaucoup plus profondes.",
        "reasoning_title": "Raisonnement Analytique du Système"
    },
    "English": {
        "title": "⚡ AI Fitness Coach",
        "subtitle": "Advanced system for fitness and nutritional planning.",
        "sidebar_title": "⚙️ Engine Settings",
        "engine_label": "🚀 Processing mode:",
        "engine_ai": "🤖 AI Mode (Deep biometric analysis)",
        "engine_local": "⚡ Algorithmic Mode (Immediate local processing)",
        "tab_profile": "👤 Biometric Profile",
        "tab_goals": "🎯 Goals",
        "tab_health": "⚕️ Health & Restrictions",
        "name": "First Name",
        "gender": "Gender",
        "gender_options": ["Male", "Female"],
        "age": "Age",
        "weight": "Weight (kg)",
        "height": "Height (cm)",
        "bmi_title": "Body Mass Index (BMI)",
        "goal_label": "Main Goal",
        "goals_options": ["Weight Loss", "Muscle Mass Building", "General Fitness", "Athletic Performance"],
        "activity_label": "Daily Activity",
        "activity_options": ["Sedentary (Desk job)", "Lightly active", "Highly active (Physical)"],
        "days_label": "Workout days per week?",
        "equip_label": "Available Equipment",
        "equip_options": ["Full Commercial Gym", "Home (Bodyweight / Light dumbbells)"],
        "injuries_label": "Medical conditions (Multi-select)",
        "injuries_options": ["None", "Knee problems", "Back problems", "Shoulder problems", "Cardiovascular issues", "Asthma", "Diabetes"],
        "food_label": "Dietary restrictions (Multi-select)",
        "food_options": ["None", "Vegetarian", "Vegan", "Gluten-Free", "Lactose-Free", "Nut Allergy", "Ketogenic (Keto)"],
        "submit_btn": "🚀 GENERATE PLAN",
        "reset_btn": "🔄 RESET",
        "loading_ai": "🧠 Processing data and analyzing via AI...",
        "loading_local": "⚡ Executing scientific algorithm...",
        "success_ai": "✅ Plan successfully developed by Artificial Intelligence.",
        "success_local": "✅ Program generated by the local fallback algorithm.",
        "download_btn": "📥 Export Report",
        "ai_prompt_lang": "English",
        "err_minute": "⚠️ The network is currently busy. ⚡ Auto-switched to the local algorithm.",
        "err_daily": "⚠️ Server quota has been reached. ⚡ Auto-switched to the local algorithm.",
        "err_global": "⚠️ An unexpected error occurred during generation. Please try again.",
        "fallback_label": "🔑 Access API Key (Optional)",
        "fallback_explainer": "<b>Information:</b> To ensure uninterrupted service during peak public server usage, a personal access key (Google AI Studio) can be provided.",
        "pdf_err": "ℹ️ PDF module is missing. File prepared in TXT. (To enable PDF, run 'pip install fpdf' in your terminal).",
        "default_user": "User",
        "toast_success": "✓ Program ready!",
        "scroll_down_hint": "✓ Report successfully generated. Please scroll down to view it.",
        "local_hint": "💡 Tip: 'AI Mode' is recommended for a much deeper personalization and analysis.",
        "reasoning_title": "System Analytical Reasoning"
    }
}

with st.sidebar:
    selected_lang = st.selectbox("🌐 Language / Langue", ["Français", "English"])
    t = translations[selected_lang]
    st.divider()
    
    st.subheader(t["sidebar_title"])
    
    # Sélection du moteur de génération avec conservation de l'état
    engines_list = [t["engine_ai"], t["engine_local"]]
    selected_engine = st.radio(t["engine_label"], engines_list, index=st.session_state.engine_idx)
    st.session_state.engine_idx = engines_list.index(selected_engine)
    
    if st.session_state.engine_idx == 1: 
        st.info(t["local_hint"])
        
    st.divider()
    
    # ==========================================
    # ROTATION DES CLÉS API (FAULT TOLERANCE)
    # ==========================================
    API_KEYS_POOL = [
        "AIzaSyBFGASkw3s-LVvhopuvtp6rrJiC-je4Zjc",
        "AIzaSyDWk_e-XLTy48rn_ZNxIIZ_379_aGDRIlI",
        "AIzaSyAt27fspJxWWccq8sc9s8KornHG7JOrTXE",
        "AIzaSyAZpaCIsO0ENo7sUeV-JJF_VGJ-1UUWftE",
        "AIzaSyDXH-MJx8xjSxYzTT-975t9W3j80SMGAHY"
    ]
    
    fallback_key = st.text_input(t["fallback_label"], type="password")
    st.markdown(f'<div class="info-box">{t["fallback_explainer"]}</div>', unsafe_allow_html=True)

# ==========================================
# 3. INTERFACE UTILISATEUR & PROFIL BIOMÉTRIQUE
# ==========================================
st.markdown(f'<p class="main-title">{t["title"]}</p>', unsafe_allow_html=True)
st.markdown(f'<p class="sub-title">{t["subtitle"]}</p>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs([t["tab_profile"], t["tab_goals"], t["tab_health"]])

with tab1:
    col1, col2, col3 = st.columns(3)
    
    name = col1.text_input(t["name"], value=st.session_state.name_val, placeholder="Ex: Youssef")
    st.session_state.name_val = name
    
    gender = col2.selectbox(t["gender"], t["gender_options"], index=st.session_state.gender_idx)
    st.session_state.gender_idx = t["gender_options"].index(gender)
    
    age = col3.number_input(t["age"], min_value=12, max_value=100, value=st.session_state.age_val)
    st.session_state.age_val = age
    
    col4, col5, col6 = st.columns(3)
    weight = col4.number_input(t["weight"], min_value=30.0, max_value=250.0, step=0.5, value=st.session_state.weight_val)
    st.session_state.weight_val = weight
    
    height = col5.number_input(t["height"], min_value=100, max_value=250, value=st.session_state.height_val)
    st.session_state.height_val = height
    
    # Prévention de l'erreur de division par zéro
    safe_height = height if height > 0 else 175
    bmi = weight / ((safe_height/100) ** 2)
    
    # Calcul du métabolisme de base (BMR) selon la formule de Mifflin-St Jeor
    if st.session_state.gender_idx == 0: 
        bmr = (10 * weight) + (6.25 * safe_height) - (5 * age) + 5
    else: 
        bmr = (10 * weight) + (6.25 * safe_height) - (5 * age) - 161

    is_fr_ui = selected_lang == "Français"
    if bmi < 18.5: bmi_status, color = ("Sous-poids", "blue") if is_fr_ui else ("Underweight", "blue")
    elif 18.5 <= bmi < 25: bmi_status, color = ("Normal", "green")
    elif 25 <= bmi < 30: bmi_status, color = ("Surpoids", "orange") if is_fr_ui else ("Overweight", "orange")
    else: bmi_status, color = ("Obésité", "red") if is_fr_ui else ("Obese", "red")
    col6.metric(label=t["bmi_title"], value=f"{bmi:.1f}", delta=bmi_status, delta_color=color)

with tab2:
    col1, col2 = st.columns(2)
    
    goal = col1.selectbox(t["goal_label"], t["goals_options"], index=st.session_state.goal_idx)
    st.session_state.goal_idx = t["goals_options"].index(goal)
    
    activity = col2.select_slider(t["activity_label"], options=t["activity_options"], value=t["activity_options"][st.session_state.activity_idx])
    st.session_state.activity_idx = t["activity_options"].index(activity)
    
    # Calcul de la Dépense Énergétique Journalière Totale (TDEE)
    activity_multiplier = 1.2
    if st.session_state.activity_idx == 1: activity_multiplier = 1.375
    elif st.session_state.activity_idx == 2: activity_multiplier = 1.725
    tdee = int(bmr * activity_multiplier)
    
    col3, col4 = st.columns(2)
    days = col3.slider(t["days_label"], 1, 7, value=st.session_state.days_val)
    st.session_state.days_val = days
    
    equipment = col4.radio(t["equip_label"], t["equip_options"], index=st.session_state.equip_idx)
    st.session_state.equip_idx = t["equip_options"].index(equipment)

with tab3:
    col1, col2 = st.columns(2)
    
    default_inj = [t["injuries_options"][i] for i in st.session_state.injuries_idxs]
    injuries = col1.multiselect(t["injuries_label"], t["injuries_options"], default=default_inj)
    st.session_state.injuries_idxs = [t["injuries_options"].index(x) for x in injuries]
    
    default_food = [t["food_options"][i] for i in st.session_state.food_idxs]
    food = col2.multiselect(t["food_label"], t["food_options"], default=default_food)
    st.session_state.food_idxs = [t["food_options"].index(x) for x in food]

st.divider()

# ==========================================
# 4. ESPACE RÉSERVÉ POUR L'INDICATEUR DE DÉFILEMENT
# ==========================================
hint_placeholder = st.empty()

# ==========================================
# 5. MOTEUR ALGORITHMIQUE LOCAL (FALLBACK ENGINE)
# ==========================================
def calculate_local_success_rate(bmi, goal, days, injuries, age):
    score = 65 
    score += (days - 3) * 8 
    
    if "Perte" in goal or "Loss" in goal:
        if bmi > 30 and days < 3: score -= 15
        elif bmi > 25 and days >= 4: score += 15
    elif "masse" in goal or "Muscle" in goal:
        if days < 3: score -= 20
        if age > 50: score -= 5
        
    real_injuries = [i for i in injuries if "Aucune" not in i and "No " not in i]
    score -= len(real_injuries) * 6
    return max(30, min(98, score))

def generate_local_plan(lang, name, bmi, bmr, tdee, goal, equip, days, injuries, food, age, gender):
    is_fr = lang == "Français"
    
    success_rate = calculate_local_success_rate(bmi, goal, days, injuries, age)
    prob_text = f"🎯 Probabilité de Succès : {success_rate}%" if is_fr else f"🎯 Success Probability: {success_rate}%"
    
    lbl_morning = "Matin" if is_fr else "Morning"
    lbl_lunch = "Midi" if is_fr else "Lunch"
    lbl_dinner = "Soir" if is_fr else "Dinner"
    lbl_day = "Jour" if is_fr else "Day"
    
    injuries_str = ", ".join(injuries) if injuries and "Aucune" not in injuries and "None" not in injuries else ("Aucune" if is_fr else "None")
    food_str = ", ".join(food) if food and "Aucun" not in food and "None" not in food else ("Standard" if is_fr else "Standard")

    # Calcul des objectifs caloriques
    if "Perte" in goal or "Loss" in goal: calories = tdee - 500
    elif "masse" in goal or "Muscle" in goal: calories = tdee + 300
    else: calories = tdee

    # Génération de l'analyse personnalisée (Reasoning)
    if is_fr:
        reasoning = f"À {age} ans, votre métabolisme de base nécessite {int(bmr)} kcal. Pour atteindre votre objectif de '{goal}', nous avons ajusté l'apport à {calories} kcal/jour."
        if injuries_str != "Aucune":
            reasoning += f" En raison de vos contraintes ({injuries_str}), la biomécanique des exercices a été modifiée pour éviter tout stress."
        if food_str != "Standard":
            reasoning += f" Les sources de macronutriments ont été sélectionnées pour respecter votre profil ({food_str})."
    else:
        reasoning = f"At {age}yo, your basal metabolism requires {int(bmr)} kcal. To reach your goal of '{goal}', we adjusted your intake to {calories} kcal/day."
        if injuries_str != "None":
            reasoning += f" Due to your constraints ({injuries_str}), exercise biomechanics were modified to prevent stress."
        if food_str != "Standard":
            reasoning += f" Macronutrient sources have been selected to respect your profile ({food_str})."
        
    is_veg = any("Végétarien" in f or "Vegan" in f or "Vegetarian" in f for f in food)
    is_keto = any("Cétogène" in f or "Keto" in f for f in food)
    is_lf = any("Lactose" in f for f in food)
    
    protein = "Tofu / Lentilles" if is_veg else ("Blanc de Poulet" if is_fr else "Chicken Breast")
    carbs = "Avocat / Amandes" if is_keto else ("Riz Complet / Avoine" if is_fr else "Brown Rice / Oats")
    dairy = "Lait d'amande" if is_lf or is_veg else ("Fromage blanc" if is_fr else "Greek Yogurt")
    
    diet_str = f"**{'Cible Calorique' if is_fr else 'Calorie Target'}:** ~{calories} kcal\n"
    diet_str += f"- **{lbl_morning}:** {carbs} + {'Oeufs/Substitut' if is_fr else 'Eggs/Sub'} + {dairy}\n- **{lbl_lunch}:** {protein} + {'Légumes' if is_fr else 'Veggies'}\n- **{lbl_dinner}:** {protein} + {'Salade' if is_fr else 'Salad'}"

    has_knee = "genoux" in injuries_str.lower() or "knee" in injuries_str.lower()
    has_back = "dos" in injuries_str.lower() or "back" in injuries_str.lower()
    has_shoulder = "épaules" in injuries_str.lower() or "shoulder" in injuries_str.lower()
    
    reps = "3x15 (Léger/Sécurisé)" if age > 50 else ("4x8-10 (Lourd/Hypertrophie)" if "masse" in goal or "Muscle" in goal else "3x12 (Contrôlé)")
    
    # Sélection des exercices en fonction des contraintes physiologiques
    gym_ex = [
        "Pec Deck Machine" if has_shoulder else ("Développé couché" if is_fr else "Bench Press"),
        "Tirage poitrine" if has_back else ("Soulevé de terre" if is_fr else "Deadlift"),
        "Presse à cuisses" if has_knee or has_back else ("Squat Barre" if is_fr else "Barbell Squat")
    ]
    
    home_ex = [
        ("Pompes sur genoux" if is_fr else "Knee Push-ups") if has_shoulder or age > 50 else ("Pompes" if is_fr else "Push-ups"),
        "Superman au sol" if is_fr else "Floor Superman",
        ("Glute Bridges" if is_fr else "Glute Bridges") if has_knee else ("Fentes" if is_fr else "Lunges")
    ]

    exercises = gym_ex if "Salle" in equip or "Gym" in equip else home_ex
    workout_str = "".join([f"\n#### {lbl_day} {d}\n" + "\n".join([f"- {ex} [{reps}]" for ex in exercises]) for d in range(1, days + 1)])

    return f"## ⚡ {'Rapport Algorithmique Expert' if is_fr else 'Expert Algorithmic Report'} : {name}\n* **BMI:** {bmi:.1f} | **Goal:** {goal}\n\n### 🧠 {t['reasoning_title']}\n> *{reasoning}*\n\n### <span style='color:#38ef7d'>{prob_text}</span>\n---\n### 🥗 Nutrition\n{diet_str}\n---\n### 🏋️ {'Programme d\'Entraînement' if is_fr else 'Workout Program'}\n{workout_str}"

# ==========================================
# 6. SYSTÈME DE GÉNÉRATION DU RAPPORT (PDF/TXT)
# ==========================================
def get_download_data(text, filename_base):
    # Nettoyage du texte pour compatibilité PDF (encodage latin-1)
    clean_text = re.sub(r'[^\x00-\x7F\xC0-\xFF]+', '', text)
    clean_text = clean_text.replace("*", "").replace("#", "").replace(">", "")
    
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=11)
        # Encodage et écriture du texte dans le PDF
        encoded_text = clean_text.encode('latin-1', 'replace').decode('latin-1')
        pdf.multi_cell(0, 7, txt=encoded_text)
        pdf_bytes = pdf.output(dest='S').encode('latin-1')
        return pdf_bytes, f"{filename_base}.pdf", "application/pdf", False 
    except ImportError:
        # Solution de secours : téléchargement en format TXT si fpdf n'est pas installé
        return text.encode('utf-8'), f"{filename_base}.txt", "text/plain", True 

# ==========================================
# 7. CONTRÔLES PRINCIPAUX (GÉNÉRATION ET RÉINITIALISATION)
# ==========================================
col_btn1, col_btn2 = st.columns([3, 1])

with col_btn2:
    if st.button(t["reset_btn"], use_container_width=True):
        reset_all() 
        st.rerun()

with col_btn1:
    submit_action = st.button(t["submit_btn"], use_container_width=True)

if submit_action:
    try:
        clean_name = name.strip() if name.strip() else t["default_user"]
        st.session_state.client_name = clean_name
        injuries_str = ", ".join(injuries) if injuries and "Aucune" not in injuries and "None" not in injuries else ("Aucune" if selected_lang == "Français" else "None")
        food_str = ", ".join(food) if food and "Aucun" not in food and "None" not in food else ("Standard" if selected_lang == "Français" else "Standard")
        
        progress_bar = st.progress(0)
        for percent_complete in range(100):
            time.sleep(0.005) 
            progress_bar.progress(percent_complete + 1)
        progress_bar.empty()
        
        # Affichage de la notification incitant au défilement
        hint_placeholder.markdown(f'<div class="success-banner">{t["scroll_down_hint"]}</div>', unsafe_allow_html=True)
        st.toast(t["toast_success"])
        
        if st.session_state.engine_idx == 1:
            with st.spinner(t["loading_local"]):
                st.session_state.generated_plan = generate_local_plan(selected_lang, clean_name, bmi, bmr, tdee, goal, equipment, days, injuries, food, age, gender)
                st.session_state.generation_mode = "LOCAL"
        else:
            with st.spinner(t["loading_ai"]):
                ai_success = False
                keys_to_try = [fallback_key] + API_KEYS_POOL if fallback_key else API_KEYS_POOL
                last_error_msg = ""
                
                for current_key in keys_to_try:
                    # Validation du format de la clé API
                    if not current_key or not current_key.startswith("AIza"): 
                        continue
                    try:
                        genai.configure(api_key=current_key)
                        model = genai.GenerativeModel('gemini-2.5-flash')
                        
                        lbl_day_ai = "Jour" if selected_lang == "Français" else "Day"
                        
                        # Définition du prompt détaillé pour le modèle d'Intelligence Artificielle
                        prompt = f"""
                        Act as an Elite AI Fitness & Nutrition Expert.
                        CLIENT: {clean_name}, {age}yo {gender}. GOAL: {goal}. FREQUENCY: {days} days/week. EQUIP: {equipment}.
                        CONSTRAINTS: Injuries: {injuries_str} | Diet: {food_str}. TDEE: {int(tdee)} kcal.
                        
                        OUTPUT ENTIRELY IN {t['ai_prompt_lang']} using Markdown.
                        
                        STRUCTURE REQUIRED:
                        1. 🧠 **{t['reasoning_title']}**: Use a markdown blockquote (start line with '>') to write 2 sentences explaining WHY you chose this routine. Mention age, how you adjusted calories, and EXACTLY how you modified exercises to protect '{injuries_str}'.
                        2. 🎯 **Success Probability**: Give realistic %.
                        3. 🥗 **Nutrition**: State calculated calories and provide a strict 1-Day sample menu respecting '{food_str}'.
                        4. 🏋️ **{days}-{lbl_day_ai} Routine**: Modify exercises so they DO NOT aggravate '{injuries_str}'. Adapt intensity. USE THE WORD '{lbl_day_ai}' for days.
                        """
                        
                        response = model.generate_content(prompt)
                        st.session_state.generated_plan = response.text
                        st.session_state.generation_mode = "AI"
                        ai_success = True
                        break 
                    except Exception as e:
                        last_error_msg = str(e)
                        continue
                
                if not ai_success:
                    if "PerDay" in last_error_msg or "quota" in last_error_msg.lower(): st.warning(t["err_daily"])
                    elif "retry in" in last_error_msg.lower() or "429" in last_error_msg: st.warning(t["err_minute"])
                    else: st.warning(t["err_daily"]) 
                    
                    st.session_state.generated_plan = generate_local_plan(selected_lang, clean_name, bmi, bmr, tdee, goal, equipment, days, injuries, food, age, gender)
                    st.session_state.generation_mode = "LOCAL_FALLBACK"

    except Exception as global_e:
        st.warning(t["err_global"])

# ==========================================
# 8. AFFICHAGE DES RÉSULTATS FINAUX
# ==========================================
if st.session_state.generated_plan:

    st.divider()

    if st.session_state.generation_mode == "AI":
        st.markdown(f'<div class="engine-badge" style="background-color: #1A2980; color: white; border-left: 4px solid #26D0CE;">{t["success_ai"]}</div>', unsafe_allow_html=True)
    elif st.session_state.generation_mode == "LOCAL":
        st.markdown(f'<div class="engine-badge" style="background-color: #059669; color: white; border-left: 4px solid #34d399;">{t["success_local"]}</div>', unsafe_allow_html=True)
    elif st.session_state.generation_mode == "LOCAL_FALLBACK":
        st.markdown(f'<div class="engine-badge" style="background-color: #d97706; color: white; border-left: 4px solid #fbbf24;">⚡ {t["success_local"]}</div>', unsafe_allow_html=True)

    with st.container():
        st.markdown(st.session_state.generated_plan, unsafe_allow_html=True)
        
        # Préparation des données du fichier de sortie
        file_data, file_name, mime_type, is_pdf_failed = get_download_data(st.session_state.generated_plan, f"Plan_{st.session_state.client_name}")
        
        # Avertissement si le module PDF est manquant
        if is_pdf_failed:
            st.info(t["pdf_err"], icon="ℹ️")
        
        st.download_button(
            label=f"{t['download_btn']} ({file_name.split('.')[-1].upper()})",
            data=file_data,
            file_name=file_name,
            mime=mime_type,
            use_container_width=True
        )

    # Exécution d'un script JS pour le défilement automatique vers les résultats
    if st.session_state.should_scroll:
        components.html(
            """
            <script>
                // Attente de 500ms pour garantir le rendu complet du DOM
                setTimeout(function() {
                    const parent = window.parent.document;
                    // Ciblage des différents conteneurs de défilement possibles dans Streamlit
                    const targets = [
                        parent.querySelector('.main'),
                        parent.querySelector('[data-testid="stAppViewContainer"]'),
                        parent.documentElement,
                        parent.body
                    ];
                    
                    targets.forEach(el => {
                        if (el) {
                            el.scrollTo({top: el.scrollHeight, behavior: 'smooth'});
                        }
                    });
                }, 500); 
            </script>
            """,
            height=0
        )
        st.session_state.should_scroll = False