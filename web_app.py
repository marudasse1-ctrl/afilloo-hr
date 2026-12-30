import hashlib
import io
import sqlite3
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Sirna Bulchiinsa Humna Namaa - M/Murtii A/Afilloo", layout="wide")

DEPARTMENTS = ["Garee KTAS", "Garee Bulchiinsaa", "Garee Faayinansii"]

COURT_JOBS = {
    "Pireezidaantii Mana Murtii Aanaa": "Sadarkaa XVI",
    "Abbaa Seeraa Mana Murtii Aanaa": "Sadarkaa XV",
    "Rejistiraara Olaanaa": "Sadarkaa XIII",
    "Rejistiraara": "Sadarkaa XII",
    "Ogeessa Tajaajila Seeraa fi Deeggarsa Murtii": "Sadarkaa XI",
    "Ogeessa Qorannoo fi Raawwii Murtii": "Sadarkaa XI",
    "Barreessaa Dhaddachaa (Court Clerk)": "Sadarkaa IX",
    "Ogeessa Galmee fi Kuusaa (Archivist)": "Sadarkaa VIII",
    "Ogeessa Bulchiinsa Humna Namaa (HR)": "Sadarkaa XI",
    "Ogeessa Karooraa fi Baajataa": "Sadarkaa XI",
    "Ogeessa ICT fi Netwoorkii": "Sadarkaa XI",
    "Ogeessa Qunnamtii Uummataa": "Sadarkaa XI",
    "Ogeessa Faayinaansii fi Herregaa": "Sadarkaa XI",
    "Ogeessa Bittaa fi Bulchiinsa Qabeenyaa": "Sadarkaa X",
    "Odiitara Keessaa": "Sadarkaa XII",
    "Kafaltii Raawwachiisaa (Cashier)": "Sadarkaa VIII",
    "Qabaa Qabeenyaa (Store Keeper)": "Sadarkaa VIII",
    "Barreessituu Olaantuu (Executive Secretary)": "Sadarkaa IX",
    "Barreessituu (Secretary)": "Sadarkaa VIII",
    "Konkolaachisaa (Driver)": "Sadarkaa VI",
    "Eegduu / Waardiyyaa (Guard)": "Sadarkaa III",
    "Qulqulleessituu (Janitor)": "Sadarkaa II",
    "Ergamaa (Messenger)": "Sadarkaa II",
    "Gita Hojii Biraa (Ofii Barreessi)": "Sadarkaa X",
}

