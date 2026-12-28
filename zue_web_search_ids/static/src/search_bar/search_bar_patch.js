/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { Domain } from "@web/core/domain";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { SearchBar } from "@web/search/search_bar/search_bar";

// Dos o más IDs enteros separados por comas, espacios, punto y coma, tabulaciones o saltos de línea.
// Sin ceros a la izquierda: un ID nunca los tiene y así no se confunde con referencias como 0109
const IDS_LIST_REGEX = /^[1-9]\d*([\s,;]+[1-9]\d*)+[\s,;]*$/;
const ID_REGEX = /^[1-9]\d*$/;
// Tipos de campo que aceptan buscar cada valor de la lista con el operador estándar del campo
const LIST_FIELD_TYPES = ["char", "text", "html", "many2one", "many2many", "one2many"];

function parseIds(text) {
    const value = (text || "").trim();
    if (!IDS_LIST_REGEX.test(value)) {
        return [];
    }
    return [...new Set(value.split(/[\s,;]+/).filter(Boolean).map(Number))];
}

// Valores pegados: una celda por línea, tabulación, punto y coma o coma; el espacio solo separa listas de IDs
function parsePastedValues(text) {
    const values = [...new Set((text || "").split(/[\r\n\t;,]+/).map((v) => v.trim()).filter(Boolean))];
    return values.length > 1 ? values : parseIds(text).map(String);
}

patch(SearchBar.prototype, {
    setup() {
        super.setup();
        this.notification = useService("notification");
        this.zueListValues = null;
    },

    async computeState(options = {}) {
        await super.computeState(options);
        const values = this.zueListValues;
        if (values) {
            // Cada campo de búsqueda por defecto busca todos los valores pegados (unidos con "o")
            const items = this.items.filter((item) => item.isAddCustomFilterButton || (
                !item.isChild && !item.isFieldProperty && (LIST_FIELD_TYPES.includes(item.fieldType)
                    || (item.fieldType === "integer" && values.every((v) => /^-?\d+$/.test(v))))
            ));
            for (const item of items.filter((item) => !item.isAddCustomFilterButton)) {
                Object.assign(item, { zueListValues: values, isParent: false, label: _t("%s valores", values.length), title: values.join(", ") });
            }
            this.items.splice(0, this.items.length, ...items);
        }
        const ids = values ? (values.every((v) => ID_REGEX.test(v)) ? values.map(Number) : []) : parseIds(this.state.query);
        if (ids.length > 1) {
            const index = this.items.findIndex((item) => item.isAddCustomFilterButton);
            this.items.splice(index < 0 ? this.items.length : index, 0, { id: "zue_search_ids", isZueSearchIds: true, ids, title: ids.join(", ") });
        }
    },

    // El input de texto elimina los saltos de línea al pegar (columna de Excel), por eso se conserva la lista antes
    onSearchPaste(ev) {
        const values = parsePastedValues(ev.clipboardData?.getData("text/plain"));
        if (values.length < 2) {
            return;
        }
        ev.preventDefault();
        this.zueListValues = values;
        this.inputDropdownState.open();
        this.computeState({ query: values.join(", "), expanded: [], subItems: [] });
    },

    onSearchInput(ev) {
        // Al editar el texto pegado se vuelve a la búsqueda normal
        this.zueListValues = null;
        return super.onSearchInput(ev);
    },

    resetState(options) {
        this.zueListValues = null;
        return super.resetState(options);
    },

    async selectItem(item) {
        if (item.zueListValues) {
            const searchModel = this.env.searchModel;
            searchModel.blockNotification = true;
            for (const value of item.zueListValues) {
                searchModel.addAutoCompletionValues(item.searchItemId, {
                    label: value,
                    operator: item.operator,
                    value: item.fieldType === "integer" ? Number(value) : value,
                });
            }
            searchModel.blockNotification = false;
            searchModel._notify();
            this.inputDropdownState.close();
            this.resetState();
            return;
        }
        if (!item.isZueSearchIds) {
            return super.selectItem(item);
        }
        const { ids } = item;
        this.env.searchModel.createNewFilters([{
            description: _t("ID en lista (%s)", ids.length),
            tooltip: ids.join(", "),
            domain: new Domain([["id", "in", ids]]).toString(),
        }]);
        this.inputDropdownState.close();
        this.resetState();
        const found = await this.orm.searchCount(this.env.searchModel.resModel, [["id", "in", ids]]);
        if (found < ids.length) {
            this.notification.add(
                _t("%(missing)s de %(total)s IDs no se encontraron (no existen, están archivados o no tiene acceso).", {
                    missing: ids.length - found,
                    total: ids.length,
                }),
                { type: "warning" }
            );
        }
    },
});
