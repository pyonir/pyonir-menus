def test_menu_builder(mock_app, menu_template):
    menu = mock_app.template_environment.globals.get('navigation')
    assert menu is not None
    assert menu['main']
    assert menu['parent']
    assert len(menu['main']) == 2
    assert len(menu['parent']) == 1

def test_menu_html(mock_app, menu_template):
    menu_html = mock_app.template_environment.render_jinja(menu_template,{"active_page": "/"})
    expected_html = """
    <nav id="navigation" class="menu inline">
        <ul class="menu center"><li class="active">
                    <a href="/">Home</a>
                </li><li class="">
                    <a href="/parent">Sample Parent page</a>
                    <ul class="sub-menu"><li><a href="/child">child menu</a></li></ul>
                </li></ul>
    </nav>    
    """
    assert menu_html.strip() == expected_html.strip()