JOB_GRADES = [f"Sadarkaa {r}" for r in ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI", "XXII"]]

DIPLOMA_FIELDS = [
    "Accounting & Finance (TVET)", "Marketing & Sales Mgt", "Human Resource Mgt",
    "Secretarial Science & Office Mgt", "Information Technology (ICT)", "Hardware & Networking",
    "Database Administration", "Nursing (Clinical/Midwifery)", "Pharmacy Technician",
    "Medical Laboratory Tech.", "Health Extension", "Building Construction",
    "Road Construction", "Surveying Technology", "Electrical & Electronics",
    "Automotive Technology", "Manufacturing / Metal Work", "Woodwork Technology",
    "Animal Science", "Plant Science", "Natural Resource Mgt", "Cooperative Accounting",
    "Garment & Textile", "Hotel & Tourism Mgt", "Kan Biraa (Ofii Barreessi)"
]

DEGREE_FIELDS = [
    "Law (LLB)", "Accounting and Finance", "Management", "Economics", "Public Administration",
    "Marketing Management", "Banking and Finance", "Logistics & Supply Chain",
    "Computer Science", "Software Engineering", "Information Technology (IT)",
    "Information Systems", "Electrical & Computer Eng.", "Civil Engineering",
    "Mechanical Engineering", "Chemical Engineering", "Architecture & Urban Plan.",
    "Medicine (Doctor)", "Nursing", "Midwifery", "Pharmacy", "Medical Laboratory",
    "Public Health (HO)", "English Language", "Afaan Oromo", "Amharic Language",
    "Journalism & Comm.", "Sociology & Social Work", "Psychology",
    "Geography & Env. Studies", "History & Heritage Mgt", "Political Science & IR",
    "Mathematics", "Physics", "Chemistry", "Biology", "Statistics",
    "Plant Science", "Animal Science", "Veterinary Medicine",
    "Forestry & Natural Res.", "Agricultural Economics", "Kan Biraa (Ofii Barreessi)"
]

OTHER_FIELDS = ["Barnoota Waliigalaa (General)", "Kan Biraa (Ofii Barreessi)"]

OROMO_COLUMNS = {
    "id": "Lakkoofsa (ID)", "full_name": "Maqaa Guutuu", "gender": "Koorniyaa",
    "department": "Garee", "job_title": "Gita Hojii", "job_grade": "Sadarkaa Gitaa",
    "job_code": "Koodii Gitaa", "birth_year": "Bara Dhalootaa", "hire_year": "Bara Qacarrii",
    "pension_no": "Lakkoofsa Sooromaa", "education_level": "Sadarkaa Barnootaa",
    "field_of_study": "Gosa Barnootaa", "edu_doc": "Faayila Scan Ta'e",
    "experience": "Muuxannoo (Waggaa)", "salary": "Mindaa (ETB)",
    "phone": "Lakkoofsa Bilbilaa", "updated_date": "Guyyaa Haaromfame", "notes": "Yaadannoo"
}

DB_URL = st.secrets.get("DATABASE_URL", "") if hasattr(st, "secrets") else ""

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def get_conn():
    if DB_URL:
        import psycopg2
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS employees (id SERIAL PRIMARY KEY, full_name TEXT, gender TEXT, department TEXT, job_title TEXT, job_grade TEXT, job_code TEXT, birth_year TEXT, hire_year TEXT, pension_no TEXT, education_level TEXT, field_of_study TEXT, edu_doc TEXT, file_data BYTEA, experience INTEGER, salary REAL, phone TEXT, updated_date TEXT, notes TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, role TEXT, full_name TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS audit_logs (id SERIAL PRIMARY KEY, timestamp TEXT, username TEXT, action TEXT, details TEXT)")
        cur.execute("SELECT COUNT(*) FROM users WHERE role='admin'")
        if cur.fetchone()[0] == 0:
            cur.execute("INSERT INTO users VALUES (%s, %s, %s, %s)", ("admin", hash_pw("admin123"), "admin", "Bulchaa Ol'aanaa (Admin)"))
        conn.commit()
        return conn, True
    conn = sqlite3.connect("hr_database.db")
    conn.execute("CREATE TABLE IF NOT EXISTS employees (id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT, gender TEXT, department TEXT, job_title TEXT, job_grade TEXT, job_code TEXT, birth_year TEXT, hire_year TEXT, pension_no TEXT, education_level TEXT, field_of_study TEXT, edu_doc TEXT, file_data BLOB, experience INTEGER, salary REAL, phone TEXT, updated_date TEXT, notes TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, role TEXT, full_name TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, username TEXT, action TEXT, details TEXT)")
    if conn.execute("SELECT COUNT(*) FROM users WHERE role='admin'").fetchone()[0] == 0:
        conn.execute("INSERT INTO users VALUES (?, ?, ?, ?)", ("admin", hash_pw("admin123"), "admin", "Bulchaa Ol'aanaa (Admin)"))
    conn.commit()
    return conn, False

def run_q(conn, is_pg, sql, params=(), fetch=False):
    if is_pg:
        sql = sql.replace("?", "%s")
    cur = conn.cursor()
    cur.execute(sql, params)
    return cur.fetchall() if fetch else None

def log_action(conn, is_pg, username, action, details):
    run_q(conn, is_pg, "INSERT INTO audit_logs (timestamp, username, action, details) VALUES (?, ?, ?, ?)", (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), username, action, details))

if "logged_in" not in st.session_state:
    st.session_state.logged_in, st.session_state.username, st.session_state.role, st.session_state.user_full_name = False, "", "", ""

if not st.session_state.logged_in:
    st.title("🔐 Seensa Sirna Bulchiinsa Humna Namaa - M/Murtii A/Afilloo")
    st.info("Maaloo Maqaa Fayyadamaa (Username) fi Jecha Iccitii (Password) keessan galchaa seenaa.")
    col_l, _, _ = st.columns([1.2, 1, 1])
    with col_l:
        u_in = st.text_input("Maqaa Fayyadamaa (Username)")
        p_in = st.text_input("Jecha Iccitii (Password)", type="password")
        if st.button("Seeni (Login)", type="primary"):
            conn, is_pg = get_conn()
            rows = run_q(conn, is_pg, "SELECT username, role, full_name FROM users WHERE username=? AND password=?", (u_in.strip(), hash_pw(p_in)), fetch=True)
            conn.close()
            if rows:
                st.session_state.logged_in, st.session_state.username, st.session_state.role, st.session_state.user_full_name = True, rows[0][0], rows[0][1], rows[0][2]
                st.rerun()
            else:
                st.error("Maqaan fayyadamaa ykn jechi iccitii dogoggora!")
    st.stop()

st.sidebar.success(f"👤 {st.session_state.user_full_name} ({st.session_state.role.upper()})")
if st.sidebar.button("🚪 Ba'i (Logout)"):
    st.session_state.logged_in = False
    st.rerun()

st.title("⚖️ Sirna Bulchiinsa Humna Namaa - M/Murtii A/Afilloo")

pages = ["🪪 Piroofaayilii Hojjetaa (Profile)", "📊 Gabaasa & Barbaacha", "➕ Hojjetaa Haaraa Galmeessi"]
if st.session_state.role in ("admin", "coordinator"):
    pages.append("✏️ Odeeffannoo Gulaali / Haqi")
if st.session_state.role == "admin":
    pages.extend(["📜 Hordoffii Gochaalee (Audit Log)", "👥 Bulchiinsa Fayyadamtootaa (Admin)"])

menu = st.sidebar.radio("Filannoo Fuulaa", pages)

if menu == "🪪 Piroofaayilii Hojjetaa (Profile)":
    st.subheader("🪪 Kaardii Odeeffannoo Hojjetaa Qindaa'aa")
    conn, is_pg = get_conn()
    df = pd.read_sql_query("SELECT id, full_name, gender, department, job_title, job_grade, job_code, birth_year, hire_year, pension_no, education_level, field_of_study, edu_doc, experience, salary, phone, updated_date, notes FROM employees", conn)
    if df.empty:
        st.info("Hojjetaan galmaa'e ammaaf hin jiru.")
    else:
        emp_map = {f"{r['id']} - {r['full_name']} ({r['department']} | {r['job_title']})": r for _, r in df.iterrows()}
        e = emp_map[st.selectbox("Odeeffannoo isaa guutuu arguuf hojjetaa filadhu:", list(emp_map.keys()))]
        with st.container(border=True):
            st.markdown(f"### 👤 {e['full_name']}")
            st.caption(f"🆔 ID: **{e['id']}** | 🏢 Garee: **{e['department']}** | 📅 Guyyaa Haaromfame: **{e['updated_date']}**")
            st.divider()
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown("#### 📋 Odeeffannoo Dhuunfaa")
                st.write(f"**Koorniyaa:** {e['gender']}")
                st.write(f"**Bara Dhalootaa:** {e['birth_year'] or '-'}")
                st.write(f"**Bara Qacarrii:** {e['hire_year'] or '-'}")
                st.write(f"**Lakkoofsa Sooromaa:** {e['pension_no'] or 'Hin Qabu'}")
                st.write(f"**Lakkoofsa Bilbilaa:** {e['phone'] or '-'}")
            with c2:
                      st.markdown("#### 💼 Gita Hojii fi Mindaa")
                st.write(f"**Gita Hojii:** {e['job_title']}")
                st.write(f"**Sadarkaa Gitaa:** {e['job_grade']}")
                st.write(f"**Koodii Gitaa:** {e['job_code'] or '-'}")
                st.write(f"**Muuxannoo:** {e['experience']} Waggaa")
                st.write(f"**Mindaa Ammaa:** `{float(e['salary'] or 0):,.2f} ETB`")
            with c3:
                st.markdown("#### 🎓 Barnootaa fi Faayila Scan")
                st.write(f"**Sadarkaa Barnootaa:** {e['education_level']}")
                st.write(f"**Gosa Barnootaa:** {e['field_of_study']}")
                st.write(f"**Yaadannoo:** {e['notes'] or '-'}")
                f_row = run_q(conn, is_pg, "SELECT edu_doc, file_data FROM employees WHERE id=?", (int(e['id']),), fetch=True)
                if f_row and f_row[0][0] and f_row[0][1]:
                    st.download_button("📄 Faayila Scan Ta'e Buufadhu / Ilaali", data=bytes(f_row[0][1]), file_name=f_row[0][0])
                else:
                    st.warning("Faayilli scan ta'e hin olkaa'amne.")
    conn.close()

elif menu == "➕ Hojjetaa Haaraa Galmeessi":
    st.subheader("Odeeffannoo Hojjetaa M/Murtii A/Afilloo Galmeessi")
    c1, c2 = st.columns(2)
    with c1:
        full_name = st.text_input("Maqaa Guutuu *")
        gender = st.selectbox("Koorniyaa", ["Dhiira", "Dubara"])
        department = st.selectbox("Garee", DEPARTMENTS)
        job_title = st.selectbox("Gita Hojii", list(COURT_JOBS.keys()))
        job_grade = st.selectbox("Sadarkaa Gita Hojii", JOB_GRADES, index=JOB_GRADES.index(COURT_JOBS.get(job_title, "Sadarkaa X")))
        job_code = st.text_input("Koodii Gita Hojii (Fkn: MMO-KTAS-01)")
        birth_year = st.text_input("Bara Dhalootaa (Fkn: 1988)")
        hire_year = st.text_input("Bara Qacarrii (Fkn: 2012)")
    with c2:
        pension_no = st.text_input("Lakkoofsa Sooromaa (Yoo hin qabne duwwaa dhiisi)")
        edu_level = st.selectbox("Sadarkaa Barnootaa", ["Digirii (BSc/BA)", "Dippiloomaa / TVET", "Maastarsii (MSc/MA)", "PhD", "Kutaa 12ffaa fi isaa gadi"])
        fields = DIPLOMA_FIELDS if "Dippiloomaa" in edu_level else (DEGREE_FIELDS if any(k in edu_level for k in ("Digirii", "Maastarsii", "PhD")) else OTHER_FIELDS)
        field_of_study = st.selectbox("Gosa Barnootaa", fields)
        scanned_file = st.file_uploader("📎 Faayila Hojjetaa Scan Ta'e Olkaa'i (PDF, JPG, PNG)", type=["pdf", "jpg", "jpeg", "png"])
        experience = st.number_input("Muuxannoo (Waggaa)", min_value=0, max_value=50, value=0)
        salary = st.number_input("Mindaa Sirrii Ammaa (ETB) *", min_value=0.0, step=100.0, format="%.2f")
        phone = st.text_input("Lakkoofsa Bilbilaa")
        updated_date = st.text_input("Guyyaa Galmee", value=datetime.now().strftime("%Y-%m-%d"))
        notes = st.text_input("Yaadannoo Dabalataa", value=f"Kan galmeesse: {st.session_state.username}")

    if st.button("Olkaa'i (Save)", type="primary"):
        if not full_name.strip():
            st.error("Maaloo Maqaa Guutuu galchaa!")
        else:
            f_name = scanned_file.name if scanned_file else ""
            f_bytes = scanned_file.getvalue() if scanned_file else None
            conn, is_pg = get_conn()
            run_q(conn, is_pg, "INSERT INTO employees (full_name, gender, department, job_title, job_grade, job_code, birth_year, hire_year, pension_no, education_level, field_of_study, edu_doc, file_data, experience, salary, phone, updated_date, notes) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (full_name.strip(), gender, department, job_title, job_grade, job_code.strip(), birth_year.strip(), hire_year.strip(), pension_no.strip() or "Hin Qabu", edu_level, field_of_study, f_name, f_bytes, int(experience), float(salary), phone.strip(), updated_date.strip(), notes.strip()))
            log_action(conn, is_pg, st.session_state.username, "GALMEE HAARAA", f"Hojjetaa '{full_name.strip()}' ({department}, Mindaa: {salary}) galmeesseera.")
            conn.commit()
            conn.close()
            st.success(f"Hojjetaan '{full_name}' milkaa'inaan galmaa'eera!")

elif menu == "📊 Gabaasa & Barbaacha":
    st.subheader("Gabaasa Humna Namaa Ariifataa")
    conn, _ = get_conn()
    df = pd.read_sql_query("SELECT id, full_name, gender, department, job_title, job_grade, job_code, birth_year, hire_year, pension_no, education_level, field_of_study, edu_doc, experience, salary, phone, updated_date, notes FROM employees", conn)
    conn.close()

    c1, c2, c3, c4 = st.columns(4)
    f_dept = c1.selectbox("Garee", ["Hunda"] + DEPARTMENTS)
    f_grade = c2.selectbox("Sadarkaa Gitaa", ["Hunda"] + JOB_GRADES)
    f_edu = c3.selectbox("Sadarkaa Barnootaa", ["Hunda", "Digirii (BSc/BA)", "Dippiloomaa / TVET", "Maastarsii (MSc/MA)", "PhD", "Kutaa 12ffaa fi isaa gadi"])
    search_txt = c4.text_input("Barbaadi (Maqaa, Gita, Koodii...)")

    if not df.empty:
        if f_dept != "Hunda":
            df = df[df["department"] == f_dept]
        if f_grade != "Hunda":
            df = df[df["job_grade"] == f_grade]
        if f_edu != "Hunda":
            df = df[df["education_level"] == f_edu]
        if search_txt.strip():
            s = search_txt.strip().lower()
            df = df[df.apply(lambda r: any(s in str(r[col]).lower() for col in ("full_name", "job_title", "job_code", "field_of_study")), axis=1)]

    m1, m2 = st.columns(2)
    m1.metric("Baay'ina Hojjettootaa", len(df))
    m2.metric("Waliigala Mindaa Ji'aa (ETB)", f"{df['salary'].sum():,.2f}" if not df.empty else "0.00")

    df_oromo = df.rename(columns=OROMO_COLUMNS)
    st.dataframe(df_oromo, use_container_width=True, hide_index=True)

    if not df_oromo.empty:
        buf = io.BytesIO()
        df_oromo.to_excel(buf, index=False)
        col_ex, col_pr = st.columns(2)
        col_ex.download_button("📥 Gabaasa Gara Excel Buufadhu", data=buf.getvalue(), file_name=f"Gabaasa_MMurtii_Afilloo_{datetime.now().strftime('%Y%m%d')}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        if col_pr.button("🖨️ Waraqaa A4 Irratti Qopheessi (Print Preview)"):
            html_table = df_oromo.to_html(index=False, border=1)
            st.markdown(f"<div style='background:white;color:black;padding:10px;'><h3 style='text-align:center;'>Mana Murtii Aanaa Afilloo - Gabaasa Humna Namaa ({datetime.now().strftime('%Y-%m-%d')})</h3><style>@media print{{@page{{size:A4 landscape;margin:8mm;}}body *{{visibility:hidden;}}#a4-area,#a4-area *{{visibility:visible;}}#a4-area{{position:absolute;left:0;top:0;width:100%;}}}}table{{width:100%;border-collapse:collapse;font-size:9px;}}th,td{{border:1px solid #333;padding:4px;}}</style><div id='a4-area'>{html_table}</div></div>", unsafe_allow_html=True)
            st.info("💡 Amma **Ctrl + P** dhiibii (Layout: **Landscape**, Paper size: **A4**) Print godhi!")

elif menu == "✏️ Odeeffannoo Gulaali / Haqi" and st.session_state.role in ("admin", "coordinator"):
    st.subheader("Odeeffannoo Hojjetaa Gulaali / Sirreessi / Haqi")
    conn, is_pg = get_conn()
    df = pd.read_sql_query("SELECT id, full_name, gender, department, job_title, job_grade, job_code, birth_year, hire_year, pension_no, education_level, field_of_study, edu_doc, experience, salary, phone, updated_date, notes FROM employees", conn)
    if df.empty:
        st.info("Hojjetaan galmaa'e hin jiru.")
    else:
        emp_options = {f"{row['id']} - {row['full_name']} ({row['department']})": row for _, row in df.iterrows()}
        emp = emp_options[st.selectbox("Hojjetaa filadhu:", list(emp_options.keys()))]
        c1, c2 = st.columns(2)
        with c1:
            u_name = st.text_input("Maqaa Guutuu", value=emp["full_name"])
            u_gender = st.selectbox("Koorniyaa", ["Dhiira", "Dubara"], index=0 if emp["gender"] == "Dhiira" else 1)
            u_dept = st.selectbox("Garee", DEPARTMENTS, index=DEPARTMENTS.index(emp["department"]) if emp["department"] in DEPARTMENTS else 0)
            u_job = st.text_input("Gita Hojii", value=emp["job_title"])
            u_grade = st.selectbox("Sadarkaa Gita Hojii", JOB_GRADES, index=JOB_GRADES.index(emp["job_grade"]) if emp["job_grade"] in JOB_GRADES else 9)
            u_jcode = st.text_input("Koodii Gita Hojii", value=emp["job_code"])
            u_birth = st.text_input("Bara Dhalootaa", value=emp["birth_year"])
            u_hire = st.text_input("Bara Qacarrii", value=emp["hire_year"])
        with c2:
            u_pension = st.text_input("Lakkoofsa Sooromaa", value=emp["pension_no"])
            u_edu = st.text_input("Sadarkaa Barnootaa", value=emp["education_level"])
            u_field = st.text_input("Gosa Barnootaa", value=emp["field_of_study"])
            st.caption(f"Faayila amma jiru: {emp['edu_doc'] or 'Hin jiru'}")
            u_scan = st.file_uploader("📎 Faayila Scan Haaraa Jijjiiruuf Olkaa'i", type=["pdf", "jpg", "jpeg", "png"])
            u_exp = st.number_input("Muuxannoo (Waggaa)", value=int(emp["experience"] or 0))
            u_sal = st.number_input("Mindaa Sirrii Ammaa (ETB)", min_value=0.0, value=float(emp["salary"] or 0.0), step=100.0, format="%.2f")
            u_phone = st.text_input("Lakkoofsa Bilbilaa", value=emp["phone"])
            u_date = st.text_input("Guyyaa Haaromfame", value=datetime.now().strftime("%Y-%m-%d"))
            u_notes = st.text_input("Yaadannoo Dabalataa", value=emp["notes"])

        b1, b2 = st.columns(2)
        if b1.button("💾 Haaromsi & Sirreessi (Edit)", type="primary"):
            if u_scan:
                run_q(conn, is_pg, "UPDATE employees SET full_name=?, gender=?, department=?, job_title=?, job_grade=?, job_code=?, birth_year=?, hire_year=?, pension_no=?, education_level=?, field_of_study=?, edu_doc=?, file_data=?, experience=?, salary=?, phone=?, updated_date=?, notes=? WHERE id=?", (u_name, u_gender, u_dept, u_job, u_grade, u_jcode, u_birth, u_hire, u_pension or "Hin Qabu", u_edu, u_field, u_scan.name, u_scan.getvalue(), int(u_exp), float(u_sal), u_phone, u_date, u_notes, int(emp["id"])))
            else:
                run_q(conn, is_pg, "UPDATE employees SET full_name=?, gender=?, department=?, job_title=?, job_grade=?, job_code=?, birth_year=?, hire_year=?, pension_no=?, education_level=?, field_of_study=?, experience=?, salary=?, phone=?, updated_date=?, notes=? WHERE id=?", (u_name, u_gender, u_dept, u_job, u_grade, u_jcode, u_birth, u_hire, u_pension or "Hin Qabu", u_edu, u_field, int(u_exp), float(u_sal), u_phone, u_date, u_notes, int(emp["id"])))
            log_action(conn, is_pg, st.session_state.username, "GULAALUU (EDIT)", f"Odeeffannoo '{u_name}' (ID: {emp['id']}) gulaaleera.")
            conn.commit()
            st.success("Odeeffannoon milkaa'inaan haaromfameera!")
        if b2.button("🗑️ Hojjetaa Kana Haqi (Delete)"):
            run_q(conn, is_pg, "DELETE FROM employees WHERE id=?", (int(emp["id"]),))
            log_action(conn, is_pg, st.session_state.username, "HAQUU (DELETE)", f"Hojjetaa '{emp['full_name']}' (ID: {emp['id']}) haqeera.")
            conn.commit()
            st.warning("Hojjetaan haqameera!")
            st.rerun()
    conn.close()

elif menu == "📜 Hordoffii Gochaalee (Audit Log)" and st.session_state.role == "admin":
    st.subheader("📜 Hordoffii Gochaalee Fayyadamtootaa (Eenyu Maal Hojjete?)")
    conn, _ = get_conn()
    logs_df = pd.read_sql_query("SELECT timestamp AS \"Sa'aatii fi Guyyaa\", username AS \"Fayyadamaa\", action AS \"Gocha\", details AS \"Ibsa Gochichaa\" FROM audit_logs ORDER BY id DESC", conn)
    conn.close()
    st.dataframe(logs_df, use_container_width=True, hide_index=True) if not logs_df.empty else st.info("Hanga ammaatti gochi galmaa'e hin jiru.")

elif menu == "👥 Bulchiinsa Fayyadamtootaa (Admin)" and st.session_state.role == "admin":
    st.subheader("Fayyadamtoota Haaraa Uumi, Password Deebisi fi To'adhu")
    conn, is_pg = get_conn()
    with st.expander("➕ Fayyadamaa Haaraa Uumi (Hayyama Kenni)", expanded=True):
        new_full = st.text_input("Maqaa Guutuu Fayyadamaa")
        new_user = st.text_input("Maqaa Seensaa (Username)")
        new_pass = st.text_input("Jecha Iccitii (Password)", type="password")
        new_role = st.selectbox("Gahee Hojii (Role)", ["coordinator", "user", "admin"])
        if st.button("Fayyadamaa Uumi", type="primary"):
            if not new_user.strip() or not new_pass:
                st.error("Username fi Password guutamuu qabu!")
            else:
                try:
                    run_q(conn, is_pg, "INSERT INTO users VALUES (?, ?, ?, ?)", (new_user.strip(), hash_pw(new_pass), new_role, new_full.strip() or new_user.strip()))
                    log_action(conn, is_pg, st.session_state.username, "USER UUMUU", f"Fayyadamaa '{new_user}' gahee '{new_role}' waliin uumeera.")
                    conn.commit()
                    st.success(f"Fayyadamaan '{new_user}' ({new_role}) milkaa'inaan uumameera!")
                except Exception:
                    st.error("Username kun duraan jira; maqaa biraa filadhu!")

    with st.expander("🔑 Jecha Iccitii (Password) Dagatame Deebisi / Jijjiiri", expanded=True):
        users_list = [r[0] for r in run_q(conn, is_pg, "SELECT username FROM users", fetch=True)]
        target_user = st.selectbox("Fayyadamaa Password isaa deebistu/jijjiirtu filadhu:", users_list)
        updated_pw = st.text_input("Jecha Iccitii Haaraa (New Password)", type="password")
        confirm_pw = st.text_input("Jecha Iccitii Haaraa Irra Deebi'i", type="password")
        if st.button("Password Haaraa Kenni / Jijjiiri"):
            if not updated_pw or updated_pw != confirm_pw:
                st.error("Password lamaan sirriitti galchaa!")
            else:
                run_q(conn, is_pg, "UPDATE users SET password=? WHERE username=?", (hash_pw(updated_pw), target_user))
                log_action(conn, is_pg, st.session_state.username, "PASSWORD DEEBISUU", f"Password fayyadamaa '{target_user}' jijjiireera.")
                conn.commit()
                st.success(f"Password fayyadamaa '{target_user}' milkaa'inaan haaromfameera!")

    st.subheader("Tarree Fayyadamtoota Galmaa'anii")
    users_df = pd.read_sql_query("SELECT username AS \"Username\", full_name AS \"Maqaa Guutuu\", role AS \"Gahee (Role)\" FROM users", conn)
    st.dataframe(users_df, use_container_width=True, hide_index=True)

    other_users = [u for u in users_df["Username"] if u != st.session_state.username]
    if other_users:
        del_u = st.selectbox("Hayyama haquuf fayyadamaa filadhu:", other_users)
        if st.button("🗑️ Hayyama Fayyadamaa Kanaa Haqi"):
            run_q(conn, is_pg, "DELETE FROM users WHERE username=?", (del_u,))
            log_action(conn, is_pg, st.session_state.username, "USER HAQUU", f"Fayyadamaa '{del_u}' haqeera.")
            conn.commit()
            st.warning(f"Fayyadamaan '{del_u}' haqameera!")
            st.rerun()
    conn.close()
