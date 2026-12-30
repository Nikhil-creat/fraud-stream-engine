import os, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ["API_KEY"] = ""
os.environ["PUBLIC_DEMO"] = "false"
