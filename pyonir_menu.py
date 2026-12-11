from pyonir import PyonirASGIRequest, Pyonir, PyonirPlugin
from pyonir.core.query import PyonirCollection, QueryOptions
from pyonir.types.common import AppCoT


import dataclasses

@dataclasses.dataclass
class Menu:
    __nested_key__ = 'menu'
    url: str
    name: str = ''
    slug: str = ''
    title: str = ''
    group: str = ''
    parent: str = ''
    icon: str = ''
    img: str = ''
    rank: int = 0
    subtitle: str = ''
    dom_class: str = ''
    status: str = ''

    def __post_init__(self):
        if not self.name:
            self.name = self.title
        pass

class PyonirMenus(PyonirPlugin):
    """Assembles a map of navigation menus based on file configurations"""
    name = 'Navigation Plugin'

    def __init__(self, pyonir_app: AppCoT):
        super().__init__(pyonir_app)
        self.menus = {}

    async def startup(self):
        self.build_menu(self.pyonir_app)


    async def on_request(self, request: PyonirASGIRequest, app: Pyonir):
        """Executes task on web request"""
        refresh_nav = request.params.get('rnav')
        curr_nav = app.template_environment.globals.get('navigation')
        if curr_nav and not refresh_nav: return None
        self.build_menu(app)

    def add_menus_to_environment(self, app: Pyonir):
        app.template_environment.globals['navigation'] = self.menus.get(app.name)

    def build_menu(self, app: Pyonir):
        if app is None: return None
        assert hasattr(app, 'pages_dirpath'), "Get menus 'app' parameter does not have a pages dirpath property"
        menu_grps = PyonirCollection(app.pages_dirpath, app_ctx=app.app_ctx, model=Menu)\
        .set_order_by(order_by='rank').group_by('group')
        self.menus[app.name] = menu_grps
        self.add_menus_to_environment(app)
