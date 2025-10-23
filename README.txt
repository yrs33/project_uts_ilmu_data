# Dashboard Flask — UTS
1) Upload semua isi folder ini ke **PythonAnywhere** (Files tab).
2) Buka **Consoles → Bash** lalu jalankan:
   ```bash
   pip install --user -r /home/USERNAME/path/requirements.txt
   ```
3) **Web → Add a new web app → Manual configuration (Flask)**.
4) Edit WSGI file, ganti menjadi:
   ```python
   import sys, os
   project = os.path.expanduser('~/flask_dashboard_uts')
   if project not in sys.path:
       sys.path.append(project)
   from app import app as application
   ```
5) Klik **Reload**. Jika fetch dari UCI gagal (internet dibatasi), upload `heart.csv` ke folder project dan app akan otomatis memakainya.
