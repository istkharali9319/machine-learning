import time
from fastapi.templating import Jinja2Templates
from app.utils.flash import get_flashes, get_errors

templates = Jinja2Templates(directory="app/templates")

templates.env.globals["get_flashes"]  = get_flashes
templates.env.globals["get_errors"]   = get_errors
templates.env.globals["cache_bust"]   = str(int(time.time()))