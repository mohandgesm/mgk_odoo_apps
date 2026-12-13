/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { browser } from "@web/core/browser/browser";
import { Dropdown } from "@web/core/dropdown/dropdown";
import { DropdownItem } from "@web/core/dropdown/dropdown_item";
import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { user } from "@web/core/user";
import { useService } from "@web/core/utils/hooks";
import { session } from "@web/session";

import { Component, onWillStart, useState } from "@odoo/owl";

/**
 * "Arabic / الْعَرَبيّة" -> "الْعَرَبيّة": res.lang names carry the language's own
 * name after the slash, and a language is listed in its own script so that
 * whoever reads it can find it. Names without a slash ("English (US)") are
 * already their own.
 */
export function nativeName(name) {
    const parts = String(name || "").split(" / ");
    return parts[parts.length - 1].trim();
}

/** "ar_001" -> "AR": the short code shown on the button. */
export function shortCode(code) {
    return String(code || "").split(/[_@]/)[0].toUpperCase();
}

/**
 * Language switch in the top bar, beside the developer mode button.
 *
 * Two active languages: one button that names the other one, a single tap.
 * More than two: a dropdown listing each language in its own name. One or
 * none: nothing at all, a switch with nowhere to go would be a dead button.
 *
 * The language lives on the user record, which every user may write on their
 * own, so the switch works for every role. Translations and the right-to-left
 * stylesheet are chosen at page load, hence the reload.
 */
export class LangSwitchSystray extends Component {
    static template = "mgk_white_label.LangSwitchSystray";
    static components = { Dropdown, DropdownItem };
    static props = {};

    setup() {
        this.orm = useService("orm");
        this.state = useState({ languages: [], switching: false });
        onWillStart(async () => {
            const installed = await this.orm.call("res.lang", "get_installed", []);
            this.state.languages = installed.map(([code, name]) => ({
                code,
                name: nativeName(name),
                short: shortCode(code),
            }));
        });
    }

    get current() {
        return this.state.languages.find((lang) => lang.code === user.context.lang) || null;
    }

    /** The language the single button leads to, when there are exactly two. */
    get other() {
        if (this.state.languages.length !== 2) {
            return null;
        }
        return this.state.languages.find((lang) => lang.code !== user.context.lang) || null;
    }

    get isDropdown() {
        return this.state.languages.length > 2;
    }

    switchTitle(lang) {
        return _t("Switch the interface to %s", lang.name);
    }

    async switchTo(code) {
        if (this.state.switching || code === user.context.lang) {
            return;
        }
        this.state.switching = true;
        try {
            await this.orm.write("res.users", [user.userId], { lang: code });
            // The first page after the reload takes its language and its
            // direction from request.session.context['lang'], which the write
            // does not touch: get_session_info refreshes it, as Odoo's own
            // preferences form does. Without it the page comes back in the old
            // language until a second refresh.
            await rpc("/web/session/get_session_info");
        } catch (error) {
            this.state.switching = false;
            throw error;
        }
        browser.location.reload();
    }
}

export const langSwitchSystrayItem = {
    Component: LangSwitchSystray,
    isDisplayed: () => Boolean(session.mgk_white_label?.lang_systray),
};

// The navbar renders systray items from the highest sequence to the lowest and
// the user menu (0) last: 2 lands just before the developer mode button (1).
registry
    .category("systray")
    .add("mgk_white_label.lang_switch", langSwitchSystrayItem, { sequence: 2 });
