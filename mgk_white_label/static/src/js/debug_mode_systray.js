/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { browser } from "@web/core/browser/browser";
import { router } from "@web/core/browser/router";
import { registry } from "@web/core/registry";
import { user } from "@web/core/user";
import { session } from "@web/session";

import { Component, onWillUnmount } from "@odoo/owl";

/**
 * How long a single click waits before acting, so a second click can turn it
 * into a double click instead. Both actions reload the page, hence the wait.
 */
export const DOUBLE_CLICK_DELAY = 300;

/**
 * Systray toggle for the developer mode, sitting next to the user menu.
 *
 * Single click toggles the plain developer mode, double click toggles the
 * "with assets" flavour. Both are toggles: clicking again while the matching
 * mode is on leaves developer mode altogether.
 */
export class DebugModeSystray extends Component {
    static template = "mgk_white_label.DebugModeSystray";
    static props = {};

    setup() {
        this.clickTimer = null;
        onWillUnmount(() => browser.clearTimeout(this.clickTimer));
    }

    /** Current debug mode: "", "1", "assets", "assets,tests", ... */
    get mode() {
        return String(this.env.debug || "");
    }

    get isEnabled() {
        return this.mode !== "" && this.mode !== "0";
    }

    get isAssets() {
        return this.mode.split(",").includes("assets");
    }

    get title() {
        if (this.isAssets) {
            return _t("Developer mode with assets — click to leave, double click for plain developer mode");
        }
        if (this.isEnabled) {
            return _t("Developer mode — click to leave, double click for assets");
        }
        return _t("Activate the developer mode — double click for assets");
    }

    /**
     * A first click is deferred; a second one within the window cancels it and
     * runs the double-click action instead.
     */
    onClick() {
        if (this.clickTimer) {
            browser.clearTimeout(this.clickTimer);
            this.clickTimer = null;
            this.setMode(this.isAssets ? "1" : "assets");
            return;
        }
        this.clickTimer = browser.setTimeout(() => {
            this.clickTimer = null;
            this.setMode(this.isEnabled ? 0 : "1");
        }, DOUBLE_CLICK_DELAY);
    }

    setMode(debug) {
        router.pushState({ debug }, { reload: true });
    }
}

export const debugModeSystrayItem = {
    Component: DebugModeSystray,
    // Administrators only, and only while the switch is on in Settings.
    isDisplayed: () => user.isAdmin && Boolean(session.mgk_white_label?.debug_systray),
};

// Sequence 1 keeps it right next to the user menu (sequence 0), which the
// navbar renders last.
registry
    .category("systray")
    .add("mgk_white_label.debug_mode", debugModeSystrayItem, { sequence: 1 });
