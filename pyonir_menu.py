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
        self.build_menu()
        self.build_plugin_menus()


    async def before_response(self, request: PyonirASGIRequest):
        """Executes task on web request"""
        app = request.ctx_app
        refresh_nav = request.params.get('rnav') is not None
        curr_nav = app.template_environment.globals.get('navigation')
        if curr_nav and not refresh_nav: return None
        self.build_menu(app)

    def add_menus_to_environment(self):
        nav = self.pyonir_app.template_environment.globals.get('navigation') or dict()
        nav.update(self.menus)
        self.pyonir_app.apply_globals({'navigation': nav})
        # self.pyonir_app.template_environment.globals['navigation'] = nav

    def build_plugin_menus(self):
        plgns = self.pyonir_app.plugin_manager.activated_plugins
        for plg in plgns:
            if '@'+plg.name not in plg.pages_dirpath.parts: continue
            self.build_menu(plg)

    def build_menu(self, app: Pyonir | None = None):
        _app = self.pyonir_app if app is None else app
        menu_grps = PyonirCollection(_app.pages_dirpath, app_ctx=_app.app_ctx, model=Menu)\
        .set_order_by(order_by='rank').group_by('group')
        uncategorized = menu_grps.pop('', None)
        if uncategorized is not None:
            menu_grps['uncategorized'] = uncategorized
        if app is None:
            self.menus.update(menu_grps)
        else:
            self.menus[_app.name] = menu_grps
        self.add_menus_to_environment()
