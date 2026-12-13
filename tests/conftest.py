import pytest

def pytest_configure(config):
    config.option.asyncio_mode = "auto"

@pytest.fixture
def menu_template():
    return """\
    {%- if navigation %}
    {% set testnav = navigation %}
    <nav id="navigation" class="menu inline">
        <ul class="menu center">
            {%- for page in testnav.main -%}
                <li class="{{'active' if active_page == page.url else ''}}">
                    <a href="{{page.url}}">{{page.title}}{{page.menu_icon}}</a>
                    {%- if testnav[page.slug] %}
                    <ul class="sub-menu">
                    {%- for subpage in testnav[page.slug] -%}
                        <li><a href="{{subpage.url}}">{{subpage.name}}</a></li>
                    {%- endfor -%}
                    </ul>
                    {%- endif %}
                </li>
            {%- endfor -%}
        </ul>
    </nav>
    {%- endif %}\
    """

@pytest.fixture
async def mock_app():
    """
    Session-scoped fixture providing a global Pyonir test app.
    Other test modules can simply request `mock_app` to reuse this instance.
    """
    from pyonir import Pyonir
    from plugins.pyonir_menus import PyonirMenus

    app = Pyonir()
    app.install_plugin(PyonirMenus)
    await app.plugin_manager.activate()

    yield app
