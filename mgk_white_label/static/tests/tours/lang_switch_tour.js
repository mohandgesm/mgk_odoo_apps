/** @odoo-module **/

import { registry } from "@web/core/registry";

/**
 * With two languages active, the systray switch is a single button naming the
 * other language: press it and the interface comes back in that language.
 *
 * The click reloads the page, so the step declares the unload and the next
 * step runs against the fresh document.
 */
registry.category("web_tour.tours").add("mgk_white_label_lang_switch_tour", {
    url: "/odoo",
    steps: () => [
        {
            content: "the switch offers Arabic while the interface is English",
            trigger: '.o_wl_lang_systray_btn[data-lang="ar_001"] .o_wl_lang_systray_label:contains(AR)',
            run: "click",
            expectUnloadPage: true,
        },
        {
            content: "the interface came back in Arabic, offering the way back",
            trigger: '.o_wl_lang_systray_btn[data-lang="en_US"] .o_wl_lang_systray_label:contains(EN)',
        },
    ],
});
