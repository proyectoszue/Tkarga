# -*- coding: utf-8 -*-
from odoo import models


class Website(models.Model):
    _inherit = 'website'

    def _control_third_party_trackers_in_html(self, html_content):
        """Compatibilidad: vistas 19 llaman este método; código website desactualizado no lo define."""
        try:
            return super()._control_third_party_trackers_in_html(html_content)
        except AttributeError:
            return html_content or ''
