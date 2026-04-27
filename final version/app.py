import sqlite3
import csv
import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__) #creates our web app

app.secret_key = "cle_secrete_pour_les_messages"

# --- CONFIGURATION GMAIL ---
from flask_mail import Mail, Message

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'medicalcabinet20@gmail.com' 
app.config['MAIL_PASSWORD'] = 'xtxq knhh wgui dsrd'   
mail = Mail(app)


app.secret_key = "cabinet_secret_key" #used for security
DB_NAME = "cabinet.db"

# connection to database
def get_connection():
    return sqlite3.connect(DB_NAME)

#creates tables if they dont exist and prepares database
def init_db():
    # This runs every time you run the file
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT,email TEXT UNIQUE,password TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS patients (id_patient INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL, prenom TEXT NOT NULL, tel INTEGER, dn TEXT, notes TEXT)""")
    try:
        cur.execute("ALTER TABLE patients ADD COLUMN gov_id TEXT")
    except:
        pass

    try:
        cur.execute("ALTER TABLE patients ADD COLUMN photo TEXT")
    except:
        pass
    cur.execute("""CREATE TABLE IF NOT EXISTS rdv (id_rdv INTEGER PRIMARY KEY AUTOINCREMENT, id_patient TEXT NOT NULL, date TEXT NOT NULL, heure TEXT NOT NULL, motif TEXT NOT NULL, statut TEXT NOT NULL, price Real NOT NULL, notes TEXT, FOREIGN KEY (id_patient) REFERENCES patients(id_patient))""")
    try: cur.execute("ALTER TABLE rdv ADD COLUMN price REAL")
    except: pass
    cur.execute("""CREATE TABLE IF NOT EXISTS consultations (id_consult INTEGER PRIMARY KEY AUTOINCREMENT, id_patient TEXT NOT NULL, id_rdv TEXT, date_consultation TEXT NOT NULL, symptomes TEXT, diagnostic TEXT NOT NULL, traitement TEXT, medecin TEXT NOT NULL, notes TEXT, FOREIGN KEY (id_patient) REFERENCES patients(id_patient), FOREIGN KEY (id_rdv) REFERENCES rdv(id_rdv))""")
    cur.execute("""CREATE TABLE IF NOT EXISTS doctors (id_doctor INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL, prenom TEXT NOT NULL, specialite TEXT NOT NULL, tel TEXT)""")
    conn.commit()
    conn.close()
    
    # FORCING LOGIN ON STARTUP:
    # This clears any existing login cookies in the app context
    with app.test_request_context():
        session.clear()

# --- LOGIN ROUTES ---
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"]

        # On ajoute un timeout pour éviter le "database is locked" ici aussi
        conn = sqlite3.connect("cabinet.db", timeout=20)
        cur = conn.cursor()

        # On cherche l'utilisateur qui a cet email ET ce mot de passe précis
        cur.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, password))
        user = cur.fetchone()

        
        print(f"DEBUG: Email tapé: '{email}' | Email en base: '{user[1] if user else 'NON TROUVÉ'}'")
        
        conn.close() # On ferme la connexion dès qu'on a le résultat

        if user:
            session["user"] = email
            return redirect("/index")
        else:
            # Si 'user' est vide, c'est que l'email ou le mdp est faux
            return render_template("login.html", error="Email ou mot de passe incorrect")

    return render_template("login.html")

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if "user" not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

#protection
@app.route("/index")
def index():
    if "user" not in session:
        return redirect("/")
    return render_template("index.html")

#create account (gets email and password) then saves in database
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"]
        code = request.form.get("code")

        if code != "ADMIN123":
            return render_template("register.html", error="Code admin incorrect")

        # 1. Ajout du timeout=20 pour éviter le "Database is locked"
        conn = sqlite3.connect("cabinet.db", timeout=20)
        cur = conn.cursor()

        # 2. Vérification si l'email existe DÉJÀ (pour éviter l'IntegrityError)
        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        if cur.fetchone():
            conn.close()
            return render_template("register.html", error="Cet email est déjà utilisé !")

        # Ton code d'insertion reste identique
        cur.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
        conn.commit()
        conn.close()

        # 3. Changement de 'error' en 'succes' pour avoir la couleur VERTE au lieu du rouge
        return render_template("login.html", succes="Compte créé avec succès ✔️")

    return render_template("register.html")

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email_dest = request.form.get('email')
        conn = get_connection(); cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email=?", (email_dest,))
        user = cur.fetchone()
        conn.close()
        
        if user:
            try:
                link = f"http://127.0.0.1:5000/reset_password/{email_dest}"
                
                msg = Message('Réinitialisation de votre mot de passe',
                              sender=app.config['MAIL_USERNAME'],
                              recipients=[email_dest])
                msg.body = f"Cliquez sur ce lien pour changer votre mot de passe : {link}"
                mail.send(msg)
                
                # On prépare le message de succès
                flash("Lien envoyé ! Vérifiez votre boîte Gmail.", "success")
            except Exception as e:
                # On prépare le message d'erreur technique
                flash(f"Erreur d'envoi : {str(e)}", "danger")
        else:
            # On prépare le message si l'email n'existe pas
            flash("Email non trouvé dans notre base.", "warning")
            
        # On recharge la MEME page pour voir le message
        return render_template('forgot_password.html')

    return render_template('forgot_password.html')

#reset pass pour changer le mot de passe dans la base de donnees qd on clique sur le lien

@app.route('/reset_password/<email>', methods=['GET', 'POST'])
def reset_password(email):
    if request.method == 'POST':
        # On récupère le nouveau mot de passe tapé dans le formulaire
        new_mdp = request.form.get('new_password')
        
        # On met à jour la base de données SQLite
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE users SET password=? WHERE email=?", (new_mdp, email))
        conn.commit()
        conn.close()
        
        return render_template('reset_password.html', success=True)
    
    # Si on arrive sur la page pour la première fois (GET)
    return render_template('reset_password.html', success=False)

# --- PATIENT TAB FUNCTIONS ---
@app.route('/add_patient', methods=['POST'])  #gets data from form, saves in database
def web_add_patient():
    nom, prenom, tel, dn, notes = request.form['nom'], request.form['prenom'], request.form['tel'], request.form['dn'], request.form['notes']
    conn = get_connection(); cur = conn.cursor()
    cur.execute("INSERT INTO patients (nom,prenom,tel,dn,notes) VALUES (?, ?, ?, ?, ?)", (nom, prenom, tel, dn, notes))
    conn.commit(); conn.close()
    flash(f"Patient {nom} ajouté!", "success") #show message on screen
    return redirect(url_for('dashboard'))

@app.route('/update_patient', methods=['POST'])
def web_update_patient():
    id_p, nom, prenom, tel, dn, notes = request.form['id_patient'], request.form['nom'], request.form['prenom'], request.form['tel'], request.form['dn'], request.form['notes']
    gov_id = request.form.get('gov_id', '')
    
    # Check if a new photo was uploaded
    photo = request.files.get('photo')
    photo_query = ""
    params = [nom, prenom, tel, dn, notes, gov_id]
    
    if photo and photo.filename:
        if not os.path.exists('static'): os.makedirs('static')
        photo.save(os.path.join('static', photo.filename))
        photo_query = ", photo=?"
        params.append(photo.filename)
        
    params.append(id_p)
    
    conn = get_connection(); cur = conn.cursor()
    cur.execute(f"UPDATE patients SET nom=?, prenom=?, tel=?, dn=?, notes=?, gov_id=?{photo_query} WHERE id_patient=?", tuple(params))
    conn.commit(); conn.close()
    flash("Infos patient mises à jour", "info")
    return redirect(url_for('dashboard'))

@app.route('/search_patient', methods=['POST'])
def web_search_patient():
    kw = request.form['keyword']
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT * FROM patients WHERE nom LIKE ? OR prenom LIKE ? OR id_patient LIKE ?", (f"%{kw}%", f"%{kw}%", f"%{kw}%"))
    res = cur.fetchall(); conn.close()
    return render_template('index.html', patient_results=res)

@app.route('/patient_stats', methods=['POST'])
def web_patient_stats():
    id_p = request.form['id_patient']
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT COUNT(*), SUM(price) FROM rdv WHERE id_patient = ?", (id_p,))
    count, total = cur.fetchone(); conn.close()
    flash(f"Stats Patient ID {id_p}: {count} RDV | Total payé: {total or 0}€", "primary")
    return redirect(url_for('dashboard'))

@app.route('/patient_history', methods=['POST'])
def web_history():
    id_p = request.form['id_patient']
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT date, motif, statut FROM rdv WHERE id_patient = ?", (id_p,))
    rdvs = cur.fetchall()
    cur.execute("SELECT date_consultation, diagnostic, traitement FROM consultations WHERE id_patient = ?", (id_p,))
    cons = cur.fetchall(); conn.close()
    return render_template('index.html', history_rdv=rdvs, history_cons=cons, hist_id=id_p)

@app.route('/api/patient_info/<int:id_p>')
def api_patient_info(id_p):
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT COUNT(*), SUM(price) FROM rdv WHERE id_patient = ?", (id_p,))
    count, total = cur.fetchone()
    cur.execute("SELECT date, motif, statut FROM rdv WHERE id_patient = ?", (id_p,))
    rdvs = cur.fetchall()
    cur.execute("SELECT date_consultation, diagnostic, traitement FROM consultations WHERE id_patient = ?", (id_p,))
    cons = cur.fetchall()
    conn.close()
    return {"stats": {"count": count, "total": total or 0}, "rdvs": rdvs, "cons": cons}

# --- RDV TAB FUNCTIONS ---
@app.route('/add_rdv', methods=['POST'])
def web_add_rdv():
    id_p, dt, hr, mot, pr = request.form['id_p'], request.form['date'], request.form['hr'], request.form['motif'], request.form['price']
    conn = get_connection(); cur = conn.cursor()
    cur.execute("INSERT INTO rdv (id_patient, date, heure, motif, statut, price) VALUES (?, ?, ?, ?, ?, ?)", (id_p, dt, hr, mot, "Planifié", pr))
    conn.commit(); conn.close()
    flash("RDV Planifié", "success")
    return redirect(url_for('dashboard'))

@app.route('/search_rdv_date', methods=['POST'])
def web_rdv_date():
    dt = request.form.get('date')
    if not dt:
        flash("Veuillez sélectionner une date", "danger")
        return redirect(url_for('dashboard'))
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT * FROM rdv WHERE date = ?", (dt,))
    res = cur.fetchall(); conn.close()
    return render_template('index.html', rdv_results=res)

@app.route('/update_rdv_status', methods=['POST'])
def web_update_rdv_status():
    id_r, st = request.form['id_rdv'], request.form['statut']
    conn = get_connection(); cur = conn.cursor()
    cur.execute("UPDATE rdv SET statut = ? WHERE id_rdv = ?", (st, id_r))
    conn.commit(); conn.close()
    flash("Statut RDV mis à jour", "info")
    return redirect(url_for('dashboard'))

# --- CONSULTATION TAB FUNCTIONS ---
@app.route('/add_consultation', methods=['POST'])
def web_add_consultation():
    id_p, id_r, dt, sym, diag, trt, med, nts = request.form['id_p'], request.form.get('id_r'), request.form['dt'], request.form['sym'], request.form['diag'], request.form['trt'], request.form['med'], request.form['nts']
    conn = get_connection(); cur = conn.cursor()
    cur.execute("INSERT INTO consultations (id_patient,id_rdv, date_consultation, symptomes, diagnostic, traitement, medecin, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (id_p, id_r, dt, sym, diag, trt, med, nts))
    if id_r: cur.execute("UPDATE rdv SET statut = 'Terminé' WHERE id_rdv = ?", (id_r,))
    conn.commit(); conn.close()
    flash("Consultation ajoutée", "success")
    return redirect(url_for('dashboard'))

@app.route('/search_consultations', methods=['POST'])
def web_search_cons():
    doctor = request.form.get('doctor')
    date = request.form.get('date')
    conn = get_connection(); cur = conn.cursor()
    if doctor: cur.execute("SELECT * FROM consultations WHERE medecin LIKE ?", (f"%{doctor}%",))
    elif date: cur.execute("SELECT * FROM consultations WHERE date_consultation = ?", (date,))
    res = cur.fetchall(); conn.close()
    return render_template('index.html', cons_results=res)

# --- DOCTOR TAB FUNCTIONS ---
@app.route('/add_doctor', methods=['POST'])
def web_add_doctor():
    nm, pr, sp, tl = request.form['nom'], request.form['pre'], request.form['spec'], request.form['tel']
    conn = get_connection(); cur = conn.cursor()
    cur.execute("INSERT INTO doctors (nom, prenom, specialite, tel) VALUES (?, ?, ?, ?)", (nm, pr, sp, tl))
    conn.commit(); conn.close()
    flash("Médecin enregistré", "success")
    return redirect(url_for('dashboard'))

@app.route('/search_doctor_only', methods=['POST'])
def web_search_doc_only():
    name = request.form.get('doctor_name')
    if not name or name.strip() == "":
        flash("Veuillez entrer un nom de médecin", "danger")
        return redirect(url_for('dashboard'))
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT * FROM doctors WHERE nom LIKE ? OR prenom LIKE ?", (f"%{name}%", f"%{name}%"))
    res = cur.fetchall(); conn.close()
    return render_template('index.html', doctor_search_results=res)

# --- EXPORT FUNCTIONS --- 
@app.route('/export/<id_patient>')
def web_export(id_patient):
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT * FROM patients WHERE id_patient = ?", (id_patient,))
    p = cur.fetchone()
    cur.execute("SELECT * FROM rdv WHERE id_patient = ?", (id_patient,))
    rs = cur.fetchall()
    cur.execute("SELECT * FROM consultations WHERE id_patient = ?", (id_patient,))
    cs = cur.fetchall()
    conn.close()

    fn = f"patient_{id_patient}.csv"
    filepath = os.path.join(app.root_path, fn)
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["PATIENT"])
        w.writerow(p) 
        w.writerow([])
        w.writerow(["RDV"])
        w.writerows(rs)
        w.writerow([])
        w.writerow(["CONSULTATIONS"])
        w.writerows(cs)
        
    return send_file(filepath, as_attachment=True)

@app.route('/all_patients')
def show_all_patients():
    if "user" not in session: return redirect(url_for('login'))
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT * FROM patients")
    res = cur.fetchall(); conn.close()
    return render_template('list_view.html', title="Liste de tous les Patients", data=res, type="patient")

@app.route('/all_doctors')
def show_all_doctors():
    if "user" not in session: return redirect(url_for('login'))
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT * FROM doctors")
    res = cur.fetchall(); conn.close()
    return render_template('list_view.html', title="Liste de tous les Médecins", data=res, type="doctor")

if __name__ == '__main__':
    init_db()
    app.run(debug=True)