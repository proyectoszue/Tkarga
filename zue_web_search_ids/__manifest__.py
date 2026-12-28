# -*- coding: utf-8 -*-
{
    'name': "zue_web_search_ids",

    'summary': """
        Búsqueda masiva por lista de valores o IDs internos desde la barra de búsqueda""",

    'description': """
        Permite pegar una lista de valores (p. ej. una columna de Excel) en la barra
        de búsqueda de cualquier vista (lista, kanban, pivote, gráfico, calendario,
        diálogos "Buscar más"...) y buscarlos todos a la vez en los campos de búsqueda
        por defecto del modelo, o por ID interno (id in [lista]). Acepta comas,
        punto y coma, tabulaciones y saltos de línea; el espacio solo separa listas de IDs.
    """,

    'author': "ZUE S.A.S.",
    'website': "www.zue.com.co",

    'category': 'Hidden/Tools',
    'version': '19.0.1.0.0',

    'depends': ['web'],

    'assets': {
        'web.assets_backend': [
            'zue_web_search_ids/static/src/search_bar/search_bar_patch.js',
            'zue_web_search_ids/static/src/search_bar/search_bar_patch.xml',
        ],
    },

    'license': 'LGPL-3',
    'zue_functional': {
        'area': 'Herramientas generales',
        'summary': 'Agiliza la búsqueda masiva de registros por ID interno en cualquier modelo.',
        'features': [
            'Permite pegar una lista de valores en la barra de búsqueda y buscarlos todos en los campos de búsqueda por defecto.',
            'Permite pegar una lista de IDs en la barra de búsqueda y filtrar todos los registros en una sola operación.',
            'Avisa cuántos IDs de la lista no se encontraron por no existir, estar archivados o no tener acceso.',
        ],
    },
}
