import os, sys, socket
socket.setdefaulttimeout(10)
SUT = 'C:\\Users\\Mohamed\\Desktop\\softwarex_st_llm_paper\\results\\raitg-four-app-comparison\\suts\\sut3_flaskr'
if SUT not in sys.path:
    sys.path.insert(0, SUT)
HARNESS = os.path.dirname(os.path.abspath(__file__))
if HARNESS not in sys.path:
    sys.path.insert(0, HARNESS)
# v2 hermeticity (2026-09-10): generated units create cwd-relative files (sqlite:///./x.db);
# run every pytest process in a fresh temp cwd so no file state leaks between runs. The SUT
# is importable via sys.path (above); shims use absolute paths.
if __name__ == "conftest" and not os.environ.get("RAITG_KEEP_CWD"):
    import tempfile as _tf
    os.chdir(_tf.mkdtemp(prefix="raitg_cwd_"))
from flaskr import create_app
from flaskr.db import get_db, init_db
