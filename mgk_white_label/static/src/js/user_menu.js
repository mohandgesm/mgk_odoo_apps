/** @odoo-module **/

import { registry } from "@web/core/registry";
import { session } from "@web/session";

/** The user menu entries that lead to odoo.com. */
export const ODOO_USER_MENU_ITEMS = ["documentation", "support", "odoo_account"];

// Removed at load time, before the user menu first reads its registry: the
// entries are registered by web's own bundle, which loads ahead of this one.
if (session.mgk_white_label?.clean_user_menu) {
    const items = registry.category("user_menuitems");
    for (const key of ODOO_USER_MENU_ITEMS) {
        if (items.contains(key)) {
            items.remove(key);
        }
    }
}
