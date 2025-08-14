from pathlib import Path
import os
APP_NAME='ArchiveDesk'
APPDATA_ROOT=Path(os.environ.get('APPDATA') or Path.home()/ 'AppData/Roaming')/APP_NAME if os.name=='nt' else Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')/APP_NAME
for p in ['data','files','thumbs','logs']:
    (APPDATA_ROOT/p).mkdir(parents=True, exist_ok=True)
DATA_DIR=APPDATA_ROOT/'data'
FILES_DIR=APPDATA_ROOT/'files'
THUMBS_DIR=APPDATA_ROOT/'thumbs'
LOGS_DIR=APPDATA_ROOT/'logs'
DB_PATH=DATA_DIR/'ArchiveDesk.db'
THEMES={'light':APPDATA_ROOT/'style-light.qss','dark':APPDATA_ROOT/'style-dark.qss'}
DEFAULT_THEME='light'
