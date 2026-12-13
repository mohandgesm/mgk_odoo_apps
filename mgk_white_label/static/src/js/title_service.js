/** @odoo-module **/

import { registry } from "@web/core/registry";
import { titleService } from "@web/core/browser/title_service";
import { session } from "@web/session";

/** The title part this module owns, kept after the others. */
export const BRAND_PART = "mgk_white_label_brand";

/**
 * The browser tab reads "<current screen> - <brand>" instead of "Odoo".
 *
 * Core's title service joins every title part with " - " and falls back to
 * "Odoo" when there is none. The brand is added as a part of its own, put
 * back at the end each time another part changes, so it always comes last.
 */
export const brandedTitleService = {
    ...titleService,
    start(env, deps) {
        const service = titleService.start(env, deps);
        const brand = session.mgk_white_label?.browser_title && session.mgk_white_label.brand;
        if (!brand) {
            return service;
        }
        const setParts = service.setParts;
        const withBrandLast = (parts) => {
            setParts({ ...parts, [BRAND_PART]: null });
            setParts({ [BRAND_PART]: brand });
        };
        withBrandLast({});
        // Patched in place: spreading the service into a new object would
        // freeze its `current` getter at today's title.
        service.setParts = withBrandLast;
        return service;
    },
};

registry.category("services").add("title", brandedTitleService, { force: true });
