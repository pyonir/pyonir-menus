# Pyonir PyonirMenu Plugin

A navigation management plugin for [Pyonir](https://github.com/pyonir/pyonir) that automatically discovers page configurations, organizes them into navigation groups, and exposes the resulting navigation structure to the application's template environment.

## Overview

The Pyonir PyonirMenu Plugin builds and maintains a structured navigation collection from an application's pages directory.

It uses `PyonirCollection` to discover page configurations, maps them to the `Menu` dataclass, sorts them by rank, and groups them by their `group` property.

The resulting navigation structure is made available globally to templates through the `navigation` variable.

### Features

- Automatically discovers navigation entries from page configurations.
- Groups navigation entries by their assigned group.
- Sorts menu entries by rank.
- Supports hierarchical navigation metadata through parent references.
- Exposes navigation data as a global template variable.
- Builds navigation during application startup.
- Supports navigation refresh through a request query parameter.
- Maintains separate navigation collections for different applications.

## Installation

Place the plugin in your Pyonir project's plugin directory or wherever your application loads custom plugins.

Import the plugin:

```python
from plugins.pyonir_menus import PyonirMenu
```

Register it with your Pyonir application using your application's plugin registration mechanism.

## Menu Data Model

The plugin defines a `Menu` dataclass representing an individual navigation entry.

```python
@dataclass(frozen=True)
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
```

### Menu properties

| Property | Type | Default | Description                                                |
|---|---|---|------------------------------------------------------------|
| `url` | `str` | Required | Destination URL for the navigation entry.                  |
| `name` | `str` | `''` | PyonirMenu entry name. Defaults to the title when omitted. |
| `slug` | `str` | `''` | URL-friendly identifier.                                   |
| `title` | `str` | `''` | Display title for the navigation entry.                    |
| `group` | `str` | `''` | PyonirMenu group used for collection grouping.             |
| `parent` | `str` | `''` | Parent menu identifier for hierarchical navigation.        |
| `icon` | `str` | `''` | Icon identifier or CSS icon class.                         |
| `img` | `str` | `''` | Optional image associated with the menu item.              |
| `rank` | `int` | `0` | Sorting priority within the collection.                    |
| `subtitle` | `str` | `''` | Secondary navigation text.                                 |
| `dom_class` | `str` | `''` | CSS class associated with the menu entry.                  |
| `status` | `str` | `''` | Optional menu status or visibility metadata.               |

### Default name behavior

If `name` is not provided, the plugin attempts to use `title` as its value.

```python
Menu(
    url='/about',
    title='About Us'
)
```

The resulting menu entry has:

```python
name = 'About Us'
```

## How It Works

The plugin uses the Pyonir application lifecycle to construct and expose navigation data.

### 1. Initialization

When initialized, the plugin receives the Pyonir application context and creates an internal dictionary for storing navigation collections.

```python
def __init__(self, pyonir_app: AppCoT):
    super().__init__(pyonir_app)
    self.menus = {}
```

The dictionary uses the application name as its key, allowing navigation data to be maintained independently for multiple applications.

### 2. Application startup

During application startup, the plugin builds the navigation collection.

```python
async def startup(self):
    self.build_menu(self.pyonir_app)
```

This ensures navigation is prepared before it is needed by templates.

### 3. Building the navigation collection

The `build_menu()` method performs the actual navigation discovery and organization.

```python
def build_menu(self, app: Pyonir):
    if app is None:
        return None

    assert hasattr(app, 'pages_dirpath')

    menu_grps = (
        PyonirCollection(
            app.pages_dirpath,
            app_ctx=app.app_ctx,
            model=Menu
        )
        .set_order_by(order_by='rank')
        .group_by('group')
    )

    self.menus[app.name] = menu_grps
    self.add_menus_to_environment(app)
```

The process consists of four steps:

1. Reads the application's pages directory.
2. Maps discovered page configurations to the `Menu` model.
3. Sorts the collection by `rank`.
4. Groups the resulting collection by `group`.

The completed collection is stored in `self.menus` under the application's name.

### 4. Exposing navigation to templates

The `add_menus_to_environment()` method registers the navigation collection as a template global.

```python
def add_menus_to_environment(self, app: Pyonir):
    app.template_environment.globals['navigation'] = (
        self.menus.get(app.name)
    )
```

This makes navigation accessible throughout the application's templates without explicitly passing it from individual route handlers.

### 5. Request-time refresh

The plugin also implements the `before_response()` lifecycle hook.

```python
async def before_response(self, request, app):
    refresh_nav = bool(
        getattr(request.query_params, 'rnav', None)
    )

    curr_nav = app.template_environment.globals.get('navigation')

    if curr_nav and not refresh_nav:
        return None

    self.build_menu(app)
```

By default, the plugin avoids rebuilding navigation when an existing collection is available.

To force a rebuild, supply the `rnav` query parameter:

```text
https://example.com/?rnav=1
```

This causes the plugin to rebuild the navigation collection and update the template global.

## Template Usage

Once initialized, navigation is available through the global `navigation` variable.

For example, in a Jinja-compatible template:

```jinja2
{% for group, menus in navigation.items() %}
    <nav class="navigation-group">
        <h3>{{ group }}</h3>

        <ul>
            {% for menu in menus %}
                <li class="{{ menu.dom_class }}">
                    <a href="{{ menu.url }}">
                        {% if menu.icon %}
                            <i class="{{ menu.icon }}"></i>
                        {% endif %}

                        {{ menu.name }}
                    </a>
                </li>
            {% endfor %}
        </ul>
    </nav>
{% endfor %}
```

The exact iteration syntax depends on the collection interface returned by `PyonirCollection`.

### Accessing menu properties

Each navigation entry exposes its corresponding `Menu` properties.

Examples:

```jinja2
{{ menu.name }}
{{ menu.title }}
{{ menu.url }}
{{ menu.slug }}
{{ menu.icon }}
{{ menu.subtitle }}
{{ menu.parent }}
{{ menu.rank }}
{{ menu.status }}
```

## Refreshing PyonirMenu

PyonirMenu can be refreshed without restarting the application.

Append `rnav` to a request URL:

```text
/?rnav=1
```

The plugin will:

1. Detect the refresh parameter.
2. Re-read the application's page configurations.
3. Rebuild the navigation collection.
4. Replace the existing collection.
5. Update the template environment global.

This is particularly useful during development when page configurations change frequently.

## Architecture

The plugin has three primary responsibilities:

| Component          | Responsibility |
|--------------------|---|
| `Menu`             | Defines the navigation entry data model. |
| `PyonirMenu`       | Manages navigation discovery and collection lifecycle. |
| `PyonirCollection` | Discovers, sorts, and groups page configurations. |
